from .logger import getLogger
logger = getLogger(__name__)

import requests

from .constants import PluginConstants
from .fs import load_cookies_to_session

HEADER_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
HEADER_ACCEPT_HTML = 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
HEADER_ACCEPT_LANGUAGE = 'en-US,en;q=0.9'

def create_session(constants: PluginConstants) -> requests.Session:
  """
  Create a requests session with browser-like default headers and the stored cookies.

  NOTE: watch.dropout.tv answers '406 Not Acceptable' when the request does not
  send a browser-like 'Accept' header (requests defaults to '*/*').
  """
  session = requests.Session()
  session.headers.update({
    'User-Agent': HEADER_USER_AGENT,
    'Accept': HEADER_ACCEPT_HTML,
    'Accept-Language': HEADER_ACCEPT_LANGUAGE,
  })
  load_cookies_to_session(constants, session)
  return session
