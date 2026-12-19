@echo off
REM Set variables
set "SRC_DIR=src"
set "OUTPUT_DIR=output"
set "LICENSE_PATH=LICENSE.txt"
set "TAR_TARGET_DIR=plugin.video.dropout.tv"
set "ZIP_NAME=plugin.video.dropout.tv.zip"
set "TEMP_ZIP=%TEMP%\%ZIP_NAME%"
set "USER_DIR_ZIP_NAME=%USERPROFILE%\%ZIP_NAME%"

REM Remove old temp zip if exists
IF exist "%TEMP_ZIP%" (
  echo Removing old temp zip: %TEMP_ZIP%
  del /f /q "%TEMP_ZIP%"
)

REM Clear output dir
IF exist "%OUTPUT_DIR%" (
  echo Removing output dir: %OUTPUT_DIR%
  del /f /q "%OUTPUT_DIR%"
)

REM Copy sources as new output dir
echo Adding - sources from: %SRC_DIR%
xcopy /s /f /q /y "%SRC_DIR%" "%OUTPUT_DIR%"

REM Add license to output dir
echo Adding - license from: %LICENSE_PATH%
copy "%LICENSE_PATH%" "%OUTPUT_DIR%\%TAR_TARGET_DIR%\%LICENSE_PATH%"

REM Create zip
echo Creating zip from output dir as: %TEMP_ZIP%
tar -a -c -C "%OUTPUT_DIR%" -f "%TEMP_ZIP%" "%TAR_TARGET_DIR%"

REM Remove old zip in USER DIR if exists
IF exist "%USER_DIR_ZIP_NAME%" (
  echo Removing zip in user dir: %USER_DIR_ZIP_NAME%
  del /f /q "%USER_DIR_ZIP_NAME%"
)

REM Move the zip to user's home directory
echo Moving new zip to user dir as: %USER_DIR_ZIP_NAME%
move /y "%TEMP_ZIP%" "%USER_DIR_ZIP_NAME%"

echo.
echo.
echo ***** Zip created at: %USER_DIR_ZIP_NAME% *****
echo.
echo Note that KODI caches the filesystem access
echo (This means install plugin from 'zip' requires a KODI restart after each change of the zip file...)
pause
