from ..logger import getLogger
logger = getLogger(__name__)

import requests
from typing import TypedDict, List, Optional, Tuple

from ..constants import PluginConstants
from .bearer_auth import BearerAuth
from ..logger.requestlogger import logResponse

def get_profiles(constants: PluginConstants, session: requests.Session, bearerToken: str, user_id: int) -> Tuple[Optional[str], List["Profile"]]:
  """
  Calls api.vhx.com for the user's profiles (as the dropout.tv profile picker does)

  Returns: [ERR, profiles]
  """
  url = f"{constants.url_api_v2}/v2/sites/{constants.site_id}/users/{user_id}/profiles"
  logger.debug(f"Calling: {url}")
  r = session.get(url, auth=BearerAuth(bearerToken))
  logResponse(constants, r)
  if not r.ok:
    return f"Loading profiles failed with status {r.status_code}", []

  response: ProfilesResponse = r.json()
  profiles = sorted(response.get('profiles') or [], key=lambda p: p['index'])
  logger.debug(f"Received profiles: {len(profiles)}")
  return None, profiles

class Profile(TypedDict):
  index: int
  """Used to select the profile ('profile_index')"""
  name: str
  profile_image_url: Optional[str]
  pin_locked: bool
  child_mode: bool
  default_created: bool
  """The account's default profile"""

class ProfilesResponse(TypedDict, total=False):
  profiles: List[Profile]
  max_user_created_profiles: int
  remember_profile_enabled: bool
  remember_profile: bool
