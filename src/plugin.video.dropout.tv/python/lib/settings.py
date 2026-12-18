import xbmcaddon

# NOTE: Use xbmcaddon instead of xbmcplugin.getSetting(handle, ...):
# When the plugin is started via 'RunPlugin(...)' (e.g. from a settings action button),
# there is no valid handle and xbmcplugin.getSetting returns empty values.

def get_setting(id: str) -> str:
  """
  Get an addon setting as string.
  """
  return xbmcaddon.Addon().getSetting(id)

def set_setting(id: str, value: str):
  """
  Set an addon setting (string representation, e.g. '3' for integer settings).
  """
  xbmcaddon.Addon().setSetting(id, value)
