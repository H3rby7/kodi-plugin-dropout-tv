from ..logger import getLogger
logger = getLogger(__name__)


from ..constants import PluginConstants
from ..settings import get_setting

def token_or_stars(constants: PluginConstants, token: str):
  """
  Returns the token, if token logging is enabled, else returns ***
  """
  log_token = "true" == get_setting('logtokens').strip().lower()
  return token if log_token else "***"
