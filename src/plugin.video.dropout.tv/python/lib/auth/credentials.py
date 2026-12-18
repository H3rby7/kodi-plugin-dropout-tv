from ..logger import getLogger
logger = getLogger(__name__)

from typing import Optional, Tuple

import xbmcaddon

from ..constants import PluginConstants
from ..settings import get_setting

def get_credentials(constants: PluginConstants) -> Tuple[Optional[str], str, str]:
  """
  Get Credentials from settings, or opens settings if they are not yet set.

  Returns: [ERR, email, password]
  """
  email = get_setting('email')
  password = get_setting('password')
  if not email or not password:
    xbmcaddon.Addon().openSettings()
    return "Missing Credentials", "", ""
  else:
    return None, email, password
