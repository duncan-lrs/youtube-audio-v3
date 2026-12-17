@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title YouTube Audio v.3.5.8 - first-run setup

set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
set "REQ=%APP_DIR%\requirements.txt"
set "APP=%APP_DIR%\youtube_audio_public.py"
set "PY="
set "PYW="

if exist "%APP_DIR%\runtime\python\python.exe" (
  set "PY=%APP_DIR%\runtime\python\python.exe"
  if exist "%APP_DIR%\runtime\python\pythonw.exe" set "PYW=%APP_DIR%\runtime\python\pythonw.exe"
)

if not defined PY (
  where py >nul 2>&1 && (
    for /f "delims=" %%I in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PY=%%I"
  )
)
if not defined PY (
  where python >nul 2>&1 && for /f "delims=" %%I in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "PY=%%I"
)

if not defined PY (
  echo Python 3 was not found.
  echo Install Python 3.12 from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH", then run this file again.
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
    echo pip install failed. Check your internet connection and try again.
    pause
    exit /b 1
  )
)

echo Starting YouTube Audio v.3.5.8...
start "" "%PYW%" "%APP%"
exit /b 0
