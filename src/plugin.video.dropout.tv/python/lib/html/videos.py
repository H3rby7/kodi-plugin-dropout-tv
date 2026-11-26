from ..logger import getLogger, logResponse, token_or_stars
logger = getLogger(__name__)

import json
import re
import requests
from typing import Tuple, Optional, List, TypedDict
from bs4 import BeautifulSoup

from ..constants import PluginConstants
from ..auth.profile import is_profile_pick_page, needs_profile_selection, select_profile

EMBED_ORIGIN = 'https://embed.vhx.tv'

class VideoStream(TypedDict):
  url: str
  """HLS master playlist (m3u8), already signed - no extra headers or cookies needed."""
  subtitles: List[str]
  """WebVTT subtitle urls"""

def get_video(constants: PluginConstants, session: requests.Session, droupoutHref: str) -> Tuple[Optional[str], Optional[VideoStream]]:
  """
  Resolve a dropout.tv video page to a playable stream.

  1. GET the dropout.tv video page (select the configured profile, if needed)
  2. GET the embed.vhx.tv iframe from the page -> contains 'OTTData.config_url'
  3. GET the player.vimeo.com config -> contains the signed HLS urls

  Returns: [ERR, VideoStream]
  """
  ### 1. dropout.tv video page ###
  logger.debug(f"Calling: {droupoutHref}")
  r = session.get(droupoutHref, headers={'Referer': f'https://{constants.url_host_web_app}/'})
  if needs_profile_selection(constants, r):
    err = select_profile(constants, session, r.text if is_profile_pick_page(r) else None)
    if err:
      return err, None
    logger.debug(f"Calling again after profile selection: {droupoutHref}")
    r = session.get(droupoutHref, headers={'Referer': f'https://{constants.url_host_web_app}/'})
  logResponse(constants, r)
  if not r.ok:
    return f"Video page returned status {r.status_code}", None

  err, iframeUrl = get_video_iframe_from_text(constants, r.text)
  if err:
    return err, None

  ### 2. embed.vhx.tv iframe ###
  logger.debug(f"Calling: {token_or_stars(constants, iframeUrl)}")
  r = session.get(iframeUrl, headers={
    'Referer': f'https://{constants.url_host_web_app}/',
    'Sec-Fetch-Dest': 'iframe',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'cross-site',
  })
  logResponse(constants, r)
  if not r.ok:
    # e.g. 403 'Sorry, you are not authorized to watch this video.'
    return f"Video embed returned status {r.status_code}", None

  err, configUrl = get_config_url_from_text(r.text)
  if err:
    return err, None

  ### 3. player.vimeo.com config ###
  logger.debug(f"Calling: {token_or_stars(constants, configUrl)}")
  r = session.get(configUrl, headers={
    'Accept': '*/*',
    'Referer': f'{EMBED_ORIGIN}/',
    'Origin': EMBED_ORIGIN,
  })
  logResponse(constants, r)
  if not r.ok:
    return f"Player config returned status {r.status_code}", None

  return get_stream_from_config(r.json())

def get_video_iframe_from_text(constants: PluginConstants, text: str) -> Tuple[Optional[str], str]:
  """
  Search for the embed.vhx.tv video player iframe
  """
  soup = BeautifulSoup(text, "html.parser")

  iframe_tag = soup.select_one("iframe#watch-embed") \
    or soup.select_one("iframe[title='Video Player']") \
    or soup.select_one("iframe[src*='embed.vhx.tv/videos/']")
  if not iframe_tag:
    return "HTML does not contain Video Player iframe", ""

  # NOTE: BeautifulSoup already unescapes HTML entities ('&amp;' -> '&')
  href = iframe_tag.get("src")
  if not isinstance(href, str) or not href:
    return "Video Player iframe has no src", ""

  logger.info(f"Extracted iframe href '{token_or_stars(constants, href)}'")
  return None, href

def get_config_url_from_text(text: str) -> Tuple[Optional[str], str]:
  """
  Search for 'window.OTTData.config_url' within the embed.vhx.tv HTML
  """
  match = re.search(r'"config_url"\s*:\s*("(?:[^"\\]|\\.)*")', text)
  if not match:
    return "Video embed does not contain config_url", ""
  # JSON decode, to resolve escapes like '&'
  return None, json.loads(match.group(1))

def get_stream_from_config(config: dict) -> Tuple[Optional[str], Optional[VideoStream]]:
  """
  Pick the HLS stream (AVC, default CDN) from the player.vimeo.com config
  """
  hls = config.get('request', {}).get('files', {}).get('hls', {})
  cdns = hls.get('cdns', {})
  cdn_names = [hls.get('default_cdn')] + [name for name in cdns.keys() if name != hls.get('default_cdn')]
  for cdn_name in cdn_names:
    cdn = cdns.get(cdn_name)
    if not cdn:
      continue
    # 'avc_url' omits av1/hevc renditions, which not every device can decode
    url = cdn.get('avc_url') or cdn.get('url')
    if url:
      logger.debug(f"Using HLS stream of CDN '{cdn_name}'")
      subtitles = [t['url'] for t in config.get('request', {}).get('text_tracks', []) if t.get('url')]
      return None, VideoStream(url=url, subtitles=subtitles)
  return "Player config does not contain an HLS stream", None
