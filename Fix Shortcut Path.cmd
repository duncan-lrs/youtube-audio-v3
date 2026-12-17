@echo off
setlocal
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d='%APP_DIR%'; $w=New-Object -ComObject WScript.Shell; foreach($l in @('$d\YouTube Audio.lnk',([Environment]::GetFolderPath('Desktop')+'\YouTube Audio.lnk'))){$s=$w.CreateShortcut($l);$s.TargetPath='$d\Launch_YouTubeAudio.bat';$s.Arguments='';$s.WorkingDirectory=$d;$s.WindowStyle=7;$s.IconLocation='$d\youtube_audio_v3.ico,0';$s.Save()}"
echo Shortcut updated for: %APP_DIR%
start "" "%APP_DIR%\YouTube Audio.lnk"
