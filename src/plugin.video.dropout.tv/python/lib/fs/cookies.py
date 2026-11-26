from ..logger import getLogger
logger = getLogger(__name__)

import requests
import xbmcvfs
import xbmcplugin

import json

from ..constants import PluginConstants
from requests.cookies import create_cookie

def _get_cookie_file_path(constants: PluginConstants):
  """
  Gets filepath for cookie store.
  """
  path = xbmcplugin.getSetting(constants.addon_handle, 'cookiefile')
  logger.debug(f"Cookie file path is '{path}'.")
  return path

def store_cookies_from_session(constants: PluginConstants, session: requests.Session):
  """
  Store the session's cookies to the file
  """
  logger.debug(f"Storing cookies to cookie file...")
  path = _get_cookie_file_path(constants)

  with xbmcvfs.File(path, 'w') as f:
    # Keep domain/path etc., otherwise restored cookies are sent to every host
    # and the server's cookie updates end up as duplicates, breaking the session.
    cookies = [{
      'name': c.name,
      'value': c.value,
      'domain': c.domain,
      'path': c.path,
      'secure': c.secure,
      'expires': c.expires,
      'rest': {'HttpOnly': c.get_nonstandard_attr('HttpOnly')} if c.has_nonstandard_attr('HttpOnly') else {},
    } for c in session.cookies]
    f.write(json.dumps(cookies))
    logger.info(f"Stored cookies to '{path}'.")

def load_cookies_to_session(constants: PluginConstants, session: requests.Session):
  """
  Load cookies and add to the session.

  If file does not exist, does nothing.
  """
  logger.debug(f"Loading cookies from cookie file")
  path = _get_cookie_file_path(constants)

  if xbmcvfs.exists(path):
    logger.debug(f"Cookie file '{path}' exists ")
    with xbmcvfs.File(path, 'r') as f:
      try:
        cookies = json.loads(f.read())
      except ValueError:
        cookies = None
    if not isinstance(cookies, list):
      # Old format (plain name->value dict, without domains) or broken file
      logger.info(f"Ignoring cookie file '{path}' in unknown format.")
      return
    for c in cookies:
      session.cookies.set_cookie(create_cookie(**c))
    logger.info(f"Loaded cookies from '{path}'.")
  else:
    logger.info(f"No cookie file found at '{path}'.")
