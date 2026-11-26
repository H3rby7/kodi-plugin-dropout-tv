from ..logger import getLogger
logger = getLogger(__name__)

import xbmc
import xbmcgui

from typing import Tuple

from ..constants import PluginConstants
from ..html.videos import VideoStream

MIME_TYPE_HLS = 'application/vnd.apple.mpegurl'

def _kodi_major_version() -> int:
  try:
    return int(xbmc.getInfoLabel('System.BuildVersion').split('.')[0])
  except ValueError:
    return 0

def play_video(constants: PluginConstants, stream: VideoStream) -> Tuple[bool, xbmcgui.ListItem]:
  listitem = xbmcgui.ListItem(path=stream['url'], offscreen=True)

  # These two lines are needed to prevent the HTTP HEAD request from Kodi core, used to determine the mimetype
  listitem.setMimeType(MIME_TYPE_HLS)
  listitem.setContentLookup(False)

  if xbmc.getCondVisibility('System.HasAddon(inputstream.adaptive)'):
    logger.debug("Playing HLS stream with inputstream.adaptive")
    listitem.setProperty('inputstream', 'inputstream.adaptive')
    if _kodi_major_version() < 21:
      # Deprecated on Kodi 21 (auto-detected), removed on Kodi 22
      listitem.setProperty('inputstream.adaptive.manifest_type', 'hls')
  else:
    # Kodi's built-in ffmpeg can play the HLS stream as well,
    # but does not pick up the subtitles from the playlist.
    logger.info("inputstream.adaptive is not installed, playing HLS stream with Kodi's built-in player")
    if stream['subtitles']:
      listitem.setSubtitles(stream['subtitles'])

  return True, listitem
