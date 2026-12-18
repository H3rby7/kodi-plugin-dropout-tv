from ..logger import getLogger
logger = getLogger(__name__)

import xbmcaddon
import xbmcgui
from typing import List, Optional

from ..api import Profile

def _label2(profile: Profile) -> str:
  addon = xbmcaddon.Addon()
  hints = []
  if profile.get('default_created'):
    hints.append(addon.getLocalizedString(32017))  # Default
  if profile.get('child_mode'):
    hints.append(addon.getLocalizedString(32018))  # Kids
  if profile.get('pin_locked'):
    hints.append(addon.getLocalizedString(32019))  # PIN locked, not supported
  return ' · '.join(hints)

def choose_profile_dialog(profiles: List[Profile], current_index: int) -> Optional[Profile]:
  """
  Show a select dialog with the profiles (name + avatar).

  Returns the chosen profile, or None if cancelled.
  """
  items = []
  for profile in profiles:
    li = xbmcgui.ListItem(label=profile['name'], label2=_label2(profile), offscreen=True)
    if profile.get('profile_image_url'):
      li.setArt({'icon': profile['profile_image_url'], 'thumb': profile['profile_image_url']})
    items.append(li)

  preselect = next((i for i, p in enumerate(profiles) if p['index'] == current_index), -1)
  heading = xbmcaddon.Addon().getLocalizedString(32016)  # Who is watching?
  chosen = xbmcgui.Dialog().select(heading, items, preselect=preselect, useDetails=True)
  if chosen < 0:
    return None
  return profiles[chosen]
