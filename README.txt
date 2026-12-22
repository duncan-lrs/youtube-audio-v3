YouTube Audio v.3.6.3 (Portable Windows Release)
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
   If it reports that requirements.txt is missing, extract the complete ZIP
   folder first; do not copy or run the BAT by itself.
   Do not open youtube_audio_public.py with a different Python.
3. Optional Desktop Shortcut:
   - Run Fix Shortcut Path.cmd to create or update YouTube Audio.lnk in the
     app folder and on the Desktop.
4. Search or paste a URL in the top bar and press Search.

WHAT IS INCLUDED IN THIS PACKAGE (v.3.6.3)
------------------------------------------
- youtube_audio_public.py  : Main application source (v.3.6.3)
- youtube_audio_v.3.6.3.txt: Plain-text snapshot of the main source
- Launch_YouTubeAudio.bat  : One-click launcher (bundled Python + pip + start)
- requirements.txt         : Python packages (truststore, keyboard, pystray,
                             requests, yt-dlp, Pillow, PySide6, pywin32)
- runtime\python           : Bundled Python with app libraries
- runtime\yt_dlp_v2        : Portable yt-dlp 2026.11.23 used by the playback pipeline
- runtime\mpv, bin\        : Audio engine (mpv) and related tools
- youtube_audio_v3.ico     : Application icon
- Fix Shortcut Path.cmd    : Creates or updates app-folder and Desktop shortcuts
- README.txt               : Setup and usage guide (this file)
- CHANGELOG.txt            : Version history
- NOTICE.txt               : Version and third-party software notices

SUBTITLES
---------
- If YouTube provides captions for the current video, a CC button appears beside
  Repeat in the player bar. Turn it on to show captions under the playback controls.
- Use the gear button beside the captions to choose an available language from
  the scrollable list, including YouTube-provided translated or automatic tracks.
  The "Scroll subtitles vertically" checkbox is on by default and can be turned
  off there. It controls the upward entrance and disappearance transitions.
- Captions never wrap. The player reduces the font for long captions, down to a
  readable minimum; any remaining overflow is shown with an ellipsis. The font
  adjusts when you resize the app or choose another language. Captions sit
  directly on the player dock, without a separate black box behind them.
- Videos without available caption tracks do not show the CC button. Caption
  availability and live-caption timing depend on YouTube. If captions cannot be
  loaded, the player displays a plain-language explanation.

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
