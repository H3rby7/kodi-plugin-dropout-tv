from ..logger import getLogger
logger = getLogger(__name__)

import xbmcaddon
import xbmcgui
import xbmcplugin
from urllib.parse import parse_qs

from ..constants import PluginConstants
from ..fs import store_cookies_from_session
from ..session import create_session
from ..auth import get_bearer_token, get_token_contents
from ..auth.profile import get_profile_index
from ..api import get_featured_items, get_collection, get_profiles
from ..html.videos import get_video
from ..render import render_item, play_video, choose_profile_dialog
from ..settings import set_setting

def resolve_route(constants: PluginConstants):
  args = parse_qs(constants.query[1:])
  logger.debug(f"Router called with: {args}")
  route = args.get('type', ['none'])[0]
  if route == 'series' or route == 'season':
    id = int(args['id'][0], 10)
    return show_collection(constants, id)
  if route == 'video':
    droupoutHref = args['video_url'][0]
    return get_and_play_video(constants, droupoutHref)
  if route == 'choose_profile':
    # Started from the settings' action button
    return choose_profile(constants)

  # Fallback / Default
  return show_featured(constants)

def get_and_play_video(constants: PluginConstants, droupoutHref: str):
  session = create_session(constants)

  # Ensures the session is logged in (logs in again if necessary)
  stream = None
  err, _ = get_bearer_token(constants, session, require_web_session=True)
  if not err:
    logger.info(f"Getting Video: {droupoutHref}")
    err, stream = get_video(constants, session, droupoutHref)
  if err or not stream:
    logger.error(f"Error Playing Video: '{err}'")
    xbmcgui.Dialog().notification('Dropout TV', f'Could not play video: {err}', xbmcgui.NOTIFICATION_ERROR)
    xbmcplugin.setResolvedUrl(constants.addon_handle, False, xbmcgui.ListItem())
    return

  # Persist cookies, e.g. the selected profile
  store_cookies_from_session(constants, session)
  success, listItem = play_video(constants, stream)
  xbmcplugin.setResolvedUrl(constants.addon_handle, success, listItem)

def choose_profile(constants: PluginConstants):
  session = create_session(constants)
  err, token = get_bearer_token(constants, session)
  contents = get_token_contents(token) if not err else None
  user_id = contents.get('user_id') if contents else None
  if err or not user_id:
    logger.error(f"Could not access dropout.tv: {err}")
    xbmcgui.Dialog().notification('Dropout TV', f'Could not load profiles: {err}', xbmcgui.NOTIFICATION_ERROR)
    return

  err, profiles = get_profiles(constants, session, token, user_id)
  if err or not profiles:
    logger.error(f"Could not load profiles: {err}")
    xbmcgui.Dialog().notification('Dropout TV', f'Could not load profiles: {err}', xbmcgui.NOTIFICATION_ERROR)
    return

  chosen = choose_profile_dialog(profiles, get_profile_index(constants))
  if chosen and chosen.get('pin_locked'):
    xbmcgui.Dialog().ok('Dropout TV', xbmcaddon.Addon().getLocalizedString(32020))
  elif chosen:
    logger.info(f"Chose profile with index {chosen['index']}")
    set_setting('profile_index', str(chosen['index']))
    set_setting('profile_name', chosen['name'])

  # The action button closed the settings, show them again
  xbmcaddon.Addon().openSettings()

def show_featured(constants: PluginConstants):
  session = create_session(constants)
  err, bearerToken = get_bearer_token(constants, session)

  if err:
    logger.error("Could not access dropout.tv")
    xbmcplugin.addDirectoryItem(handle=constants.addon_handle, url=constants.base_url, listitem=xbmcgui.ListItem('Could not get Collection!'))
    xbmcplugin.endOfDirectory(constants.addon_handle, updateListing=False, succeeded=False, cacheToDisc=False)
    return

  logger.info("Getting Featured Items")
  features = get_featured_items(constants, session, bearerToken)
  for item in features['_embedded']['items']:
    render_item(constants, item)

  xbmcplugin.endOfDirectory(constants.addon_handle, cacheToDisc=False)

def show_collection(constants: PluginConstants, id: int):
  session = create_session(constants)
  err, bearerToken = get_bearer_token(constants, session)

  if err:
    logger.error("Could not access dropout.tv")
    xbmcplugin.addDirectoryItem(handle=constants.addon_handle, url=constants.base_url, listitem=xbmcgui.ListItem('Could not get FeaturedItems!'))
    xbmcplugin.endOfDirectory(constants.addon_handle, updateListing=False, succeeded=False, cacheToDisc=False)
    return

  logger.info("Getting Collection")
  collection = get_collection(constants, session, bearerToken, id)
  for item in collection['_embedded']['items']:
    render_item(constants, item)

  xbmcplugin.endOfDirectory(constants.addon_handle, cacheToDisc=False, updateListing=True)
