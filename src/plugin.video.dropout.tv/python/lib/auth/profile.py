from ..logger import getLogger
logger = getLogger(__name__)

import requests
from typing import Optional
from bs4 import BeautifulSoup

from ..constants import PluginConstants
from ..html import get_window_token
from ..settings import get_setting
from .token import get_token_contents

PROFILE_PICK_PATH = '/profile/pick'

def is_profile_pick_page(r: requests.Response) -> bool:
  """
  Since dropout.tv introduced profiles, web pages (e.g. videos) redirect to
  '/profile/pick' until a profile has been selected for the session.
  """
  return PROFILE_PICK_PATH in r.url

def get_profile_index(constants: PluginConstants) -> int:
  """
  Index of the profile chosen in the settings ('Choose profile'), defaults to 0 (the account's default profile).
  """
  try:
    return max(int(get_setting('profile_index').strip()), 0)
  except ValueError:
    return 0

def needs_profile_selection(constants: PluginConstants, r: requests.Response) -> bool:
  """
  True, if the response is the profile picker or the session uses a different profile than configured.

  The page's window.TOKEN tells which profile the session uses ('profile_index' claim).
  """
  if is_profile_pick_page(r):
    return True
  err, token = get_window_token(constants, r.text)
  contents = get_token_contents(token) if not err else None
  if not contents or contents.get('profile_index') is None:
    # Cannot tell, assume it is fine
    return False
  selected = contents.get('profile_index')
  wanted = get_profile_index(constants)
  if selected != wanted:
    logger.info(f"Session uses profile index {selected}, but settings want {wanted}")
    return True
  return False

def select_profile(constants: PluginConstants, session: requests.Session, pick_page_html: Optional[str] = None) -> Optional[str]:
  """
  Select the configured profile for the current (logged in) session, like the profile picker web app does.

  pick_page_html: HTML of the '/profile/pick' page if already at hand, it is requested otherwise.

  Returns: ERR or None
  """
  baseUrl = f'https://{constants.url_host_web_app}'
  if pick_page_html is None:
    r = session.get(f'{baseUrl}{PROFILE_PICK_PATH}')
    if not r.ok:
      return f"Profile picker page returned status {r.status_code}"
    pick_page_html = r.text

  soup = BeautifulSoup(pick_page_html, "html.parser")
  csrf_meta = soup.select_one("meta[name='csrf-token']")
  if not csrf_meta or not csrf_meta.get("content"):
    return "Profile picker page does not contain a csrf-token"

  profile_index = get_profile_index(constants)
  logger.info(f"Selecting profile with index {profile_index}")
  r = session.post(
    f'{baseUrl}/profile/login',
    json={'profile_index': profile_index},
    headers={
      'X-CSRF-Token': csrf_meta["content"],
      'Accept': 'application/json',
      'Origin': baseUrl,
      'Referer': f'{baseUrl}{PROFILE_PICK_PATH}',
    },
  )
  if r.status_code == 404:
    return "The chosen profile does not exist anymore, choose another one in the addon settings"
  if not r.ok:
    # e.g. PIN locked profiles are not supported
    return f"Selecting the profile failed with status {r.status_code}"
  return None
