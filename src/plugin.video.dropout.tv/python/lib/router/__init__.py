from ..logger import getLogger
logger = getLogger(__name__)

import xbmcgui
import xbmcplugin
from urllib.parse import parse_qs

from ..constants import PluginConstants
from ..fs import store_cookies_from_session
from ..session import create_session
from ..auth import get_bearer_token
from ..api import get_featured_items, get_collection
from ..html.videos import get_video
from ..render import render_item, play_video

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
