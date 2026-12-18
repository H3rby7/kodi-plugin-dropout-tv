from lib.logger import setLogLevel, getLogger
logger = getLogger(__name__)

import sys
import xbmcplugin

from lib.constants import PluginConstants
from lib.router import resolve_route
from lib.settings import get_setting

host = f'watch.dropout.tv'

constants = PluginConstants(
  base_url=sys.argv[0],
  addon_handle=int(sys.argv[1]),
  query=sys.argv[2],
  site_id=36348,
  hub_id=1221449,
  url_host_web_app="watch.dropout.tv",
  url_api_featured="https://api.vhx.tv/products/featured_items",
  url_api_collections="https://api.vhx.tv/collections",
  url_api_v2="https://api.vhx.com"
)

settingsLogLevel = get_setting('loglevel').strip()
setLogLevel(int(settingsLogLevel) if settingsLogLevel else 2)

logger.debug(f"{sys.argv}")

# No valid handle, when started via RunPlugin(...) e.g. from the settings
if constants.addon_handle >= 0:
  xbmcplugin.setContent(constants.addon_handle, 'tvshows')

resolve_route(constants)
