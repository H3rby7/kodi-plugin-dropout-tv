from ..logger import getLogger
logger = getLogger(__name__)

import requests
import base64
import json
import time
from typing import Optional, Tuple, List, TypedDict, cast

from .login import login

from ..constants import PluginConstants
from ..html import get_window_token
from ..fs import store_cookies_from_session, load_token, store_token

class InvalidTokenError(Exception):
    pass


class ExpiredSignatureError(InvalidTokenError):
    pass


def decode_jwt(token: str, verify_exp: bool = True) -> dict:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise InvalidTokenError("Invalid JWT structure")

        # Decode payload (second JWT segment)
        payload = parts[1]
        payload += "=" * (-len(payload) % 4)

        content = json.loads(base64.urlsafe_b64decode(payload))

        if not isinstance(content, dict):
            raise InvalidTokenError("Invalid JWT payload")

        # Optionally check expiration
        if verify_exp and "exp" in content:
            exp = content["exp"]

            if isinstance(exp, bool) or not isinstance(exp, (int, float)):
                raise InvalidTokenError("Invalid expiration claim")

            if exp <= time.time():
                raise ExpiredSignatureError("Token expired")

        return content

    except InvalidTokenError:
        raise
    except Exception as e:
        raise InvalidTokenError(str(e)) from e

def get_token_contents(token: str) -> Optional["TokenContents"]:
  """
  Decode the JWT token (without verification), returns None if it cannot be decoded.
  """
  try:
    return cast(TokenContents, decode_jwt(token, verify_exp=False))
  except InvalidTokenError:
    return None

def is_token_valid_login(token: str) -> bool:
  """
  Check the JWT token for 'user_id' field and not being expired.

  Returns TRUE, when good to use for API calls

  Returns FALSE, if not logged in or expired
  """
  try:
    content: TokenContents = cast(TokenContents, decode_jwt(token, verify_exp=True))
    if content.get("user_id"):
      logger.debug(f"Token is valid")
      return True
    logger.debug(f"Token does not contain 'user_id'")
  except ExpiredSignatureError:
    logger.debug(f"Token expired")
  except InvalidTokenError:
    logger.debug(f"Token invalid")
  return False

def get_bearer_token(constants: PluginConstants, session: requests.Session, require_web_session: bool = False) -> Tuple[Optional[str], str]:
  """
  Wrapper to get Bearer Token.

  Uses existing session from FS - Logs back in if necessary

  require_web_session: skip the stored token and make sure the session cookies are logged in
  (needed for scraping web pages, e.g. videos)
  """
  ### ATTEMPT 1 -> Load existing token from filesystem ###
  if not require_web_session:
    token = load_token(constants)
    if token and is_token_valid_login(token):
      return None, token

  ### ATTEMPT 2 -> Use existing session, take browse page window token ###
  logger.info(f"GET Browse page to get session cookies...")
  r = session.get(f'https://{constants.url_host_web_app}/browse')

  err, token = get_window_token(constants, r.text)
  if not err and is_token_valid_login(token):
    store_cookies_from_session(constants, session)
    store_token(constants, token)
    return None, token

  ### ATTEMPT 3 -> Full Login procedure ###
  logger.debug(f"Error when trying to get bearer token: {err}, falling back to login")

  err, token = login(constants, session)
  if err:
    return err, ""
  if not is_token_valid_login(token):
    return "Retreived Token is not valid", ""

  store_cookies_from_session(constants, session)
  store_token(constants, token)
  return None, token

class TokenContents(TypedDict, total=False):
  """
  Decoded contents of the window.token (JWT)
  """
  app_id: int
  exp: int
  nonce: str
  scopes: List[str]
  session_id: str
  user_id: Optional[int]
  """present, when logged in."""
  site_id: int
  profile_index: Optional[int]
  """present, when a profile is selected for the session."""
  child_mode: bool
