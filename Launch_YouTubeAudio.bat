@echo off
setlocal EnableExtensions
cd /d "%~dp0"
if errorlevel 1 (
  echo ERROR: Could not open the application folder.
  pause
  exit /b 1
)

title YouTube Audio v.3.6.3 - first-run setup
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
set "REQ=%APP_DIR%\requirements.txt"
set "APP=%APP_DIR%\youtube_audio_public.py"
set "PY="
set "PYW="

if not exist "%REQ%" (
  echo ERROR: requirements.txt is missing from this folder:
  echo   "%APP_DIR%"
  echo.
  echo Extract the entire YouTubeAudio_v.3.6.3 folder from the ZIP first.
  echo Do not run this BAT from inside the ZIP or copy the BAT by itself.
  pause
  exit /b 1
)
if not exist "%APP%" (
  echo ERROR: youtube_audio_public.py is missing from this folder:
  echo   "%APP_DIR%"
  echo Extract the entire application folder from the ZIP.
  pause
  exit /b 1
)

if exist "%APP_DIR%\runtime\python\python.exe" (
  set "PY=%APP_DIR%\runtime\python\python.exe"
  if exist "%APP_DIR%\runtime\python\pythonw.exe" set "PYW=%APP_DIR%\runtime\python\pythonw.exe"
) else (
  echo Bundled Python was not found. Trying installed Python 3...
  where py >nul 2>&1 && (
    for /f "delims=" %%I in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PY=%%I"
  )
  if not defined PY (
    where python >nul 2>&1 && for /f "delims=" %%I in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "PY=%%I"
  )
)

if not defined PY (
  echo ERROR: Bundled Python and installed Python 3 were not found.
  echo Please extract the complete ZIP, including its runtime folder.
  pause
  exit /b 1
)

if not defined PYW (
  for %%I in ("%PY%") do if exist "%%~dpIpythonw.exe" set "PYW=%%~dpIpythonw.exe"
)
if not defined PYW set "PYW=%PY%"

echo Using: %PY%
"%PY%" -c "import truststore, keyboard, pystray, requests, yt_dlp, PIL, PySide6, PySide6.QtWebEngineWidgets, win32com" >nul 2>&1
if errorlevel 1 (
  echo Installing / updating packages from requirements.txt ...
  "%PY%" -m ensurepip --upgrade >nul 2>&1
  "%PY%" -m pip install --disable-pip-version-check --upgrade -r "%REQ%"
  if errorlevel 1 (
    echo.
    echo ERROR: Package installation failed. Check your internet connection,
    echo then run this file again.
    pause
    exit /b 1
  )
)

echo Starting YouTube Audio v.3.6.3...
start "" "%PYW%" "%APP%"
exit /b 0
