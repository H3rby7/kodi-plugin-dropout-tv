# Dropout TV Kodi Plugin

A [Kodi](https://kodi.tv/) plugin to watch [Dropout TV](https://watch.dropout.tv/help).

Requires a valid subscription to dropout.tv.

*This is a nieche hobby project, so there is no guarantee this plugin will work on your setup*

## Installation / Update

1. Visit the [Releases page](https://github.com/H3rby7/kodi-plugin-dropout-tv/releases)
2. Download the `plugin.video.dropout.tv-(version).zip`
3. Inside Kodi go to `Add-ons` and select `Install from zip file`.
4. Select the downloaded `plugin.video.dropout.tv-(version).zip` file to install it.

## Features

- Browse featured items, series and seasons
- Play videos (HLS)
- Choose which dropout.tv profile to watch with (addon settings, PIN locked profiles are not supported)

## Developing

### Installation

1. Create the zip with `zip_to_homedir.bat` (Kodi caches the zip, restart Kodi after each change)
2. In Kodi: *Add-ons* > *Install from zip file*
3. Enter email and password in the addon settings
4. Recommended: install *InputStream Adaptive* (*Add-ons* > *Install from repository* > *VideoPlayer InputStream*).
   Without it, Kodi's built-in player is used.

### Tooling

```sh
# Validate addon.xml and settings.xml
docker-compose -f dev/tooling/docker-compose.yml up --build
```
### Links

#### Language

https://raw.githubusercontent.com/xbmc/xbmc/master/addons/resource.language.en_gb/resources/strings.po

https://kodi.wiki/view/Language_support

#### Module Addons

https://kodi.wiki/view/Category:Add-on_libraries/modules

#### Good and Mature Example

https://github.com/anxdpanic/plugin.video.youtube
