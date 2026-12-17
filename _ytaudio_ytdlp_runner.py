import os
import sys

override_dir = os.environ.get("YTDLP_OVERRIDE_DIR")
if not override_dir or not os.path.isdir(override_dir):
    raise RuntimeError("The packaged yt-dlp directory is unavailable.")

sys.path.insert(0, override_dir)

from yt_dlp import main

main()
