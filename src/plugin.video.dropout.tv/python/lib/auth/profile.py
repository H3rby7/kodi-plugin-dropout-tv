from ..logger import getLogger
logger = getLogger(__name__)

import requests
import xbmcplugin
from typing import Optional
from bs4 import BeautifulSoup

from ..constants import PluginConstants
from ..fs import load_selected_profile, store_selected_profile

PROFILE_PICK_PATH = '/profile/pick'

def is_profile_pick_page(r: requests.Response) -> bool:
  """
  Since dropout.tv introduced profiles, web pages (e.g. videos) redirect to
  '/profile/pick' until a profile has been selected for the session.
  """
  return PROFILE_PICK_PATH in r.url

def get_profile_index(constants: PluginConstants) -> int:
  """
  Profile index from the settings.

  The setting is 1-based (position in the 'Who is watching?' picker), the API is 0-based.
  """
  setting = xbmcplugin.getSetting(constants.addon_handle, 'profile').strip()
  try:
    return max(int(setting) - 1, 0)
  except ValueError:
    return 0

def needs_profile_selection(constants: PluginConstants, r: requests.Response) -> bool:
  """
  True, if the response is the profile picker or the session uses a different profile than configured.
  """
  if is_profile_pick_page(r):
    return True
  selected = load_selected_profile(constants)
  if selected != get_profile_index(constants):
    logger.info(f"Session uses profile index {selected}, but settings want {get_profile_index(constants)}")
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
    return f"Profile {profile_index + 1} does not exist, check the addon settings"
  if not r.ok:
    # e.g. PIN locked profiles are not supported
    return f"Selecting profile {profile_index + 1} failed with status {r.status_code}"

  store_selected_profile(constants, profile_index)
  return None
