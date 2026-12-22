@echo off
setlocal
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
if not exist "%APP_DIR%\Launch_YouTubeAudio.bat" (
  echo ERROR: Launch_YouTubeAudio.bat is missing from this folder.
  echo Extract the complete application folder before fixing the shortcut.
  pause
  exit /b 1
)
set "YTAUDIO_APP_DIR=%APP_DIR%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $d=$env:YTAUDIO_APP_DIR; $w=New-Object -ComObject WScript.Shell; $paths=@((Join-Path $d 'YouTube Audio.lnk'),(Join-Path ([Environment]::GetFolderPath('Desktop')) 'YouTube Audio.lnk')); foreach($p in $paths){$s=$w.CreateShortcut($p);$s.TargetPath=Join-Path $d 'Launch_YouTubeAudio.bat';$s.Arguments='';$s.WorkingDirectory=$d;$s.WindowStyle=1;if(Test-Path (Join-Path $d 'youtube_audio_v3.ico')){$s.IconLocation=(Join-Path $d 'youtube_audio_v3.ico')+',0'};$s.Save()}"
if errorlevel 1 (
  echo ERROR: Windows could not update the shortcuts.
  pause
  exit /b 1
)
echo Shortcut updated for: %APP_DIR%
echo Starting YouTube Audio...
start "" "%APP_DIR%\YouTube Audio.lnk"
