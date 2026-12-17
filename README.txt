YouTube Audio v.3.5.8 (Portable Windows Release)
================================================

Lightweight desktop YouTube audio player with queue/Mix autoplay and optional YouTube
account sign-in.

QUICK START (WINDOWS)
---------------------
1. Extract the entire folder (or .zip) to a normal location such as Desktop or
   C:\Apps\YouTubeAudio_v.3. Do not run from inside a zipped preview window.
2. Double-click Launch_YouTubeAudio.bat
   That is the only step. Recipients do not need to install Python themselves
   when the runtime\python folder is included. The launcher:
   - uses bundled runtime\python if present, otherwise system Python 3
   - pip-installs packages from requirements.txt on first run
   - then opens the player window
   Do not open youtube_audio_public.py with a different Python.
3. Optional Desktop Shortcut:
   - Run Fix Shortcut Path.cmd if you move the folder, so YouTube Audio.lnk
     still points at Launch_YouTubeAudio.bat
4. Search or paste a URL in the top bar and press Search.

WHAT IS INCLUDED IN THIS PACKAGE (v.3.5.8)
------------------------------------------
- youtube_audio_public.py  : Main application source (v.3.5.8)
- youtube_audio_v.3.5.8.txt: Plain-text snapshot of the main source
- Launch_YouTubeAudio.bat  : One-click launcher (bundled Python + pip + start)
- requirements.txt         : Python packages (truststore, keyboard, pystray,
                             requests, yt-dlp, Pillow, PySide6, pywin32)
- runtime\python           : Bundled Python with app libraries
- runtime\yt_dlp_v2        : Portable yt-dlp 2026.11.23 used by the playback pipeline
- runtime\mpv, bin\        : Audio engine (mpv) and related tools
- youtube_audio_v3.ico     : Application icon
- YouTube Audio.lnk        : Windows shortcut
- Fix Shortcut Path.cmd    : Updates shortcut paths after moving the folder
- README.txt               : Setup and usage guide (this file)
- CHANGELOG.txt            : Version history
- NOTICE.txt               : Version and third-party software notices

OPTIONAL YOUTUBE SIGN-IN & RESTRICTED VIDEOS
--------------------------------------------
- Public Videos: Play immediately without signing in.
- Members-Only, Private, or Age-Restricted Videos: Playback depends on the signed-in
  YouTube account's permissions and YouTube's current streaming checks.
- Keeping Extractors Fresh: Click Update yt-dlp in the top-right corner of the app
  whenever YouTube updates its streaming format requirements.

REQUIREMENTS
------------
- Windows 10 or Windows 11 (64-bit)
- Internet for first-run package checks and YouTube playback
- Bundled runtime\python is enough; system Python 3.10+ is only needed if you
  delete the runtime folder
