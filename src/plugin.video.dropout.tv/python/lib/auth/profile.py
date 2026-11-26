from ..logger import getLogger
logger = getLogger(__name__)

import requests
from typing import Optional
from bs4 import BeautifulSoup

from ..constants import PluginConstants

PROFILE_PICK_PATH = '/profile/pick'

def is_profile_pick_page(r: requests.Response) -> bool:
  """
  Since dropout.tv introduced profiles, web pages (e.g. videos) redirect to
  '/profile/pick' until a profile has been selected for the session.
  """
  return PROFILE_PICK_PATH in r.url

def select_profile(constants: PluginConstants, session: requests.Session, pick_page_html: str, profile_index: int = 0) -> Optional[str]:
  """
  Select a profile for the current (logged in) session, like the profile picker web app does.

  Profile '0' is the account owner's profile.

  Returns: ERR or None
  """
  soup = BeautifulSoup(pick_page_html, "html.parser")
  csrf_meta = soup.select_one("meta[name='csrf-token']")
  if not csrf_meta or not csrf_meta.get("content"):
    return "Profile picker page does not contain a csrf-token"

  baseUrl = f'https://{constants.url_host_web_app}'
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
  if not r.ok:
    return f"Selecting profile failed with status {r.status_code}"
  return None
