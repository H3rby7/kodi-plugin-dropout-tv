from ..logger import getLogger
logger = getLogger(__name__)

import requests

from ..constants import PluginConstants
from ..settings import get_setting

def logResponse(constants: PluginConstants, r: requests.Response):
  if "true" == get_setting('logrequests').strip().lower():
    logger.debug(f"BODY: \n{r.content}")
