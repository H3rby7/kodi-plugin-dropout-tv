from ..logger import getLogger
logger = getLogger(__name__)

from typing import Optional
import xbmcvfs
import xbmcplugin

from ..constants import PluginConstants

def _get_profile_file_path(constants: PluginConstants):
  """
  Gets filepath for the selected profile store.
  """
  path = xbmcplugin.getSetting(constants.addon_handle, 'profilefile')
  logger.debug(f"Profile file path is '{path}'.")
  return path

def store_selected_profile(constants: PluginConstants, profile_index: int):
  """
  Remember which profile the stored session (cookies) has selected.
  """
  path = _get_profile_file_path(constants)
  with xbmcvfs.File(path, 'w') as f:
    f.write(str(profile_index))
    logger.info(f"Stored selected profile index {profile_index} to '{path}'.")

def load_selected_profile(constants: PluginConstants) -> Optional[int]:
  """
  Load which profile the stored session (cookies) has selected.

  If file does not exist or is invalid, returns None.
  """
  path = _get_profile_file_path(constants)
  if not xbmcvfs.exists(path):
    logger.debug(f"No profile file found at '{path}'.")
    return None
  with xbmcvfs.File(path, 'r') as f:
    try:
      return int(f.read().strip())
    except ValueError:
      return None
