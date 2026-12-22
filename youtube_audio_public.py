import os as _os_guard
_os_guard.environ['PATH'] = _os_guard.pathsep.join(
    p for p in _os_guard.environ.get('PATH', '').split(_os_guard.pathsep)
    if 'python312\\scripts' not in p.lower() and not _os_guard.path.exists(_os_guard.path.join(p, 'yt-dlp.exe'))
)
import ctypes as _boot_ctypes
try:
    _k32 = _boot_ctypes.windll.kernel32
    _hwnd = _k32.GetConsoleWindow()
    _pids = (_boot_ctypes.c_uint * 4)()
    _cnt = _k32.GetConsoleProcessList(_pids, 4)
    if _hwnd and _cnt <= 2:
        _boot_ctypes.windll.user32.ShowWindow(_hwnd, 0)
except Exception:
    pass
import os as _boot_os, sys as _boot_sys, traceback as _boot_tb
try:
    _boot_dir = _boot_os.path.dirname(_boot_os.path.abspath(__file__))
    _boot_os.chdir(_boot_dir)
    _boot_log = _boot_os.path.join(_boot_dir, "shortcut_crash.log")
    if _boot_sys.stdout is None:
        _boot_sys.stdout = open(_boot_os.devnull, "w", encoding="utf-8")
    if _boot_sys.stderr is None:
        _boot_sys.stderr = open(_boot_log, "w", encoding="utf-8", buffering=1)
    def _boot_excepthook(exc_type, exc_value, exc_tb):
        with open(_boot_log, "a", encoding="utf-8") as _f:
            _boot_tb.print_exception(exc_type, exc_value, exc_tb, file=_f)
    _boot_sys.excepthook = _boot_excepthook
except Exception:
    pass
import atexit
import base64
from bisect import bisect_right
from collections import OrderedDict, deque
import ctypes
from ctypes import wintypes
from email.utils import parsedate_to_datetime
import hashlib
import html
import io
import json
import math
import os
for _rt_sub in ("deno", "mpv"):
    _rt_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runtime", _rt_sub)
    if os.path.isdir(_rt_p) and _rt_p not in os.environ.get("PATH", ""):
        os.environ["PATH"] = _rt_p + os.pathsep + os.environ.get("PATH", "")
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.parse
import uuid
import webbrowser

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

    for _rt_sub in ("mpv", "deno"):
        _rt_dir = os.path.join(APP_DIR, "runtime", _rt_sub)
        if os.path.isdir(_rt_dir):
            os.environ["PATH"] = _rt_dir + os.pathsep + os.environ.get("PATH", "")

os.environ["PATH"] = os.path.join(APP_DIR, "bin") + os.pathsep + os.environ.get("PATH", "")

YTDLP_OVERRIDE_DIR = os.path.join(APP_DIR, "runtime", "yt_dlp_v2")
if os.path.isdir(os.path.join(YTDLP_OVERRIDE_DIR, "yt_dlp")) and YTDLP_OVERRIDE_DIR not in sys.path:
    sys.path.insert(0, YTDLP_OVERRIDE_DIR)


def _bootstrap_third_party_deps():
    """Install missing pip packages (or switch to bundled runtime Python) before GUI imports."""
    if os.environ.get("YTAUDIO_SKIP_BOOTSTRAP") == "1":
        return

    bundled = os.path.join(APP_DIR, "runtime", "python", "python.exe")
    bundled_w = os.path.join(APP_DIR, "runtime", "python", "pythonw.exe")
    here = os.path.normcase(os.path.abspath(sys.executable))

    def _same_exe(path: str) -> bool:
        try:
            return os.path.normcase(os.path.abspath(path)) == here
        except Exception:
            return False

    def _relaunch(exe: str, extra_env: dict | None = None):
        script = os.path.abspath(__file__)
        env = os.environ.copy()
        if extra_env:
            env.update(extra_env)
        subprocess.Popen(
            [exe, script, *sys.argv[1:]],
            cwd=APP_DIR,
            env=env,
            close_fds=False,
        )
        os._exit(0)

    if os.path.isfile(bundled) and not (_same_exe(bundled) or (os.path.isfile(bundled_w) and _same_exe(bundled_w))):
        _relaunch(
            bundled_w if os.path.isfile(bundled_w) else bundled,
            extra_env={"YTAUDIO_USING_BUNDLE": "1"},
        )

    required = (
        ("truststore", "truststore"),
        ("keyboard", "keyboard"),
        ("pystray", "pystray"),
        ("requests", "requests"),
        ("yt_dlp", "yt-dlp[default]"),
        ("PIL", "Pillow"),
        ("PySide6", "PySide6"),
        ("win32com", "pywin32"),
    )
    missing_pkgs: list[str] = []
    for mod, pkg in required:
        try:
            __import__(mod)
        except Exception:
            missing_pkgs.append(pkg)

    try:
        __import__("PySide6.QtWebEngineWidgets")
    except Exception:
        missing_pkgs.append("PySide6-Addons")

    if not missing_pkgs:
        return
    if os.environ.get("YTAUDIO_PIP_DONE") == "1":
        raise SystemExit(
            "Python packages are still missing after pip: "
            + ", ".join(dict.fromkeys(missing_pkgs))
        )

    def _show_console():
        try:
            kernel32 = ctypes.windll.kernel32
            if kernel32.GetConsoleWindow() == 0:
                kernel32.AllocConsole()
            hwnd = kernel32.GetConsoleWindow()
            if hwnd:
                ctypes.windll.user32.ShowWindow(hwnd, 1)
            sys.stdout = open("CONOUT$", "w", encoding="utf-8", errors="replace")
            sys.stderr = sys.stdout
        except Exception:
            pass

    _show_console()
    print("YouTube Audio is installing missing Python packages. This runs once...")
    print("Missing: " + ", ".join(dict.fromkeys(missing_pkgs)))
    req_file = os.path.join(APP_DIR, "requirements.txt")
    pip_cmd = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--upgrade"]
    if os.path.isfile(req_file):
        pip_cmd += ["-r", req_file]
    else:
        pip_cmd += list(dict.fromkeys(missing_pkgs))
    try:
        subprocess.check_call([sys.executable, "-m", "ensurepip", "--upgrade"])
    except Exception:
        pass
    try:
        subprocess.check_call(pip_cmd)
    except Exception as exc:
        print("Package install failed:", exc)
        print("From this folder run:")
        print("  python -m pip install -r requirements.txt")
        try:
            input("Press Enter to close...")
        except Exception:
            time.sleep(8)
        os._exit(1)

    _relaunch(sys.executable, extra_env={"YTAUDIO_PIP_DONE": "1"})


_bootstrap_third_party_deps()

APP_PRODUCT_ID = "YouTubeAudioV3"
APP_AUMID = "Local.YouTubeAudio.Player.v3"


def _resolve_data_dir() -> str:
    base = os.environ.get("LOCALAPPDATA") or APP_DIR
    path = os.path.join(base, APP_PRODUCT_ID)
    os.makedirs(path, exist_ok=True)
    return path


DATA_DIR = _resolve_data_dir()

def _install_pure_python_ytdlp_wheel(override_dir):
    import io as _io, json as _json, os as _os, re as _re, shutil as _shutil, urllib.request as _req, zipfile as _zip
    _os.makedirs(override_dir, exist_ok=True)
    with _req.urlopen("https://pypi.org/pypi/yt-dlp/json", timeout=25) as _r:
        _meta = _json.loads(_r.read().decode("utf-8"))
    _ver = _meta["info"]["version"]
    _url = next(_u["url"] for _u in _meta["urls"] if _u["packagetype"] == "bdist_wheel")
    with _req.urlopen(_url, timeout=40) as _r:
        _data = _r.read()
    _pkg = _os.path.join(override_dir, "yt_dlp")
    if _os.path.isdir(_pkg):
        _shutil.rmtree(_pkg)
    for _entry in _os.listdir(override_dir):
        if _re.match(r"^yt_dlp-[^/]+\.dist-info$", _entry):
            _shutil.rmtree(_os.path.join(override_dir, _entry), ignore_errors=True)
    with _zip.ZipFile(_io.BytesIO(_data)) as _zf:
        for _name in _zf.namelist():
            if _name.startswith("yt_dlp/") or _re.match(r"^yt_dlp-[^/]+\.dist-info/", _name):
                _zf.extract(_name, override_dir)
    return _ver

COOKIES_FILE = os.path.join(DATA_DIR, "cookies.txt")
SESSION_COOKIES_FILE = os.path.join(DATA_DIR, "session_cookies.json")
SETUP_STATE_FILE = os.path.join(DATA_DIR, "setup_state.json")
WEBENGINE_PROFILE_DIR = os.path.join(DATA_DIR, "webengine_profile")
_MEIPASS_DIR = getattr(sys, "_MEIPASS", APP_DIR)
_LOCAL_ICON = os.path.join(APP_DIR, "youtube_audio_v3.ico")
_INTERNAL_ICON = os.path.join(_MEIPASS_DIR, "youtube_audio_v3.ico")
APP_ICON_FILE = _LOCAL_ICON if os.path.exists(_LOCAL_ICON) else _INTERNAL_ICON
if os.name == "nt":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_AUMID)
    except Exception:
        pass

STARTUP_LOG = os.path.join(DATA_DIR, "startup_error.log")


# ---------------- Cookie Persistence Helpers (Shared with Login Popup) ----------------
def _atomic_replace(src: str, dst: str, retries: int = 6):
    last_err = None
    for attempt in range(retries):
        try:
            os.replace(src, dst)
            return
        except PermissionError as e:
            last_err = e
            time.sleep(0.05 * (attempt + 1))
    if last_err:
        raise last_err


def _remove_temp_file(path: str | None):
    if not path:
        return
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def _parse_cookie_expiry(raw_exp) -> int | None:
    if raw_exp is None or raw_exp == "":
        return None
    if isinstance(raw_exp, (int, float)):
        val = int(raw_exp)
        return val if val > 0 else None
    text = str(raw_exp).strip()
    if text.isdigit():
        val = int(text)
        return val if val > 0 else None
    try:
        dt = parsedate_to_datetime(text)
        if dt is not None:
            val = int(dt.timestamp())
            return val if val > 0 else None
    except Exception:
        pass
    return None


def write_cookies_to_disk(records: list[dict]):
    unique: dict[tuple[str, str, str], dict] = {}
    for rec in records:
        name = str(rec.get("name", "")).strip()
        value = str(rec.get("value", "")).strip()
        domain = str(rec.get("domain", "")).strip()
        path = str(rec.get("path") or "/").strip() or "/"
        if not name or not domain:
            continue
        if domain.startswith("http://") or domain.startswith("https://"):
            domain = urllib.parse.urlparse(domain).hostname or domain
        if not domain.startswith(".") and "." in domain and not name.startswith("__Host-"):
            domain = "." + domain
        exp = _parse_cookie_expiry(rec.get("expires"))
        secure = bool(rec.get("secure", True))
        http_only = bool(rec.get("http_only", False))
        unique[(domain, path, name)] = {
            "name": name,
            "value": value,
            "domain": domain,
            "path": path,
            "expires": exp,
            "secure": secure,
            "http_only": http_only,
        }

    ordered = sorted(unique.values(), key=lambda c: (c["domain"], c["path"], c["name"]))
    default_expiry = int(time.time()) + 365 * 24 * 3600
    netscape_lines = [
        "# Netscape HTTP Cookie File",
        "# Generated by YouTube Audio Built-in Sign-In",
        "",
    ]
    for c in ordered:
        exp_val = c["expires"] if (c["expires"] and c["expires"] > 0) else default_expiry
        domain_str = f"#HttpOnly_{c['domain']}" if c["http_only"] else c["domain"]
        flag = "TRUE" if c["domain"].startswith(".") else "FALSE"
        secure_str = "TRUE" if c["secure"] else "FALSE"
        netscape_lines.append(
            f"{domain_str}\t{flag}\t{c['path']}\t{secure_str}\t{exp_val}\t{c['name']}\t{c['value']}"
        )

    os.makedirs(DATA_DIR, exist_ok=True)
    with _COOKIE_IO_LOCK:
        tmp_txt = os.path.join(DATA_DIR, f".cookies_{os.getpid()}_{uuid.uuid4().hex[:6]}.tmp")
        tmp_json = os.path.join(DATA_DIR, f".session_cookies_{os.getpid()}_{uuid.uuid4().hex[:6]}.tmp")
        try:
            with open(tmp_txt, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(netscape_lines) + "\n")
            _atomic_replace(tmp_txt, COOKIES_FILE)

            with open(tmp_json, "w", encoding="utf-8") as jf:
                json.dump(ordered, jf, indent=2)
            _atomic_replace(tmp_json, SESSION_COOKIES_FILE)
        finally:
            _remove_temp_file(tmp_txt)
            _remove_temp_file(tmp_json)


def _records_have_full_youtube_auth(records: list[dict]) -> bool:
    yt_names = {
        str(c.get("name", "")).strip()
        for c in records
        if "youtube.com" in str(c.get("domain", "")).lower()
    }
    has_sapisid = bool(yt_names & {"SAPISID", "__Secure-3PAPISID", "__Secure-1PAPISID"})
    has_session = bool(yt_names & {"SID", "__Secure-3PSID", "__Secure-1PSID", "SSID"})
    return has_sapisid and has_session


def _collect_webview_cookies(win) -> list[dict]:
    records = []
    seen = set()

    def add_cookie(c):
        if isinstance(c, dict):
            name = c.get("name") or c.get("Name") or ""
            val = c.get("value") or c.get("Value") or ""
            dom = c.get("domain") or c.get("Domain") or ".youtube.com"
            path = c.get("path") or c.get("Path") or "/"
            exp = c.get("expires") or c.get("Expires")
            sec = c.get("secure") if "secure" in c else c.get("IsSecure", True)
            http_only = c.get("httpOnly") if "httpOnly" in c else c.get("IsHttpOnly", False)
        else:
            name = getattr(c, "name", None) or getattr(c, "Name", "")
            val = getattr(c, "value", None) or getattr(c, "Value", "")
            dom = getattr(c, "domain", None) or getattr(c, "Domain", ".youtube.com")
            path = getattr(c, "path", None) or getattr(c, "Path", "/")
            exp = getattr(c, "expires", None) or getattr(c, "Expires", None)
            sec = getattr(c, "secure", None)
            if sec is None:
                sec = getattr(c, "IsSecure", True)
            http_only = getattr(c, "http_only", None)
            if http_only is None:
                http_only = getattr(c, "IsHttpOnly", False)

        key = (str(dom), str(path), str(name))
        if name and key not in seen:
            seen.add(key)
            records.append(
                {
                    "name": str(name),
                    "value": str(val),
                    "domain": str(dom),
                    "path": str(path),
                    "expires": exp,
                    "secure": bool(sec),
                    "http_only": bool(http_only),
                }
            )

    try:
        raw_list = win.get_cookies() or []
        for item in raw_list:
            add_cookie(item)
    except Exception:
        pass

    try:
        native = getattr(win, "native", None)
        webview = getattr(native, "webview", None) if native else None
        core = getattr(webview, "CoreWebView2", None) if webview else None
        cm = getattr(core, "CookieManager", None) if core else None
        if cm is not None:
            for target_url in ("https://www.youtube.com", "https://accounts.google.com", "https://google.com"):
                task = cm.GetCookiesAsync(target_url)
                deadline = time.time() + 3.0
                while not getattr(task, "IsCompleted", True) and time.time() < deadline:
                    time.sleep(0.03)
                res = getattr(task, "Result", None)
                if res is not None:
                    count = getattr(res, "Count", 0)
                    for i in range(count):
                        add_cookie(res.GetValueAtIndex(i))
    except Exception:
        pass

    return records


# ---------------- Crash Logger & Single Instance Guard ----------------
def _log_unhandled_exception(exc_type, exc_value, exc_tb):
    try:
        with open(STARTUP_LOG, "w", encoding="utf-8") as f:
            traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
    except Exception:
        pass
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _log_unhandled_exception

SINGLE_INSTANCE_PORT = 47633
_SINGLE_INSTANCE_LOCK = None


def _notify_existing_instance_and_exit():
    import socket

    try:
        with socket.create_connection(("127.0.0.1", SINGLE_INSTANCE_PORT), timeout=0.8) as s:
            s.sendall(b"SHOW")
    except Exception:
        pass
    sys.exit(0)


def _acquire_single_instance_or_exit():
    global _SINGLE_INSTANCE_LOCK
    if os.name == "nt":
        kernel32 = ctypes.windll.kernel32
        mutex = kernel32.CreateMutexW(None, False, "Local\\YouTubeAudioV3SingleInstanceMutex")
        last_err = kernel32.GetLastError()
        if last_err == 183:  # ERROR_ALREADY_EXISTS
            _notify_existing_instance_and_exit()
        _SINGLE_INSTANCE_LOCK = mutex
    else:
        import socket

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("127.0.0.1", SINGLE_INSTANCE_PORT))
            s.listen(1)
            _SINGLE_INSTANCE_LOCK = s
        except OSError:
            _notify_existing_instance_and_exit()


if "--preflight" not in sys.argv:
    _acquire_single_instance_or_exit()


# ---------------- PySide6 GPU-Accelerated Runtime Setup ----------------
os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
os.environ.setdefault("QSG_RHI_PREFER_SOFTWARE_RENDERER", "0")

try:
    import truststore

    truststore.inject_into_ssl()
except Exception:
    pass

import keyboard
import pystray
import requests
import yt_dlp
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QObject,
    QPoint,
    QPointF,
    QProcess,
    QRect,
    QRectF,
    QSize,
    Qt,
    QTimer,
    QUrl,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QCursor,
    QFont,
    QFontMetrics,
    QIcon,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QSurfaceFormat,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStyle,
    QStyleOptionButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


# ---------------- Configuration & DESIGN.md Tokens ----------------
APP_NAME = "YouTube Audio"
APP_VERSION = "3.6.3"
APP_LAST_UPDATED = "Dec 18, 2026"
APP_PUBLISHER = "YouTube Audio"
SHORTCUT_NAME = "YouTube Audio.lnk"
UNINSTALL_REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\YouTubeAudioV3"

UNINSTALL_SCRIPT = os.path.join(DATA_DIR, "uninstall_youtube_audio.ps1")
MPV_PIPE = r"\\.\pipe\youtube_audio_v3_mpv"
WATCH_MARK_SECONDS = 30
SEARCH_LIMIT = 10
MAX_TRACK_RETRIES = 3
MAX_CONSECUTIVE_TRACK_FAILURES = 3
STALL_TIMEOUT_SECONDS = 35.0
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# Foggy Charcoal & Sage Design System Tokens (DESIGN.md)
TOKEN_BG_PRIMARY = "#1C1C1E"       # Apple Dark Mode Canvas
TOKEN_BG_SECONDARY = "#242426"     # Apple Elevated Card Surface
TOKEN_BG_ELEVATED = "#2C2C2E"      # Apple Floating Dock
TOKEN_BG_TERTIARY = "#2C2C2E"      # Apple Input & Inactive Tab Surface
TOKEN_ROW_HOVER = "#262629"        # Track Row Hover
TOKEN_ROW_PRESSED = "#323236"      # Track Row Pressed
TOKEN_ROW_ACTIVE = "#2C2C2E"       # Active Track Row Tint
TOKEN_ACCENT_PRIMARY = "#1C1C1E"   # Apple Dark Mode Gray Accent
TOKEN_ACCENT_HOVER = "#2C2C2E"     # Apple Hover Highlight
TOKEN_ACCENT_ACTIVE = "#141416"    # Apple Pressed State
TOKEN_ACCENT_SUBTLE = "#2C2C2E"    # Apple Pill & Badge Surface
TOKEN_TEXT_PRIMARY = "#FFFFFF"     # Crisp White Primary Text
TOKEN_TEXT_SECONDARY = "#AEAEB2"   # Apple Secondary Label Gray
TOKEN_TEXT_MUTED = "#8E8E93"       # Apple Muted Label Gray
TOKEN_BORDER_SUBTLE = "#2C2C2E"    # Apple Hairline Divider
TOKEN_BORDER_FOCUS = "#3A3A3C"     # Apple Control & Focus Border
TOKEN_STATUS_WARNING = "#D4A359"   # Warm Amber (Buffering/retry notices)
TOKEN_STATUS_ERROR = "#D16D6A"     # Muted Coral (Stream errors)

UI_FONT_FAMILY = "Segoe UI Variable Text"

_SESSION_LOCK = threading.Lock()
_COOKIE_IO_LOCK = threading.Lock()
_WRAPPER_IO_LOCK = threading.Lock()


# ---------------- Per-Call Cookie Snapshot & Static yt-dlp Wrapper ----------------
def _create_cookie_snapshot() -> str | None:
    with _COOKIE_IO_LOCK:
        if not os.path.exists(COOKIES_FILE):
            return None
        try:
            snap = os.path.join(
                tempfile.gettempdir(),
                f"ytaudio_ck_{os.getpid()}_{uuid.uuid4().hex[:8]}.txt",
            )
            shutil.copy2(COOKIES_FILE, snap)
            return snap
        except Exception:
            return None


def _find_mpv_executable() -> str:
    for path in (
        os.path.join(APP_DIR, "runtime", "mpv", "mpv.exe"),
        os.path.join(APP_DIR, "runtime", "mpv", "mpv.unverified.exe"),
        os.path.join(APP_DIR, "mpv.exe"),
    ):
        if os.path.isfile(path):
            return path

    found = shutil.which("mpv.exe")
    if not found:
        found = shutil.which("mpv")
    if found and found.lower().endswith(".com"):
        companion_exe = found[:-4] + ".exe"
        found = companion_exe if os.path.isfile(companion_exe) else shutil.which("mpv.exe")
    if found and os.path.isfile(found):
        return found

    local_app = os.environ.get("LOCALAPPDATA", "")
    prog_files = os.environ.get("ProgramFiles", r"C:\Program Files")
    for path in (
        os.path.join(APP_DIR, "mpv.exe"),
        os.path.join(local_app, "Microsoft", "WinGet", "Links", "mpv.exe"),
        os.path.join(local_app, "Programs", "mpv", "mpv.exe"),
        os.path.join(prog_files, "mpv", "mpv.exe"),
        os.path.join(os.path.expanduser("~"), "scoop", "shims", "mpv.exe"),
    ):
        if path and os.path.isfile(path):
            return path
    return "mpv"

def _ensure_static_ytdl_wrapper() -> str | None:
    if os.name != "nt" or getattr(sys, "frozen", False):
        return None
    wrapper_bat = os.path.join(APP_DIR, "_ytaudio_ytdlp_wrapper.bat")
    runner_py = os.path.join(APP_DIR, "_ytaudio_ytdlp_runner.py")
    py_exe = sys.executable
    if py_exe.lower().endswith("pythonw.exe"):
        console_py = py_exe[:-5] + ".exe"
        if os.path.exists(console_py):
            py_exe = console_py
    if not os.path.exists(py_exe):
        py_exe = "python"
    desired = (
        "@echo off\r\n"
        f'set "YTDLP_OVERRIDE_DIR={YTDLP_OVERRIDE_DIR}"\r\n'
        "if defined YTAUDIO_COOKIES (\r\n"
        f'  "{py_exe}" "{runner_py}" --cookies "%YTAUDIO_COOKIES%" %*\r\n'
        ") else (\r\n"
        f'  "{py_exe}" "{runner_py}" %*\r\n'
        ")\r\n"
    )
    with _WRAPPER_IO_LOCK:
        try:
            if os.path.exists(wrapper_bat):
                with open(wrapper_bat, "r", encoding="utf-8", errors="ignore") as f:
                    if f.read() == desired:
                        return wrapper_bat
            tmp_bat = os.path.join(APP_DIR, f"._ytaudio_wrap_{os.getpid()}_{uuid.uuid4().hex[:6]}.bat")
            with open(tmp_bat, "w", encoding="utf-8", newline="") as f:
                f.write(desired)
            _atomic_replace(tmp_bat, wrapper_bat)
            return wrapper_bat
        except Exception:
            return wrapper_bat if os.path.exists(wrapper_bat) else None



PAGE_SETUP = 0
PAGE_SIGNIN = 1
PAGE_PLAYER = 2
SIGNIN_URL = (
    "https://accounts.google.com/ServiceLogin?service=youtube&uilel=3&passive=true"
    "&continue=https%3A%2F%2Fwww.youtube.com%2Fsignin%3Faction_handle_signin%3Dtrue"
    "%26app%3Ddesktop%26hl%3Den%26next%3Dhttps%253A%252F%252Fwww.youtube.com%252F&hl=en"
)


def load_setup_state() -> dict:
    try:
        if os.path.exists(SETUP_STATE_FILE):
            with open(SETUP_STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    except Exception:
        pass
    return {}


def save_setup_state(**updates) -> dict:
    state = load_setup_state()
    state.update(updates)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        tmp_path = os.path.join(DATA_DIR, f".setup_state_{os.getpid()}_{uuid.uuid4().hex[:6]}.tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        _atomic_replace(tmp_path, SETUP_STATE_FILE)
    except Exception:
        pass
    return state


def refresh_os_path() -> None:
    if os.name != "nt":
        return
    try:
        import winreg

        parts: list[str] = []
        for root, subkey in (
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
            (winreg.HKEY_CURRENT_USER, r"Environment"),
        ):
            try:
                with winreg.OpenKey(root, subkey) as k:
                    val, _ = winreg.QueryValueEx(k, "Path")
                    if isinstance(val, str) and val:
                        parts.extend(os.path.expandvars(p) for p in val.split(os.pathsep) if p.strip())
            except Exception:
                pass
        cur_parts = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p.strip()]
        seen = {os.path.normcase(os.path.normpath(p)) for p in cur_parts}
        for p in parts:
            norm = os.path.normcase(os.path.normpath(p))
            if norm not in seen and os.path.isdir(p):
                cur_parts.append(p)
                seen.add(norm)
        os.environ["PATH"] = os.pathsep.join(cur_parts)
    except Exception:
        pass


def _prefer_mpv_exe(candidate: str | None) -> str | None:
    if not candidate:
        return None
    p = os.path.expandvars(os.path.expanduser(str(candidate).strip().strip(chr(34))))
    if not p:
        return None
    if os.path.isdir(p):
        exe_in_dir = os.path.join(p, "mpv.exe")
        return exe_in_dir if os.path.isfile(exe_in_dir) else None
    if p.lower().endswith(".com"):
        exe_cand = p[:-4] + ".exe"
        if os.path.isfile(exe_cand):
            return exe_cand
    if os.path.isfile(p):
        return p
    found = shutil.which(p)
    if found:
        if found.lower().endswith(".com"):
            exe_cand = found[:-4] + ".exe"
            if os.path.isfile(exe_cand):
                return exe_cand
        return found
    return None


def resolve_mpv_executable() -> str | None:
    env_path = _prefer_mpv_exe(os.environ.get("YTAUDIO_MPV"))
    if env_path:
        return env_path
    bundled_candidates = [
        os.path.join(APP_DIR, "runtime", "mpv", "mpv.exe"),
        os.path.join(_MEIPASS_DIR, "runtime", "mpv", "mpv.exe"),
        os.path.join(APP_DIR, "mpv.exe"),
    ]
    for bc in bundled_candidates:
        if os.path.isfile(bc):
            return bc
    state = load_setup_state()
    stored = _prefer_mpv_exe(str(state.get("mpv") or ""))
    if stored:
        return stored
    refresh_os_path()
    found = _prefer_mpv_exe(shutil.which("mpv.exe") or shutil.which("mpv"))
    if found:
        return found
    guesses = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "mpv", "mpv.exe"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "MPV Player", "mpv.exe"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "mpv", "mpv.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "mpv", "mpv.exe"),
    ]
    for g in guesses:
        if g and os.path.isfile(g):
            return g
    return None



# ---------------- App Icon, Windows Uninstall Entry & DWM Titlebar ----------------
def ensure_app_icon() -> str:
    if os.path.exists(APP_ICON_FILE):
        return APP_ICON_FILE
    try:
        sizes = [16, 24, 32, 48, 64, 128, 256]
        icons = []
        for s in sizes:
            img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            pad = max(1, s // 16)
            r_outer = max(3, int(s * 0.22))
            draw.rounded_rectangle((pad, pad, s - pad - 1, s - pad - 1), radius=r_outer, fill=(25, 28, 29, 255))
            bx1, by1 = int(s * 0.16), int(s * 0.24)
            bx2, by2 = int(s * 0.84), int(s * 0.76)
            draw.rounded_rectangle((bx1, by1, bx2, by2), radius=max(2, int(s * 0.14)), fill=(139, 168, 142, 255))
            tri = [
                (int(s * 0.42), int(s * 0.36)),
                (int(s * 0.42), int(s * 0.64)),
                (int(s * 0.64), int(s * 0.50)),
            ]
            draw.polygon(tri, fill=(25, 28, 29, 255))
            icons.append(img)
        icons[-1].save(APP_ICON_FILE, format="ICO", sizes=[(s, s) for s in sizes], append_images=icons[:-1])
    except Exception as e:
        print(f"[Icon generation warning]: {e}")
    return APP_ICON_FILE


def register_windows_installed_app():
    return _yt_audio_ensure_shortcuts()


# ---------------- Color Math & Ambient Palette Helpers ----------------
def _clamp_u8(val: float) -> int:
    return max(0, min(255, int(round(val))))


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{_clamp_u8(rgb[0]):02X}{_clamp_u8(rgb[1]):02X}{_clamp_u8(rgb[2]):02X}"


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _blend_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        _clamp_u8(c1[0] + (c2[0] - c1[0]) * t),
        _clamp_u8(c1[1] + (c2[1] - c1[1]) * t),
        _clamp_u8(c1[2] + (c2[2] - c1[2]) * t),
    )


def _extract_ambient_colors(pil_img: Image.Image) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    small = pil_img.convert("RGB").resize((36, 36), Image.Resampling.BILINEAR)
    pixels = list((small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata()))
    if not pixels:
        return _hex_to_rgb(TOKEN_ACCENT_PRIMARY), _hex_to_rgb(TOKEN_BG_SECONDARY)

    buckets: dict[tuple[int, int, int], list[float | int]] = {}
    for r, g, b in pixels:
        mx, mn = max(r, g, b), min(r, g, b)
        sat = (mx - mn) / max(1.0, float(mx))
        lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
        if lum < 0.08 or lum > 0.94:
            continue
        weight = 1.0 + (sat * 2.8)
        key = (r // 24, g // 24, b // 24)
        if key not in buckets:
            buckets[key] = [0.0, 0.0, 0.0, 0.0]
        buckets[key][0] += r * weight
        buckets[key][1] += g * weight
        buckets[key][2] += b * weight
        buckets[key][3] += weight

    if not buckets:
        avg_r = sum(p[0] for p in pixels) // len(pixels)
        avg_g = sum(p[1] for p in pixels) // len(pixels)
        avg_b = sum(p[2] for p in pixels) // len(pixels)
        base = (avg_r, avg_g, avg_b)
        return base, base

    ranked = sorted(buckets.values(), key=lambda x: x[3], reverse=True)
    w0 = ranked[0][3]
    primary = (int(ranked[0][0] / w0), int(ranked[0][1] / w0), int(ranked[0][2] / w0))
    secondary = primary
    for cand in ranked[1:]:
        cw = cand[3]
        c_rgb = (int(cand[0] / cw), int(cand[1] / cw), int(cand[2] / cw))
        dist = abs(primary[0] - c_rgb[0]) + abs(primary[1] - c_rgb[1]) + abs(primary[2] - c_rgb[2])
        if dist > 65:
            secondary = c_rgb
            break
    return primary, secondary


def _build_idle_theme() -> dict[str, str]:
    return {
        "bg": TOKEN_BG_PRIMARY,
        "surface": TOKEN_BG_SECONDARY,
        "surface_alt": TOKEN_BG_TERTIARY,
        "dock": TOKEN_BG_ELEVATED,
        "row_hover": TOKEN_ROW_HOVER,
        "row_pressed": TOKEN_ROW_PRESSED,
        "row_active": TOKEN_ROW_ACTIVE,
        "accent": TOKEN_ACCENT_PRIMARY,
        "accent_hover": TOKEN_ACCENT_HOVER,
        "accent_active": TOKEN_ACCENT_ACTIVE,
        "accent_subtle": TOKEN_ACCENT_SUBTLE,
        "border": TOKEN_BORDER_SUBTLE,
        "border_focus": TOKEN_BORDER_FOCUS,
    }


def _build_ambient_theme(primary: tuple[int, int, int], secondary: tuple[int, int, int]) -> dict[str, str]:
    # Subtle atmospheric tint (~6-10%) blended over Foggy Charcoal & Sage base tokens
    charcoal_base = _hex_to_rgb(TOKEN_BG_PRIMARY)
    surface_base = _hex_to_rgb(TOKEN_BG_SECONDARY)
    dock_base = _hex_to_rgb(TOKEN_BG_ELEVATED)
    sage_base = _hex_to_rgb(TOKEN_ACCENT_PRIMARY)
    sage_hover_base = _hex_to_rgb(TOKEN_ACCENT_HOVER)

    bg_rgb = _blend_rgb(charcoal_base, primary, 0.06)
    surf_rgb = _blend_rgb(surface_base, secondary, 0.07)
    dock_rgb = _blend_rgb(dock_base, primary, 0.08)
    row_active_rgb = _blend_rgb(_hex_to_rgb(TOKEN_ROW_ACTIVE), primary, 0.14)
    accent_rgb = _blend_rgb(sage_base, primary, 0.22)
    accent_hover_rgb = _blend_rgb(sage_hover_base, primary, 0.22)

    return {
        "bg": _rgb_to_hex(bg_rgb),
        "surface": _rgb_to_hex(surf_rgb),
        "surface_alt": TOKEN_BG_TERTIARY,
        "dock": _rgb_to_hex(dock_rgb),
        "row_hover": TOKEN_ROW_HOVER,
        "row_pressed": TOKEN_ROW_PRESSED,
        "row_active": _rgb_to_hex(row_active_rgb),
        "accent": _rgb_to_hex(accent_rgb),
        "accent_hover": _rgb_to_hex(accent_hover_rgb),
        "accent_active": TOKEN_ACCENT_ACTIVE,
        "accent_subtle": TOKEN_ACCENT_SUBTLE,
        "border": TOKEN_BORDER_SUBTLE,
        "border_focus": TOKEN_BORDER_FOCUS,
    }


def _render_rounded_artwork_pixmap(
    pil_img: Image.Image,
    target_w: int,
    target_h: int,
    radius: int,
    dpr: float = 1.0,
) -> QPixmap:
    pw = max(1, int(round(target_w * dpr)))
    ph = max(1, int(round(target_h * dpr)))
    pr = max(1, int(round(radius * dpr)))

    src = pil_img.convert("RGB")
    sw, sh = src.size
    target_ratio = pw / max(1, ph)
    src_ratio = sw / max(1, sh)
    if src_ratio > target_ratio:
        new_w = max(1, int(round(sh * target_ratio)))
        x0 = (sw - new_w) // 2
        src = src.crop((x0, 0, x0 + new_w, sh))
    elif src_ratio < target_ratio:
        new_h = max(1, int(round(sw / target_ratio)))
        y0 = (sh - new_h) // 2
        src = src.crop((0, y0, sw, y0 + new_h))

    src = src.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (pw, ph), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=pr, fill=255)
    out = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    out.paste(src, (0, 0), mask)

    raw_bytes = out.tobytes("raw", "RGBA")
    qimg = QImage(raw_bytes, pw, ph, pw * 4, QImage.Format.Format_RGBA8888).copy()
    pm = QPixmap.fromImage(qimg)
    pm.setDevicePixelRatio(dpr)
    return pm


def _apply_windows_titlebar_color(hwnd: int, bg_hex: str):
    if os.name != "nt" or not hwnd:
        return
    try:
        dwmapi = ctypes.windll.dwmapi
        r, g, b = _hex_to_rgb(bg_hex)
        colorref = ctypes.c_uint32((b << 16) | (g << 8) | r)
        dark_mode = ctypes.c_int(1)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_mode), ctypes.sizeof(dark_mode))
        dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(colorref), ctypes.sizeof(colorref))
    except Exception:
        pass


# ---------------- URL & Time Utilities ----------------
def format_time(seconds: float | int) -> str:
    if seconds is None or seconds < 0:
        return "0:00"
    total = int(seconds)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def _subtitle_tracks_from_info(info: dict) -> list[dict[str, str]]:
    tracks = []
    seen_urls = set()
    for field, kind in (("subtitles", "uploaded"), ("automatic_captions", "automatic")):
        languages = info.get(field)
        if not isinstance(languages, dict):
            continue
        for language_code, formats in languages.items():
            if language_code == "live_chat" or not isinstance(formats, list):
                continue
            selected = next(
                (
                    item
                    for item in formats
                    if isinstance(item, dict)
                    and str(item.get("ext") or "").lower() == "vtt"
                    and item.get("url")
                ),
                None,
            )
            if not selected:
                continue
            url = str(selected["url"])
            if url in seen_urls:
                continue
            seen_urls.add(url)
            name = re.sub(r"\s+", " ", str(selected.get("name") or language_code)).strip()
            if kind == "uploaded":
                label = f"{name} (uploaded)"
            elif language_code.endswith("-orig"):
                label = f"{name} (original)"
            elif " from " in name.lower():
                label = f"{name} (translated)"
            else:
                label = f"{name} (automatic or translated)"
            tracks.append(
                {
                    "language_code": str(language_code),
                    "kind": kind,
                    "label": label,
                    "url": url,
                }
            )
    return tracks


def _parse_webvtt(text: str) -> list[tuple[float, float, str]]:
    def timestamp(value: str) -> float | None:
        parts = value.replace(",", ".").split(":")
        try:
            if len(parts) == 3:
                hours, minutes, seconds = parts
                return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
            if len(parts) == 2:
                minutes, seconds = parts
                return int(minutes) * 60 + float(seconds)
        except ValueError:
            return None
        return None

    cues = []
    for block in re.split(r"\r?\n\s*\r?\n", (text or "").lstrip("\ufeff").replace("\r", "")):
        lines = block.splitlines()
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            continue
        left, right = lines[timing_index].split("-->", 1)
        start = timestamp(left.strip().split()[0]) if left.strip() else None
        end = timestamp(right.strip().split()[0]) if right.strip() else None
        cue_text = " ".join(line.strip() for line in lines[timing_index + 1 :] if line.strip())
        cue_text = html.unescape(re.sub(r"<[^>]*>", "", cue_text)).strip()
        if start is None or end is None or end <= start or not cue_text:
            continue
        cues.append((start, end, cue_text))
    cues.sort(key=lambda cue: (cue[0], cue[1]))
    return cues


def is_direct_url(text: str) -> bool:
    t = text.strip().lower()
    return t.startswith(("http://", "https://", "www.youtube.com/", "youtu.be/", "music.youtube.com/"))


def extract_video_and_mix_id(url: str) -> tuple[str | None, str | None, bool, str | None, int | None]:
    raw = url.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    parsed = urllib.parse.urlparse(raw)
    qs = urllib.parse.parse_qs(parsed.query)

    vid = qs.get("v", [None])[0]
    if not vid and "youtu.be" in parsed.netloc.lower():
        vid = parsed.path.strip("/").split("/")[0] or None

    list_id = qs.get("list", [None])[0]
    start_radio = qs.get("start_radio", ["0"])[0] == "1"
    is_mix = bool(list_id and (list_id.startswith(("RD", "OLAK", "PL")) or start_radio))
    index_val = None
    if "index" in qs and qs["index"][0].isdigit():
        index_val = int(qs["index"][0])
    return vid, list_id, is_mix, parsed.path, index_val


def _seed_vid_from_rd_playlist(playlist_id: str | None) -> str | None:
    if not playlist_id:
        return None
    for prefix in ("RDAMVM", "RDCLAK5uy_", "RDMM", "RD"):
        if playlist_id.startswith(prefix) and len(playlist_id) > len(prefix) + 6:
            tail = playlist_id[len(prefix) :]
            if len(tail) == 11:
                return tail
    return None


_YTIMG_VIDEO_RE = re.compile(r"/vi(?:_webp)?/([A-Za-z0-9_-]{11})/")


def _iter_nested_urls(obj):
    if isinstance(obj, dict):
        url = obj.get("url")
        if isinstance(url, str) and url.startswith("http"):
            yield url
        for val in obj.values():
            yield from _iter_nested_urls(val)
    elif isinstance(obj, list):
        for val in obj:
            yield from _iter_nested_urls(val)


def _video_id_from_thumb_url(url: str | None) -> str | None:
    if not url:
        return None
    m = _YTIMG_VIDEO_RE.search(url)
    return m.group(1) if m else None


def _mix_cover_from_lockup(lockup: dict, playlist_id: str) -> tuple[str | None, str | None]:
    """Return (first_video_id, thumbnail_url) for a Mix/playlist card, YouTube-style."""
    ytimg_url = None
    other_url = None
    for url in _iter_nested_urls(lockup):
        if "i.ytimg.com/vi" in url:
            ytimg_url = url
            break
        if other_url is None and any(p in url for p in ("ytimg.com", "ggpht.com", "googleusercontent.com")):
            if "yt3.ggpht.com" in url:
                continue
            other_url = url
    thumb_url = ytimg_url or other_url
    seed = _video_id_from_thumb_url(thumb_url)
    if not seed:
        for ep in find_nested_key(lockup, "watchEndpoint"):
            if isinstance(ep, dict):
                vid = str(ep.get("videoId") or "").strip()
                if len(vid) == 11:
                    seed = vid
                    break
    if not seed:
        for raw in find_nested_key(lockup, "videoId"):
            if isinstance(raw, str) and len(raw) == 11:
                seed = raw
                break
    if not seed:
        seed = _seed_vid_from_rd_playlist(playlist_id)
    if seed and not thumb_url:
        thumb_url = f"https://i.ytimg.com/vi/{seed}/mqdefault.jpg"
    return seed, thumb_url


# ---------------- Authenticated YouTube InnerTube Session ----------------
_COOKIE_JAR: list[dict] = []
_YTCFG_CACHE: dict[str, str] = {}
_SESSION_AUTH_VALID: bool | None = None


def reload_persistent_session_cookies() -> list[dict]:
    global _COOKIE_JAR, _SESSION_AUTH_VALID
    with _SESSION_LOCK:
        records = []
        if os.path.exists(SESSION_COOKIES_FILE):
            try:
                with open(SESSION_COOKIES_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        records = data
            except Exception:
                records = []
        if not records and os.path.exists(COOKIES_FILE):
            try:
                with open(COOKIES_FILE, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        line = line.strip()
                        if not line or (line.startswith("#") and not line.startswith("#HttpOnly_")):
                            continue
                        http_only = line.startswith("#HttpOnly_")
                        if http_only:
                            line = line[len("#HttpOnly_") :]
                        parts = line.split("\t")
                        if len(parts) >= 7:
                            records.append(
                                {
                                    "domain": parts[0],
                                    "path": parts[2],
                                    "secure": parts[3].upper() == "TRUE",
                                    "expires": int(parts[4]) if parts[4].isdigit() else None,
                                    "name": parts[5],
                                    "value": parts[6],
                                    "http_only": http_only,
                                }
                            )
            except Exception:
                records = []
        _COOKIE_JAR = records
        _SESSION_AUTH_VALID = None
        _YTCFG_CACHE.clear()
        return list(_COOKIE_JAR)


def clear_persistent_session_cookies():
    global _COOKIE_JAR, _SESSION_AUTH_VALID
    with _SESSION_LOCK:
        _COOKIE_JAR = []
        _SESSION_AUTH_VALID = False
        _YTCFG_CACHE.clear()
    with _COOKIE_IO_LOCK:
        for path in (COOKIES_FILE, SESSION_COOKIES_FILE):
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass


def persist_session_cookies():
    with _SESSION_LOCK:
        snapshot = list(_COOKIE_JAR)
    if snapshot:
        try:
            write_cookies_to_disk(snapshot)
        except Exception:
            pass


def _cookie_is_expired(c: dict, now_ts: float | None = None) -> bool:
    exp = _parse_cookie_expiry(c.get("expires"))
    if exp is None:
        return False
    now = now_ts if now_ts is not None else time.time()
    return exp <= now


def _build_requests_cookie_jar() -> requests.cookies.RequestsCookieJar:
    if not _COOKIE_JAR:
        reload_persistent_session_cookies()
    jar = requests.cookies.RequestsCookieJar()
    now_ts = time.time()
    with _SESSION_LOCK:
        for c in _COOKIE_JAR:
            name = c.get("name")
            val = c.get("value")
            dom = str(c.get("domain") or "").strip()
            path = str(c.get("path") or "/")
            if not name or val is None or not dom:
                continue
            if _cookie_is_expired(c, now_ts):
                continue
            jar.set(
                name,
                str(val),
                domain=dom,
                path=path,
                secure=bool(c.get("secure", True)),
            )
    return jar


def _merge_response_cookies(resp_cookies, default_domain: str = ".youtube.com"):
    if not resp_cookies:
        return
    changed = False
    with _SESSION_LOCK:
        by_key = {(c["domain"], c["path"], c["name"]): c for c in _COOKIE_JAR}
        for c in resp_cookies:
            dom = str(getattr(c, "domain", None) or default_domain).strip()
            path = str(getattr(c, "path", None) or "/").strip() or "/"
            name = str(getattr(c, "name", "") or "").strip()
            val = str(getattr(c, "value", "") or "")
            if not name or not dom:
                continue
            if not dom.startswith(".") and "." in dom and not name.startswith("__Host-"):
                dom = "." + dom
            exp = _parse_cookie_expiry(getattr(c, "expires", None))
            if exp is not None and exp <= time.time():
                if (dom, path, name) in by_key:
                    del by_key[(dom, path, name)]
                    changed = True
                continue
            by_key[(dom, path, name)] = {
                "name": name,
                "value": val,
                "domain": dom,
                "path": path,
                "expires": exp,
                "secure": bool(getattr(c, "secure", True)),
                "http_only": False,
            }
            changed = True
        if changed:
            _COOKIE_JAR[:] = list(by_key.values())
    if changed:
        persist_session_cookies()


def get_session_cookies_dict(domain_suffix: str = "youtube.com") -> dict[str, str]:
    if not _COOKIE_JAR:
        reload_persistent_session_cookies()
    now_ts = time.time()
    with _SESSION_LOCK:
        out = {}
        # Load non-matching domains first, then let exact target domain override
        ordered = sorted(
            _COOKIE_JAR,
            key=lambda c: 1 if domain_suffix in str(c.get("domain", "")).lower() else 0,
        )
        for c in ordered:
            name = c.get("name")
            val = c.get("value")
            if not name or val is None:
                continue
            if _cookie_is_expired(c, now_ts):
                continue
            out[name] = val
        return out


def has_authenticated_cookies() -> bool:
    if not _COOKIE_JAR:
        reload_persistent_session_cookies()
    now_ts = time.time()
    with _SESSION_LOCK:
        yt_names = {
            str(c.get("name", "")).strip()
            for c in _COOKIE_JAR
            if "youtube.com" in str(c.get("domain", "")).lower()
            and not _cookie_is_expired(c, now_ts)
        }
    return bool(
        {"SAPISID", "__Secure-3PAPISID", "__Secure-1PAPISID"} & yt_names
        and {"SID", "__Secure-3PSID", "__Secure-1PSID", "SSID"} & yt_names
    )


def has_youtube_login_info() -> bool:
    return has_authenticated_cookies() and (_SESSION_AUTH_VALID is not False)


def is_session_expired() -> bool:
    return has_authenticated_cookies() and (_SESSION_AUTH_VALID is False)


def _build_full_sapisid_auth(origin: str = "https://www.youtube.com") -> str | None:
    ck = get_session_cookies_dict("youtube.com")
    now = str(int(time.time()))
    tokens = []
    for key_name, scheme in (
        ("SAPISID", "SAPISIDHASH"),
        ("__Secure-1PAPISID", "SAPISID1PHASH"),
        ("__Secure-3PAPISID", "SAPISID3PHASH"),
    ):
        val = ck.get(key_name)
        if val:
            digest = hashlib.sha1(f"{now} {val} {origin}".encode("utf-8")).hexdigest()
            tokens.append(f"{scheme} {now}_{digest}")
    return " ".join(tokens) if tokens else None


def _rotate_google_session_cookies():
    if not has_authenticated_cookies():
        return
    jar = _build_requests_cookie_jar()
    try:
        r_rot = requests.post(
            "https://accounts.google.com/RotateCookies",
            headers={
                "User-Agent": USER_AGENT,
                "Content-Type": "application/json",
                "Origin": "https://accounts.google.com",
                "Referer": "https://accounts.google.com/",
            },
            cookies=jar,
            data='["",658]',
            timeout=6,
        )
        _merge_response_cookies(r_rot.cookies, default_domain=".google.com")
    except Exception:
        pass
    try:
        jar = _build_requests_cookie_jar()
        resp = requests.get(
            "https://www.youtube.com/sw.js_data",
            headers={"User-Agent": USER_AGENT, "Referer": "https://www.youtube.com/"},
            cookies=jar,
            timeout=6,
        )
        _merge_response_cookies(resp.cookies, default_domain=".youtube.com")
    except Exception:
        pass


def _innertube_url(endpoint: str) -> str:
    key = _YTCFG_CACHE.get("INNERTUBE_API_KEY", "")
    base = f"https://www.youtube.com/youtubei/v1/{endpoint}"
    return f"{base}?key={key}&prettyPrint=false" if key else f"{base}?prettyPrint=false"


def _build_innertube_context() -> dict:
    ctx = {
        "client": {
            "clientName": _YTCFG_CACHE.get("INNERTUBE_CLIENT_NAME", "WEB"),
            "clientVersion": _YTCFG_CACHE.get("INNERTUBE_CLIENT_VERSION", "2.20261201.01.00"),
            "hl": _YTCFG_CACHE.get("HL") or "zh-HK",
            "gl": _YTCFG_CACHE.get("GL") or "HK",
        }
    }
    visitor = _YTCFG_CACHE.get("VISITOR_DATA")
    if visitor:
        ctx["client"]["visitorData"] = visitor
    return ctx


def _build_innertube_headers() -> dict:
    headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
        "Accept-Language": "zh-HK,zh-TW;q=0.9,en-US;q=0.8,en;q=0.7",
        "Origin": "https://www.youtube.com",
        "Referer": "https://www.youtube.com/",
        "X-YouTube-Client-Name": "1",
        "X-YouTube-Client-Version": _YTCFG_CACHE.get("INNERTUBE_CLIENT_VERSION", "2.20261201.01.00"),
    }
    visitor = _YTCFG_CACHE.get("VISITOR_DATA")
    if visitor:
        headers["X-Goog-Visitor-Id"] = visitor
    auth = _build_full_sapisid_auth("https://www.youtube.com")
    if auth:
        headers["Authorization"] = auth
        headers["X-Origin"] = "https://www.youtube.com"
    session_idx = _YTCFG_CACHE.get("SESSION_INDEX")
    if session_idx is not None:
        headers["X-Goog-AuthUser"] = str(session_idx)
    return headers


def _capture_ytcfg_from_html(html_text: str):
    global _SESSION_AUTH_VALID
    for key in ("INNERTUBE_API_KEY", "INNERTUBE_CLIENT_VERSION", "VISITOR_DATA", "SESSION_INDEX", "HL", "GL"):
        m = re.search(rf'"{key}"\s*:\s*"([^"]+)"', html_text)
        if m:
            _YTCFG_CACHE[key] = m.group(1)
    m_logged = re.search(r'"LOGGED_IN"\s*:\s*(true|false)', html_text)
    if m_logged:
        is_in = m_logged.group(1) == "true"
        _YTCFG_CACHE["LOGGED_IN"] = "true" if is_in else "false"
        if has_authenticated_cookies():
            _SESSION_AUTH_VALID = is_in


def _fetch_authenticated_yt_page(url: str, timeout: int = 10) -> str:
    jar = _build_requests_cookie_jar()
    resp = requests.get(
        url,
        headers={"User-Agent": USER_AGENT, "Accept-Language": "zh-HK,zh-TW;q=0.9,en-US;q=0.8,en;q=0.7"},
        cookies=jar,
        timeout=timeout,
    )
    resp.raise_for_status()
    _merge_response_cookies(resp.cookies, default_domain=".youtube.com")
    _capture_ytcfg_from_html(resp.text)
    return resp.text


def ensure_yt_session(force_refresh: bool = False):
    if force_refresh or not _YTCFG_CACHE.get("INNERTUBE_API_KEY"):
        try:
            _fetch_authenticated_yt_page("https://www.youtube.com/", timeout=8)
        except Exception:
            pass


def _post_innertube(endpoint: str, payload: dict, timeout: int = 10) -> dict:
    global _SESSION_AUTH_VALID
    ensure_yt_session(force_refresh=False)
    body = {"context": _build_innertube_context(), **payload}
    had_auth = has_authenticated_cookies()
    resp = requests.post(
        _innertube_url(endpoint),
        headers=_build_innertube_headers(),
        cookies=_build_requests_cookie_jar(),
        json=body,
        timeout=timeout,
    )
    _merge_response_cookies(resp.cookies, default_domain=".youtube.com")

    needs_retry = resp.status_code in (401, 403)
    data = None
    if not needs_retry and resp.ok:
        data = resp.json()
        logged_out = (data.get("responseContext") or {}).get("mainAppWebResponseContext", {}).get("loggedOut")
        if logged_out is False:
            _SESSION_AUTH_VALID = True
            return data
        if logged_out is True and had_auth:
            needs_retry = True

    if needs_retry and had_auth:
        _rotate_google_session_cookies()
        _YTCFG_CACHE.clear()
        ensure_yt_session(force_refresh=True)
        body = {"context": _build_innertube_context(), **payload}
        resp = requests.post(
            _innertube_url(endpoint),
            headers=_build_innertube_headers(),
            cookies=_build_requests_cookie_jar(),
            json=body,
            timeout=timeout,
        )
        _merge_response_cookies(resp.cookies, default_domain=".youtube.com")

    resp.raise_for_status()
    data = resp.json()
    logged_out = (data.get("responseContext") or {}).get("mainAppWebResponseContext", {}).get("loggedOut")
    if logged_out is False:
        _SESSION_AUTH_VALID = True
    elif logged_out is True and had_auth:
        _SESSION_AUTH_VALID = False
    return data


# ---------------- YouTube Feed, Search, Autoplay & Mix Parsers ----------------
def parse_duration_text(text: str) -> int:
    if not text:
        return 0
    parts = [p for p in text.strip().split(":") if p.isdigit()]
    if not parts:
        return 0
    vals = [int(p) for p in parts]
    if len(vals) == 3:
        return vals[0] * 3600 + vals[1] * 60 + vals[2]
    if len(vals) == 2:
        return vals[0] * 60 + vals[1]
    return vals[0]


def _extract_yt_text(node) -> str:
    if not node:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, dict):
        if "simpleText" in node:
            return str(node["simpleText"])
        if "runs" in node and isinstance(node["runs"], list):
            return "".join(str(r.get("text", "")) for r in node["runs"] if isinstance(r, dict))
    return ""


def find_nested_key(obj, target_key: str):
    if isinstance(obj, dict):
        if target_key in obj:
            yield obj[target_key]
        for v in obj.values():
            yield from find_nested_key(v, target_key)
    elif isinstance(obj, list):
        for item in obj:
            yield from find_nested_key(item, target_key)


def _is_mix_label(text: str) -> bool:
    t = text.strip().lower()
    return t.startswith("mix -") or t.startswith("mix –") or "my mix" in t


def _extract_json_after_marker(html_text: str, marker: str) -> dict | None:
    idx = html_text.find(marker)
    if idx < 0:
        return None
    start = html_text.find("{", idx)
    if start < 0:
        return None
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(html_text)):
        ch = html_text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(html_text[start : i + 1])
                    except Exception:
                        return None
    return None


def _find_next_continuation(obj) -> str | None:
    for cmd in find_nested_key(obj, "continuationCommand"):
        if isinstance(cmd, dict) and cmd.get("token"):
            return str(cmd["token"])
    return None


def _parse_feed_cards_from_json(data: dict, limit: int = 36) -> list[dict]:
    items = []
    seen = set()

    for vr in find_nested_key(data, "videoRenderer"):
        if not isinstance(vr, dict):
            continue
        vid = vr.get("videoId")
        if not vid or vid in seen:
            continue
        title = _extract_yt_text(vr.get("title")).strip()
        if not title:
            continue
        channel = (
            _extract_yt_text(vr.get("ownerText"))
            or _extract_yt_text(vr.get("longBylineText"))
            or _extract_yt_text(vr.get("shortBylineText"))
            or "YouTube"
        ).strip()
        dur_txt = _extract_yt_text(vr.get("lengthText")).strip()
        dur_sec = parse_duration_text(dur_txt)
        is_live_card = False
        if dur_sec == 0:
            for ov in find_nested_key(vr, "thumbnailOverlayTimeStatusRenderer"):
                t_txt = _extract_yt_text(ov.get("text")).strip()
                style = str(ov.get("style") or "").upper()
                if style == "LIVE" or t_txt.upper() == "LIVE":
                    is_live_card = True
                    break
                if ":" in t_txt:
                    dur_txt = t_txt
                    dur_sec = parse_duration_text(dur_txt)
                    break
            if not is_live_card:
                for badge in find_nested_key(vr, "metadataBadgeRenderer"):
                    b_style = str(badge.get("style") or "").upper()
                    b_label = str(badge.get("label") or "").upper()
                    if "LIVE" in b_style or b_label == "LIVE":
                        is_live_card = True
                        break
            if not is_live_card:
                view_txt = (
                    _extract_yt_text(vr.get("viewCountText"))
                    or _extract_yt_text(vr.get("shortViewCountText"))
                ).lower()
                if "watching" in view_txt:
                    is_live_card = True
        if is_live_card and dur_sec == 0:
            dur_txt = "Live"
        seen.add(vid)
        items.append(
            {
                "id": vid,
                "title": title,
                "channel": channel,
                "duration": dur_sec,
                "duration_str": dur_txt or ("Live" if is_live_card else ("Audio" if dur_sec == 0 else format_time(dur_sec))),
                "url": f"https://www.youtube.com/watch?v={vid}",
                "is_mix_card": False,
                "is_live": is_live_card,
            }
        )
        if len(items) >= limit:
            return items

    for lockup in find_nested_key(data, "lockupViewModel"):
        if not isinstance(lockup, dict):
            continue
        cid = str(lockup.get("contentId") or "").strip()
        ctype = str(lockup.get("contentType") or "").upper()
        meta = lockup.get("metadata", {}).get("lockupMetadataViewModel", {})
        title = ""
        if isinstance(meta.get("title"), dict):
            title = str(meta["title"].get("content") or "").strip()
        if not cid or not title or cid in seen:
            continue

        subtitle_parts = []
        for row in meta.get("metadata", {}).get("contentMetadataViewModel", {}).get("metadataRows", []):
            for part in row.get("metadataParts", []):
                txt = (part.get("text") or {}).get("content")
                if txt:
                    subtitle_parts.append(str(txt).strip())
        channel = subtitle_parts[0] if subtitle_parts else "YouTube"

        is_mix_card = "PLAYLIST" in ctype or cid.startswith(("RD", "OLAK", "PL")) or _is_mix_label(title)
        is_live_card = False
        dur_txt = ""
        dur_sec = 0
        for badge in find_nested_key(lockup, "thumbnailBadgeViewModel"):
            btxt = str(badge.get("text") or "").strip()
            bstyle = str(badge.get("badgeStyle") or "").upper()
            if not is_mix_card and (btxt.upper() == "LIVE" or "LIVE" in bstyle):
                is_live_card = True
                break
            if ":" in btxt:
                dur_txt = btxt
                dur_sec = parse_duration_text(btxt)
                break
        if not is_mix_card and not is_live_card and dur_sec == 0:
            if any("watching" in s.lower() for s in subtitle_parts):
                is_live_card = True
        if is_live_card and dur_sec == 0:
            dur_txt = "Live"

        seen.add(cid)
        seed_vid, thumb_url = (None, None)
        if is_mix_card:
            seed_vid, thumb_url = _mix_cover_from_lockup(lockup, cid)
        elif len(cid) == 11:
            seed_vid = cid
        seed_for_url = seed_vid or _seed_vid_from_rd_playlist(cid)
        target_url = (
            f"https://www.youtube.com/watch?v={seed_for_url}&list={cid}"
            if (is_mix_card and seed_for_url)
            else (f"https://www.youtube.com/playlist?list={cid}" if is_mix_card else f"https://www.youtube.com/watch?v={cid}")
        )
        items.append(
            {
                "id": cid,
                "title": title,
                "channel": channel,
                "duration": dur_sec,
                "duration_str": "YouTube Mix" if is_mix_card else (dur_txt or ("Live" if is_live_card else "Audio")),
                "url": target_url,
                "is_mix_card": is_mix_card,
                "is_live": is_live_card,
                "mix_playlist_id": cid if is_mix_card else None,
                "thumb_video_id": seed_vid,
                "thumb_url": thumb_url,
            }
        )
        if len(items) >= limit:
            break

    return items


def fetch_youtube_home_feed_with_status(limit: int = 36) -> tuple[list[dict], str]:
    global _SESSION_AUTH_VALID
    had_cookies = has_authenticated_cookies()

    if had_cookies:
        try:
            data = _post_innertube("browse", {"browseId": "FEwhat_to_watch"}, timeout=10)
            logged_out = (data.get("responseContext") or {}).get("mainAppWebResponseContext", {}).get("loggedOut")
            items = _parse_feed_cards_from_json(data, limit=limit)
            if items and logged_out is not True:
                _SESSION_AUTH_VALID = True
                return items, "ok"
            if logged_out is True:
                _SESSION_AUTH_VALID = False
        except requests.HTTPError as exc:
            code = getattr(getattr(exc, "response", None), "status_code", None)
            if code in (401, 403):
                _SESSION_AUTH_VALID = False
        except Exception:
            pass

        try:
            html_text = _fetch_authenticated_yt_page("https://www.youtube.com/", timeout=10)
            is_logged_in = _YTCFG_CACHE.get("LOGGED_IN") == "true"
            init_data = _extract_json_after_marker(html_text, "var ytInitialData =")
            if init_data and is_logged_in:
                items = _parse_feed_cards_from_json(init_data, limit=limit)
                if items:
                    _SESSION_AUTH_VALID = True
                    return items, "ok"
            if _YTCFG_CACHE.get("LOGGED_IN") == "false":
                _SESSION_AUTH_VALID = False
                return [], "expired"
        except Exception:
            pass

        if _SESSION_AUTH_VALID is False:
            return [], "expired"
        return [], "error"

    try:
        data = _post_innertube("browse", {"browseId": "UC-9-kyTW8ZkZNDHQJ6FgpwQ"}, timeout=10)
        items = _parse_feed_cards_from_json(data, limit=limit)
        if items:
            return items, "signed_out"
    except Exception:
        pass

    return [], "error"


def fetch_youtube_home_feed(limit: int = 36) -> list[dict]:
    items, _status = fetch_youtube_home_feed_with_status(limit=limit)
    return items


def search_youtube(query: str, limit: int = SEARCH_LIMIT) -> list[dict]:
    try:
        data = _post_innertube("search", {"query": query}, timeout=10)
        items = [x for x in _parse_feed_cards_from_json(data, limit=limit) if not x.get("is_mix_card")]
        if items:
            return items[:limit]
    except Exception:
        pass

    opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "skip_download": True,
                "ignore_no_formats_error": True,
    }
    ck_snap = _create_cookie_snapshot()
    if ck_snap:
        opts["cookiefile"] = ck_snap
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(f"ytsearch{limit}:{query}", download=False)
            results = []
            for entry in (info.get("entries") or []):
                if not entry or not entry.get("id"):
                    continue
                vid = entry["id"]
                dur = int(entry.get("duration") or 0)
                results.append(
                    {
                        "id": vid,
                        "title": entry.get("title") or "Unknown Title",
                        "channel": entry.get("channel") or entry.get("uploader") or "YouTube",
                        "duration": dur,
                        "duration_str": format_time(dur) if dur else "Audio",
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "is_mix_card": False,
                    }
                )
            return results[:limit]
    finally:
        _remove_temp_file(ck_snap)


def _iter_panel_video_renderers(data: dict):
    for panel in find_nested_key(data, "playlistPanelRenderer"):
        if not isinstance(panel, dict):
            continue
        for item in panel.get("contents") or []:
            if isinstance(item, dict) and "playlistPanelVideoRenderer" in item:
                yield panel, item["playlistPanelVideoRenderer"]


def _extract_panel_meta(panel: dict) -> dict:
    title = _extract_yt_text(panel.get("titleText")) or _extract_yt_text(panel.get("title")) or "YouTube Mix"
    plist_id = panel.get("playlistId")
    return {"mix_title": title.strip(), "playlist_id": plist_id}


def _extract_yt_recommendations(data: dict, limit: int = 25) -> list[dict]:
    items = []
    seen = set()

    for lvm in find_nested_key(data, "lockupViewModel"):
        if not isinstance(lvm, dict):
            continue
        if lvm.get("contentType") not in (None, "LOCKUP_CONTENT_TYPE_VIDEO"):
            continue
        vid = lvm.get("contentId")
        if not vid or len(str(vid)) != 11 or vid in seen:
            continue
        meta = lvm.get("metadata", {}).get("lockupMetadataViewModel", {})
        title = _extract_yt_text(meta.get("title")).strip()
        if not title or "youtube premium" in title.lower():
            continue
        channel = "YouTube"
        rows = (
            meta.get("metadata", {})
            .get("contentMetadataViewModel", {})
            .get("metadataRows", [])
        )
        if rows and isinstance(rows[0], dict):
            parts = rows[0].get("metadataParts") or []
            if parts and isinstance(parts[0], dict):
                ch_txt = _extract_yt_text(parts[0].get("text")).strip()
                if ch_txt:
                    channel = ch_txt
        dur_txt = ""
        is_live_card = False
        for ov in find_nested_key(lvm, "thumbnailBadgeViewModel"):
            if isinstance(ov, dict):
                t_badge = _extract_yt_text(ov.get("text")).strip()
                bstyle = str(ov.get("badgeStyle") or "").upper()
                if t_badge.upper() == "LIVE" or "LIVE" in bstyle:
                    is_live_card = True
                    break
                if ":" in t_badge and len(t_badge) <= 10:
                    dur_txt = t_badge
                    break
        dur_sec = parse_duration_text(dur_txt)
        if not is_live_card and dur_sec == 0:
            for r in rows:
                for p in (r.get("metadataParts") or []) if isinstance(r, dict) else []:
                    ptxt = _extract_yt_text((p or {}).get("text")).lower()
                    if "watching" in ptxt:
                        is_live_card = True
                        break
        seen.add(vid)
        items.append(
            {
                "id": vid,
                "title": title,
                "channel": channel,
                "duration": dur_sec,
                "duration_str": dur_txt or ("Live" if is_live_card else "Audio"),
                "url": f"https://www.youtube.com/watch?v={vid}",
                "is_live": is_live_card,
            }
        )
        if len(items) >= limit:
            return items

    for cvr in find_nested_key(data, "compactVideoRenderer"):
        if not isinstance(cvr, dict):
            continue
        vid = cvr.get("videoId")
        if not vid or vid in seen:
            continue
        title = _extract_yt_text(cvr.get("title")).strip()
        if not title or "youtube premium" in title.lower():
            continue
        channel = (
            _extract_yt_text(cvr.get("longBylineText"))
            or _extract_yt_text(cvr.get("shortBylineText"))
            or "YouTube"
        ).strip()
        dur_txt = _extract_yt_text(cvr.get("lengthText")).strip()
        dur_sec = parse_duration_text(dur_txt)
        is_live_card = False
        if dur_sec == 0:
            for ov in find_nested_key(cvr, "thumbnailOverlayTimeStatusRenderer"):
                t_txt = _extract_yt_text(ov.get("text")).strip()
                if str(ov.get("style") or "").upper() == "LIVE" or t_txt.upper() == "LIVE":
                    is_live_card = True
                    break
            if not is_live_card:
                for badge in find_nested_key(cvr, "metadataBadgeRenderer"):
                    if "LIVE" in str(badge.get("style") or "").upper() or str(badge.get("label") or "").upper() == "LIVE":
                        is_live_card = True
                        break
            if not is_live_card:
                vtxt = (_extract_yt_text(cvr.get("viewCountText")) or _extract_yt_text(cvr.get("shortViewCountText"))).lower()
                if "watching" in vtxt:
                    is_live_card = True
        seen.add(vid)
        items.append(
            {
                "id": vid,
                "title": title,
                "channel": channel,
                "duration": dur_sec,
                "duration_str": dur_txt or ("Live" if is_live_card else "Audio"),
                "url": f"https://www.youtube.com/watch?v={vid}",
                "is_live": is_live_card,
            }
        )
        if len(items) >= limit:
            return items

    for extra in _parse_feed_cards_from_json(data, limit=limit):
        if extra.get("id") and extra["id"] not in seen and not extra.get("is_mix_card"):
            seen.add(extra["id"])
            items.append(extra)
            if len(items) >= limit:
                break
    return items


def fetch_youtube_autoplay(video_id: str) -> dict:
    try:
        data = _post_innertube("next", {"videoId": video_id}, timeout=10)
        recs = _extract_yt_recommendations(data, limit=25)
        automix = None
        for am in find_nested_key(data, "automixPreviewVideoRenderer"):
            ep = am.get("content", {}).get("automixPlaylistVideoRenderer", {}).get("navigationEndpoint", {}).get("watchEndpoint", {})
            if ep.get("playlistId"):
                automix = {"playlist_id": ep["playlistId"], "params": ep.get("params", "wAEB")}
                break
        return {"rec_items": recs, "automix": automix}
    except Exception:
        return {"rec_items": [], "automix": None}



def _fetch_live_stream_details(video_id: str) -> tuple[bool, float | None]:
    try:
        from datetime import datetime

        data = _post_innertube("player", {"videoId": video_id}, timeout=8)
        vd = data.get("videoDetails") or {}
        mf = (data.get("microformat") or {}).get("playerMicroformatRenderer") or {}
        lbd = mf.get("liveBroadcastDetails") or {}
        is_live = bool(vd.get("isLive") or lbd.get("isLiveNow"))
        start_iso = lbd.get("startTimestamp")
        start_ts: float | None = None
        if isinstance(start_iso, str) and start_iso.strip():
            start_ts = datetime.fromisoformat(start_iso.strip().replace("Z", "+00:00")).timestamp()
        return is_live, start_ts
    except Exception:
        return False, None
def _fetch_authenticated_web_mix(
    current_video_id: str | None,
    mix_playlist_id: str | None = None,
    mix_index: int | None = None,
    mix_params: str | None = None,
    continuation: str | None = None,
) -> dict | None:
    import hashlib as _hashlib
    import time as _time
    import urllib.request as _urllib_req

    ensure_yt_session(force_refresh=False)
    cookies = dict(get_session_cookies_dict())
    if not cookies:
        ck_candidates = [
            os.path.join(DATA_DIR, "cookies.txt"),
            os.path.join(APP_DIR, "cookies.txt"),
        ]
        ck_file = next((c for c in ck_candidates if c and os.path.exists(c)), None)
        if ck_file:
            try:
                with open(ck_file, "r", encoding="utf-8", errors="ignore") as f:
                    for raw in f:
                        raw = raw.strip()
                        if not raw or raw.startswith("#"):
                            continue
                        parts = raw.split("\t")
                        if len(parts) >= 7 and "youtube.com" in parts[0]:
                            cookies[parts[5]] = parts[6]
            except Exception:
                pass

    origin = "https://www.youtube.com"
    cookie_header = "; ".join(f"{k}={v}" for k, v in cookies.items())
    sapisid = cookies.get("__Secure-3PAPISID") or cookies.get("SAPISID") or ""
    ref_url = origin + "/"
    if current_video_id and mix_playlist_id:
        ref_url = f"{origin}/watch?v={current_video_id}&list={mix_playlist_id}"
    elif current_video_id:
        ref_url = f"{origin}/watch?v={current_video_id}"

    hl = _YTCFG_CACHE.get("HL") or "zh-HK"
    gl = _YTCFG_CACHE.get("GL") or "HK"
    client_ver = _YTCFG_CACHE.get("INNERTUBE_CLIENT_VERSION", "2.20261201.01.00")

    headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
        "Accept-Language": "zh-HK,zh-TW;q=0.9,en-US;q=0.8,en;q=0.7",
        "Origin": origin,
        "X-Origin": origin,
        "Referer": ref_url,
        "X-YouTube-Client-Name": "1",
        "X-YouTube-Client-Version": client_ver,
        "X-Youtube-Bootstrap-Logged-In": "true" if sapisid else "false",
        "X-Goog-AuthUser": str(_YTCFG_CACHE.get("SESSION_INDEX") or "0"),
    }
    if cookie_header:
        headers["Cookie"] = cookie_header
    visitor = _YTCFG_CACHE.get("VISITOR_DATA")
    if visitor:
        headers["X-Goog-Visitor-Id"] = visitor
    if sapisid:
        ts = str(int(_time.time()))
        digest = _hashlib.sha1(f"{ts} {sapisid} {origin}".encode("utf-8")).hexdigest()
        headers["Authorization"] = f"SAPISIDHASH {ts}_{digest}"

    client_ctx = {
        "clientName": "WEB",
        "clientVersion": client_ver,
        "hl": hl,
        "gl": gl,
        "platform": "DESKTOP",
    }
    if visitor:
        client_ctx["visitorData"] = visitor

    body: dict = {
        "context": {"client": client_ctx},
        "enablePersistentPlaylistPanel": True,
    }
    if continuation:
        body["continuation"] = continuation
        if mix_playlist_id:
            body["playlistId"] = mix_playlist_id
    else:
        if current_video_id:
            body["videoId"] = current_video_id
        if mix_playlist_id:
            body["playlistId"] = mix_playlist_id
        if mix_index is not None and int(mix_index) > 0:
            body["playlistIndex"] = int(mix_index) - 1
        body["params"] = mix_params or "wAEB"

    try:
        req = _urllib_req.Request(
            "https://www.youtube.com/youtubei/v1/next?prettyPrint=false",
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
        )
        with _urllib_req.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8", errors="ignore"))
    except Exception:
        return None


def fetch_youtube_mix(
    current_video_id: str | None,
    mix_playlist_id: str | None = None,
    mix_index: int | None = None,
    start_radio: bool = False,
    mix_params: str | None = None,
    continuation: str | None = None,
) -> dict:
    target_pid = mix_playlist_id or (f"RD{current_video_id}" if current_video_id else None)
    data = _fetch_authenticated_web_mix(
        current_video_id=current_video_id,
        mix_playlist_id=target_pid,
        mix_index=mix_index,
        mix_params=mix_params,
        continuation=continuation,
    )

    if not isinstance(data, dict):
        payload: dict = {"enablePersistentPlaylistPanel": True}
        if continuation:
            payload["continuation"] = continuation
        else:
            if current_video_id:
                payload["videoId"] = current_video_id
            if target_pid:
                payload["playlistId"] = target_pid
            if mix_index is not None:
                payload["index"] = int(mix_index)
            if mix_params:
                payload["params"] = mix_params
            elif start_radio:
                payload["params"] = "wAEB"
        try:
            data = _post_innertube("next", payload, timeout=10)
        except Exception:
            return {"mix_items": [], "rec_items": [], "continuation": None, "is_authentic_mix": False}

    mix_items = []
    seen = set()
    meta_out = {}

    def _append_pvr(pvr: dict):
        if not isinstance(pvr, dict):
            return
        vid = pvr.get("videoId")
        if not vid or vid in seen:
            return
        title = _extract_yt_text(pvr.get("title")).strip()
        if not title or "youtube premium" in title.lower():
            return
        channel = (
            _extract_yt_text(pvr.get("longBylineText"))
            or _extract_yt_text(pvr.get("shortBylineText"))
            or "YouTube"
        ).strip()
        dur_txt = _extract_yt_text(pvr.get("lengthText")).strip()
        dur_sec = parse_duration_text(dur_txt)
        nav_ep = pvr.get("navigationEndpoint", {}).get("watchEndpoint", {})
        seen.add(vid)
        mix_items.append(
            {
                "id": vid,
                "title": title,
                "channel": channel,
                "duration": dur_sec,
                "duration_str": dur_txt or "Audio",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "mix_index": nav_ep.get("index"),
                "mix_params": nav_ep.get("params"),
            }
        )

    # Primary extraction from twoColumnWatchNextResults playlist panel
    pl_obj = (
        data.get("contents", {})
        .get("twoColumnWatchNextResults", {})
        .get("playlist", {})
        .get("playlist", {})
    )
    if isinstance(pl_obj, dict):
        pl_title = _extract_yt_text(pl_obj.get("title")).strip()
        if pl_title:
            meta_out["mix_title"] = pl_title
        if pl_obj.get("playlistId"):
            meta_out["playlist_id"] = pl_obj["playlistId"]
        for entry in pl_obj.get("contents") or []:
            if isinstance(entry, dict) and entry.get("playlistPanelVideoRenderer"):
                _append_pvr(entry["playlistPanelVideoRenderer"])

    # Secondary panel walker for continuation or alternative panel layouts
    for panel, pvr in _iter_panel_video_renderers(data):
        if not meta_out:
            meta_out = _extract_panel_meta(panel)
        _append_pvr(pvr)

    cont_token = _find_next_continuation(data)
    recs = [
        r for r in _extract_yt_recommendations(data, limit=20)
        if "youtube premium" not in (r.get("title") or "").lower()
    ]
    is_authentic_mix = bool(mix_items)
    if not mix_items and recs:
        mix_items = list(recs)

    return {
        "mix_items": mix_items,
        "rec_items": recs,
        "continuation": cont_token,
        "playlist_id": meta_out.get("playlist_id") or target_pid,
        "mix_title": meta_out.get("mix_title"),
        "is_authentic_mix": is_authentic_mix,
    }


# ---------------- Windows Job Object (Auto-Kills mpv on Crash) ----------------
_MPV_KILL_JOB = None


def _init_mpv_kill_job():
    global _MPV_KILL_JOB
    if os.name != "nt" or _MPV_KILL_JOB is not None:
        return
    try:
        k32 = ctypes.windll.kernel32
        job = k32.CreateJobObjectW(None, None)
        if not job:
            return

        class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD),
            ]

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint64) for n in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount", "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

        class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
                ("IoInfo", IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
        _MPV_KILL_JOB = job
    except Exception:
        pass


def _assign_proc_to_kill_job(proc: subprocess.Popen):
    if os.name != "nt" or not _MPV_KILL_JOB or not proc or not getattr(proc, "_handle", None):
        return
    try:
        k32 = ctypes.windll.kernel32
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        k32.AssignProcessToJobObject.restype = wintypes.BOOL
        k32.AssignProcessToJobObject(_MPV_KILL_JOB, wintypes.HANDLE(int(proc._handle)))
    except Exception:
        pass



# ---------------- Persistent Non-Blocking mpv Named-Pipe Client ----------------
def _yt_audio_write_shortcut(lnk_path: str, target_exe: str, arguments: str, work_dir: str, icon_path: str = "") -> None:
    import os as _os, subprocess as _subprocess
    if _os.name != "nt":
        return
    _os.makedirs(_os.path.dirname(_os.path.abspath(lnk_path)), exist_ok=True)
    env = _os.environ.copy()
    env["_YTA_LNK"] = lnk_path
    env["_YTA_EXE"] = target_exe
    env["_YTA_ARG"] = arguments
    env["_YTA_DIR"] = work_dir
    env["_YTA_ICO"] = f"{icon_path},0" if (icon_path and _os.path.exists(icon_path)) else ""
    ps_cmd = (
        "$w = New-Object -ComObject WScript.Shell; "
        "$s = $w.CreateShortcut($env:_YTA_LNK); "
        "$s.TargetPath = $env:_YTA_EXE; "
        "$s.Arguments = $env:_YTA_ARG; "
        "$s.WorkingDirectory = $env:_YTA_DIR; "
        "$s.WindowStyle = 7; "
        "$s.Description = 'YouTube Audio v.3.6.3'; "
        "if ($env:_YTA_ICO) { $s.IconLocation = $env:_YTA_ICO }; "
        "$s.Save()"
    )
    _subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps_cmd],
        env=env,
        stdout=_subprocess.DEVNULL,
        stderr=_subprocess.DEVNULL,
        creationflags=_subprocess.CREATE_NO_WINDOW,
        timeout=10,
        check=False,
    )


def _yt_audio_ensure_shortcuts() -> None:
    import os as _os, sys as _sys
    if _os.name != "nt":
        return
    try:
        script_path = _os.path.abspath(__file__)
        app_dir = _os.path.dirname(script_path)
        icon_path = _os.path.join(app_dir, "youtube_audio_v3.ico")

        py_dir = _os.path.dirname(_sys.executable)
        py_cand = _os.path.join(py_dir, "python.exe")
        target_exe = py_cand if _os.path.exists(py_cand) else _sys.executable
        arguments = f'"{script_path}"'

        desktop_dir = _os.path.join(_os.path.expanduser("~"), "Desktop")
        programs_dir = _os.path.join(
            _os.environ.get("APPDATA", ""),
            "Microsoft", "Windows", "Start Menu", "Programs"
        )
        destinations = [_os.path.join(app_dir, "YouTube Audio.lnk")]
        if _os.path.isdir(desktop_dir):
            destinations.append(_os.path.join(desktop_dir, "YouTube Audio.lnk"))
        if _os.path.isdir(programs_dir):
            destinations.append(_os.path.join(programs_dir, "YouTube Audio.lnk"))

        for dst_lnk in destinations:
            _yt_audio_write_shortcut(dst_lnk, target_exe, arguments, app_dir, icon_path)
    except Exception as e:
        print(f"[Shortcut setup warning]: {e}")

class MpvIpcClient:
    """Single persistent duplex connection to mpv's IPC pipe using PeekNamedPipe."""

    def __init__(self, pipe_path: str, on_event):
        self.pipe_path = pipe_path
        self.on_event = on_event
        self._handle = None
        self._write_lock = threading.Lock()
        self._closed = threading.Event()
        self._req_counter = 10
        self._thread = threading.Thread(target=self._run, daemon=True)

        if os.name == "nt":
            k32 = ctypes.windll.kernel32
            k32.CreateFileW.argtypes = [
                wintypes.LPCWSTR,
                wintypes.DWORD,
                wintypes.DWORD,
                wintypes.LPVOID,
                wintypes.DWORD,
                wintypes.DWORD,
                wintypes.HANDLE,
            ]
            k32.CreateFileW.restype = wintypes.HANDLE
            k32.PeekNamedPipe.argtypes = [
                wintypes.HANDLE,
                wintypes.LPVOID,
                wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD),
                ctypes.POINTER(wintypes.DWORD),
                ctypes.POINTER(wintypes.DWORD),
            ]
            k32.PeekNamedPipe.restype = wintypes.BOOL
            k32.ReadFile.argtypes = [
                wintypes.HANDLE,
                wintypes.LPVOID,
                wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD),
                wintypes.LPVOID,
            ]
            k32.ReadFile.restype = wintypes.BOOL
            k32.WriteFile.argtypes = [
                wintypes.HANDLE,
                wintypes.LPCVOID,
                wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD),
                wintypes.LPVOID,
            ]
            k32.WriteFile.restype = wintypes.BOOL
            k32.CloseHandle.argtypes = [wintypes.HANDLE]
            k32.CloseHandle.restype = wintypes.BOOL

    def start(self):
        self._thread.start()

    def close(self):
        self._closed.set()
        with self._write_lock:
            h = self._handle
            self._handle = None
        if h and os.name == "nt":
            try:
                ctypes.windll.kernel32.CloseHandle(h)
            except Exception:
                pass

    def send_command(self, cmd_list: list, request_id: int | None = None) -> int | None:
        if self._closed.is_set() or os.name != "nt":
            return None
        with self._write_lock:
            h = self._handle
            if not h:
                return None
            if request_id is None:
                self._req_counter += 1
                request_id = self._req_counter
            payload = (json.dumps({"command": cmd_list, "request_id": request_id}) + "\n").encode("utf-8")
            written = wintypes.DWORD(0)
            ok = ctypes.windll.kernel32.WriteFile(h, payload, len(payload), ctypes.byref(written), None)
            return request_id if ok else None

    def _run(self):
        if os.name != "nt":
            return
        k32 = ctypes.windll.kernel32
        invalid_handle = ctypes.c_void_p(-1).value
        handle = None

        while not self._closed.is_set():
            h = k32.CreateFileW(
                self.pipe_path,
                0x80000000 | 0x40000000,
                0,
                None,
                3,
                0,
                None,
            )
            if h and h != invalid_handle:
                handle = h
                break
            time.sleep(0.05)

        if not handle or self._closed.is_set():
            if handle:
                k32.CloseHandle(handle)
            return

        with self._write_lock:
            if self._closed.is_set():
                k32.CloseHandle(handle)
                return
            self._handle = handle

        self.send_command(["observe_property", 1, "time-pos"], request_id=1)
        self.send_command(["observe_property", 2, "duration"], request_id=2)
        self.send_command(["observe_property", 3, "pause"], request_id=3)
        self.send_command(["observe_property", 4, "core-idle"], request_id=4)
        self.send_command(["observe_property", 5, "seekable-ranges"], request_id=5)
        self.send_command(["observe_property", 6, "demuxer-cache-state"], request_id=6)
        self.on_event({"event": "_ipc_connected"})

        buf = b""
        read_buf = ctypes.create_string_buffer(4096)
        avail = wintypes.DWORD(0)
        bytes_read = wintypes.DWORD(0)

        while not self._closed.is_set():
            if not k32.PeekNamedPipe(handle, None, 0, None, ctypes.byref(avail), None):
                break
            if avail.value == 0:
                time.sleep(0.02)
                continue

            to_read = min(avail.value, 4096)
            if not k32.ReadFile(handle, read_buf, to_read, ctypes.byref(bytes_read), None) or bytes_read.value == 0:
                break

            buf += read_buf.raw[: bytes_read.value]
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if not line:
                    continue
                try:
                    self.on_event(json.loads(line.decode("utf-8", errors="ignore")))
                except Exception:
                    pass

        self.close()


# ---------------- Custom GPU-Accelerated Vector Widgets (DESIGN.md) ----------------
class _UiInvoker(QObject):
    invoke_signal = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.invoke_signal.connect(self._execute, Qt.ConnectionType.QueuedConnection)

    def _execute(self, fn):
        try:
            fn()
        except Exception:
            pass


from PySide6.QtCore import QTimer, QRectF, QSize, Qt, QEvent, QObject
from PySide6.QtGui import QPainter, QFontMetrics, QFont
from PySide6.QtWidgets import QLabel

_ACTIVE_MARQUEES = set()


def _is_widget_window_shown(widget) -> bool:
    try:
        if widget is None or not widget.isVisible():
            return False
        win = widget.window()
        if win is None or not win.isVisible() or win.isMinimized():
            return False
        wh = win.windowHandle()
        if wh is not None and not wh.isExposed():
            return False
        return True
    except RuntimeError:
        return False


def _suspend_all_marquees():
    for m in list(_ACTIVE_MARQUEES):
        try:
            m._pause_for_hidden_window()
        except Exception:
            _ACTIVE_MARQUEES.discard(m)


def _resume_all_marquees(delay_ticks: int = 27):
    for m in list(_ACTIVE_MARQUEES):
        try:
            m._resume_for_shown_window(
                delay_ticks=getattr(m, "_show_delay_ticks", delay_ticks)
            )
        except Exception:
            _ACTIVE_MARQUEES.discard(m)


class _WindowMarqueeVisibilityFilter(QObject):
    def eventFilter(self, obj, event):
        et = event.type()
        if et == QEvent.Type.Hide:
            _suspend_all_marquees()
        elif et == QEvent.Type.Show:
            QTimer.singleShot(80, lambda: _resume_all_marquees(delay_ticks=27))
        elif et == QEvent.Type.WindowStateChange:
            try:
                if obj.isMinimized() or not obj.isVisible():
                    _suspend_all_marquees()
                else:
                    QTimer.singleShot(80, lambda: _resume_all_marquees(delay_ticks=27))
            except Exception:
                pass
        return False


class MarqueeLabel(QLabel):
    def __init__(
        self,
        text="",
        parent=None,
        *,
        scroll_step: float = 1.15,
        scroll_gap: int = 48,
        scroll_interval_ms: int = 30,
        scroll_delay_ticks: int = 47,
    ):
        super().__init__(text, parent)
        self._offset = 0.0
        self._scroll_delay_ticks = max(0, int(scroll_delay_ticks))
        self._show_delay_ticks = min(27, self._scroll_delay_ticks)
        self._pause_ticks = self._scroll_delay_ticks
        self._gap = max(0, int(scroll_gap))
        self._step = max(0.1, float(scroll_step))
        self._entry_offset = 0.0
        self._scroll_enabled = True
        self._hovered = False
        self._timer = QTimer(self)
        self._timer.setInterval(max(10, int(scroll_interval_ms)))
        self._timer.timeout.connect(self._on_tick)
        _ACTIVE_MARQUEES.add(self)
        self.destroyed.connect(lambda *_: _ACTIVE_MARQUEES.discard(self))
        self._update_scroll_state(reset=True, delay_ticks=self._scroll_delay_ticks)

    def minimumSizeHint(self):
        sz = super().minimumSizeHint()
        return QSize(min(sz.width(), 40), sz.height())

    def setText(self, text):
        new_txt = "" if text is None else str(text)
        if new_txt == self.text():
            return
        super().setText(new_txt)
        self._update_scroll_state(reset=True, delay_ticks=self._scroll_delay_ticks)
        self.update()

    def set_entry_offset(self, offset: float):
        self._entry_offset = float(offset)
        self.update()

    def entry_offset(self) -> float:
        return self._entry_offset

    def set_scrolling_enabled(self, enabled: bool):
        enabled = bool(enabled)
        if self._scroll_enabled == enabled:
            return
        self._scroll_enabled = enabled
        self._update_scroll_state(reset=True, delay_ticks=self._scroll_delay_ticks)
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        super().leaveEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_scroll_state(reset=False)

    def showEvent(self, event):
        super().showEvent(event)
        self._update_scroll_state(reset=True, delay_ticks=self._show_delay_ticks)

    def hideEvent(self, event):
        self._pause_for_hidden_window()
        super().hideEvent(event)

    def _pause_for_hidden_window(self):
        self._timer.stop()
        self._offset = 0.0
        self._pause_ticks = self._show_delay_ticks

    def _resume_for_shown_window(self, delay_ticks: int | None = None):
        delay = self._show_delay_ticks if delay_ticks is None else delay_ticks
        self._update_scroll_state(reset=True, delay_ticks=delay)
        self.update()

    def _needs_scroll(self) -> bool:
        txt = self.text()
        if not txt or not self._scroll_enabled or self.wordWrap():
            return False
        avail_w = self.contentsRect().width()
        if avail_w <= 10:
            return False
        return self.fontMetrics().horizontalAdvance(txt) > avail_w

    def _update_scroll_state(self, reset: bool = False, delay_ticks: int | None = None):
        if reset:
            self._offset = 0.0
            self._pause_ticks = (
                self._scroll_delay_ticks if delay_ticks is None else max(0, delay_ticks)
            )
        if _is_widget_window_shown(self) and self._needs_scroll():
            if not self._timer.isActive():
                self._timer.start()
        else:
            self._timer.stop()
            self._offset = 0.0

    def _on_tick(self):
        if not _is_widget_window_shown(self) or not self._needs_scroll():
            self._timer.stop()
            self._offset = 0.0
            self.update()
            return
        if self._hovered:
            return
        if self._pause_ticks > 0:
            self._pause_ticks -= 1
            return
        txt = self.text()
        span = self.fontMetrics().horizontalAdvance(txt) + self._gap
        self._offset += self._step
        if self._offset >= span:
            self._offset = 0.0
            self._pause_ticks = self._scroll_delay_ticks
        self.update()

    def paintEvent(self, event):
        txt = self.text()
        cr = self.contentsRect()
        text_w = self.fontMetrics().horizontalAdvance(txt) if txt else 0
        if not txt or cr.width() <= 10 or self.wordWrap():
            super().paintEvent(event)
            return
        if text_w <= cr.width() and abs(self._entry_offset) < 0.1:
            super().paintEvent(event)
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setFont(self.font())
        painter.setPen(self.palette().color(self.foregroundRole()))
        painter.setClipRect(cr)
        if text_w > cr.width() and not self._scroll_enabled:
            elided = self.fontMetrics().elidedText(
                txt,
                Qt.TextElideMode.ElideRight,
                cr.width(),
            )
            painter.drawText(
                QRectF(cr.x(), cr.y() + self._entry_offset, cr.width(), cr.height()),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignHCenter,
                elided,
            )
            painter.end()
            return
        if text_w <= cr.width():
            flags = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignHCenter
            painter.drawText(
                QRectF(cr.x(), cr.y() + self._entry_offset, cr.width(), cr.height()),
                flags,
                txt,
            )
            painter.end()
            return
        span = text_w + self._gap
        x1 = float(cr.x()) - self._offset
        x2 = x1 + span
        flags = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        painter.drawText(
            QRectF(x1, cr.y() + self._entry_offset, text_w + 12, cr.height()),
            flags,
            txt,
        )
        if x2 < cr.right():
            painter.drawText(
                QRectF(x2, cr.y() + self._entry_offset, text_w + 12, cr.height()),
                flags,
                txt,
            )
        painter.end()


class VectorIconButton(QPushButton):
    """Crisp anti-aliased QPainter vector icon button matching Foggy Charcoal & Sage."""

    def __init__(
        self,
        icon_kind: str,
        size: int = 34,
        circle_accent: bool = False,
        active_circle: bool = False,
        tooltip: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self.icon_kind = icon_kind
        self.btn_size = size
        self.circle_accent = circle_accent
        self.active_circle = active_circle
        self._hovered = False
        self._pressed = False
        self._active_toggle = False
        self._accent_color = QColor(TOKEN_ACCENT_PRIMARY)
        self._accent_hover = QColor(TOKEN_ACCENT_HOVER)
        self._accent_active = QColor(TOKEN_ACCENT_ACTIVE)
        self._accent_subtle = QColor(TOKEN_ACCENT_SUBTLE)

        self.setFixedSize(size, size)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setFlat(True)
        if tooltip:
            self.setToolTip(tooltip)

    def set_icon_kind(self, kind: str):
        if self.icon_kind != kind:
            self.icon_kind = kind
            if self.circle_accent:
                self.setToolTip("Pause" if kind == "pause" else "Play / Resume")
            self.update()

    def set_active_toggle(self, active: bool):
        if self._active_toggle != active:
            self._active_toggle = active
            self.update()

    def set_theme_colors(self, accent: str, accent_hover: str, accent_active: str, accent_subtle: str):
        self._accent_color = QColor(accent)
        self._accent_hover = QColor(accent_hover)
        self._accent_active = QColor(accent_active)
        self._accent_subtle = QColor(accent_subtle)
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self._pressed = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self.update()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self._pressed = False
        self.update()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = float(self.width()), float(self.height())
        cx, cy = w / 2.0, h / 2.0

        if self.circle_accent:
            if not self.isEnabled():
                bg = QColor(TOKEN_BG_TERTIARY)
            elif self._pressed:
                bg = self._accent_active
            elif self._hovered:
                bg = self._accent_hover
            else:
                bg = self._accent_color
            p.setPen(QPen(QColor(TOKEN_BORDER_FOCUS), 1.0))
            p.setBrush(QBrush(bg))
            p.drawEllipse(QRectF(1.0, 1.0, w - 2.0, h - 2.0))
            fg = QColor("#FFFFFF") if self.isEnabled() else QColor(TOKEN_TEXT_MUTED)
        elif self._active_toggle and self.active_circle:
            if not self.isEnabled():
                bg = QColor(TOKEN_BG_TERTIARY)
                fg = QColor(TOKEN_TEXT_MUTED)
            else:
                accent = (
                    self._accent_active
                    if self._pressed
                    else self._accent_hover
                    if self._hovered
                    else self._accent_color
                )
                bg = accent.darker(125)
                fg = QColor("#FFFFFF")
            p.setPen(QPen(QColor(TOKEN_BORDER_FOCUS), 1.0))
            p.setBrush(QBrush(bg))
            p.drawEllipse(QRectF(1.0, 1.0, w - 2.0, h - 2.0))
        else:
            if self._active_toggle:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QBrush(self._accent_subtle))
                p.drawRoundedRect(QRectF(1.0, 1.0, w - 2.0, h - 2.0), 8.0, 8.0)
                fg = self._accent_color
            elif self._pressed:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QBrush(QColor(TOKEN_ROW_PRESSED)))
                p.drawRoundedRect(QRectF(1.0, 1.0, w - 2.0, h - 2.0), 8.0, 8.0)
                fg = QColor(TOKEN_TEXT_PRIMARY)
            elif self._hovered and self.isEnabled():
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QBrush(QColor(TOKEN_BG_TERTIARY)))
                p.drawRoundedRect(QRectF(1.0, 1.0, w - 2.0, h - 2.0), 8.0, 8.0)
                fg = QColor(TOKEN_TEXT_PRIMARY)
            else:
                fg = QColor(TOKEN_TEXT_SECONDARY) if self.isEnabled() else QColor(TOKEN_TEXT_MUTED)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(fg))

        if self.icon_kind == "play":
            s = w * 0.19
            poly = QPolygonF(
                [
                    QPointF(cx - s * 0.65, cy - s),
                    QPointF(cx - s * 0.65, cy + s),
                    QPointF(cx + s * 1.15, cy),
                ]
            )
            p.drawPolygon(poly)
        elif self.icon_kind == "pause":
            bw = 2.6
            bh = w * 0.34
            gap = 3.6
            p.drawRoundedRect(QRectF(cx - gap / 2.0 - bw, cy - bh / 2.0, bw, bh), 1.2, 1.2)
            p.drawRoundedRect(QRectF(cx + gap / 2.0, cy - bh / 2.0, bw, bh), 1.2, 1.2)
        elif self.icon_kind == "stop":
            side = w * 0.31
            p.drawRoundedRect(QRectF(cx - side / 2.0, cy - side / 2.0, side, side), 2.0, 2.0)
        elif self.icon_kind == "refresh":
            fg_col = p.brush().color() if p.brush().style() != Qt.BrushStyle.NoBrush else p.pen().color()
            r = w * 0.23
            arc_rect = QRectF(cx - r, cy - r, r * 2.0, r * 2.0)
            p.setPen(QPen(fg_col, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawArc(arc_rect, 45 * 16, 285 * 16)
            ax = cx + r * 0.7071
            ay = cy - r * 0.7071
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(fg_col))
            p.drawPolygon(
                QPolygonF(
                    [
                        QPointF(ax + 2.2, ay + 2.2),
                        QPointF(ax + 1.6, ay - 3.2),
                        QPointF(ax - 3.2, ay + 1.6),
                    ]
                )
            )
        elif self.icon_kind == "prev":
            s = w * 0.17
            bar_w = 2.2
            p.drawRoundedRect(QRectF(cx - s * 1.05, cy - s, bar_w, s * 2.0), 1.0, 1.0)
            poly = QPolygonF(
                [
                    QPointF(cx + s * 0.95, cy - s),
                    QPointF(cx + s * 0.95, cy + s),
                    QPointF(cx - s * 0.65, cy),
                ]
            )
            p.drawPolygon(poly)
        elif self.icon_kind == "next":
            s = w * 0.17
            bar_w = 2.2
            poly = QPolygonF(
                [
                    QPointF(cx - s * 0.95, cy - s),
                    QPointF(cx - s * 0.95, cy + s),
                    QPointF(cx + s * 0.65, cy),
                ]
            )
            p.drawPolygon(poly)
            p.drawRoundedRect(QRectF(cx + s * 0.85, cy - s, bar_w, s * 2.0), 1.0, 1.0)
        elif self.icon_kind == "repeat":
            pen = QPen(fg, 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            rx, ry = w * 0.25, h * 0.30
            rw, rh = w * 0.50, h * 0.40
            path = QPainterPath()
            path.moveTo(rx + 4, ry)
            path.lineTo(rx + rw - 2, ry)
            path.lineTo(rx + rw - 2, ry + rh * 0.45)
            path.moveTo(rx + rw - 4, ry + rh)
            path.lineTo(rx + 2, ry + rh)
            path.lineTo(rx + 2, ry + rh * 0.55)
            p.drawPath(path)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(fg))
            p.drawPolygon(
                QPolygonF(
                    [
                        QPointF(rx + rw - 5, ry - 3),
                        QPointF(rx + rw - 5, ry + 3),
                        QPointF(rx + rw + 0.5, ry),
                    ]
                )
            )
            p.drawPolygon(
                QPolygonF(
                    [
                        QPointF(rx + 5, ry + rh - 3),
                        QPointF(rx + 5, ry + rh + 3),
                        QPointF(rx - 0.5, ry + rh),
                    ]
                )
            )
        elif self.icon_kind == "volume":
            # Speaker cone + subtle wave
            cone = QPolygonF(
                [
                    QPointF(cx - 6.5, cy - 2.5),
                    QPointF(cx - 3.2, cy - 2.5),
                    QPointF(cx + 0.8, cy - 5.8),
                    QPointF(cx + 0.8, cy + 5.8),
                    QPointF(cx - 3.2, cy + 2.5),
                    QPointF(cx - 6.5, cy + 2.5),
                ]
            )
            p.drawPolygon(cone)
            pen = QPen(fg, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawArc(QRectF(cx + 1.0, cy - 3.5, 4.5, 7.0), -45 * 16, 90 * 16)
            p.drawArc(QRectF(cx + 2.0, cy - 6.0, 7.5, 12.0), -45 * 16, 90 * 16)
        elif self.icon_kind == "external":
            pen = QPen(fg, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawLine(QPointF(cx - 4.5, cy + 4.5), QPointF(cx + 5.0, cy - 5.0))
            p.drawLine(QPointF(cx + 0.5, cy - 5.0), QPointF(cx + 5.0, cy - 5.0))
            p.drawLine(QPointF(cx + 5.0, cy - 5.0), QPointF(cx + 5.0, cy - 0.5))
            p.drawArc(QRectF(cx - 5.5, cy - 3.5, 9.0, 9.0), 90 * 16, 180 * 16)
        elif self.icon_kind == "cc":
            p.setPen(QPen(fg, 1.4))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(cx - 9.0, cy - 6.5, 18.0, 13.0), 3.0, 3.0)
            p.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 7.5, cy - 5.0, 15.0, 10.0), Qt.AlignmentFlag.AlignCenter, "CC")
        elif self.icon_kind == "settings":
            p.setPen(QPen(fg, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(cx - 6.2, cy - 6.2, 12.4, 12.4))
            p.drawEllipse(QRectF(cx - 2.2, cy - 2.2, 4.4, 4.4))
            for angle in range(0, 360, 45):
                radians = angle * 3.141592653589793 / 180.0
                inner = QPointF(cx + 6.0 * math.cos(radians), cy + 6.0 * math.sin(radians))
                outer = QPointF(cx + 9.0 * math.cos(radians), cy + 9.0 * math.sin(radians))
                p.drawLine(inner, outer)


class LiveIndicatorWidget(QWidget):
    """Clickable status button showing live-edge state and jumping to live on click."""

    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_live = False
        self._at_live_edge = True
        self._hovered = False
        self._pressed = False
        self.setFixedSize(54, 22)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setToolTip("Not a live stream")
        self.setVisible(False)

    def set_live_state(self, is_live, at_live_edge=True):
        lv = bool(is_live)
        edge = bool(at_live_edge)
        changed = (self._is_live != lv) or (self._at_live_edge != edge)
        self._is_live = lv
        self._at_live_edge = edge
        if not self._is_live:
            self._hovered = False
            self._pressed = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.setToolTip("Not a live stream")
            if self.isVisible():
                self.setVisible(False)
            return
        if not self.isVisible():
            self.setVisible(True)
        if changed:
            if self._at_live_edge:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
                self.setToolTip("Live (at live edge)")
            else:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
                self.setToolTip("Behind live edge - click to fly to live")
            self.update()

    def set_live(self, is_live):
        self.set_live_state(is_live, self._at_live_edge)

    def is_live(self):
        return self._is_live

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self._pressed = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._is_live:
            self._pressed = True
            self.update()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        was_pressed = self._pressed
        self._pressed = False
        self.update()
        if (
            was_pressed
            and event.button() == Qt.MouseButton.LeftButton
            and self._is_live
            and self.rect().contains(event.position().toPoint())
        ):
            self.clicked.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        w = float(self.width())
        h = float(self.height())
        cy = h / 2.0
        dot_x = 10.0

        if self._is_live:
            if self._pressed:
                bg = QColor(255, 255, 255, 36)
                border = QColor(255, 255, 255, 60)
            elif self._hovered:
                bg = QColor(255, 255, 255, 24)
                border = QColor(255, 255, 255, 46)
            elif not self._at_live_edge:
                bg = QColor(255, 255, 255, 14)
                border = QColor(255, 255, 255, 34)
            else:
                bg = QColor(255, 59, 48, 26)
                border = QColor(255, 59, 48, 64)
            p.setPen(QPen(border, 1.0))
            p.setBrush(QBrush(bg))
            p.drawRoundedRect(QRectF(0.5, 1.0, w - 1.0, h - 2.0), 10.0, 10.0)

        if self._is_live and self._at_live_edge:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(QColor(255, 59, 48, 84)))
            p.drawEllipse(QPointF(dot_x, cy), 6.2, 6.2)
            dot_col = QColor("#FF3B30")
            txt_col = QColor("#FFFFFF")
        elif self._is_live and not self._at_live_edge:
            dot_col = QColor("#8E8E93")
            txt_col = QColor("#D1D1D6")
        else:
            dot_col = QColor("#5A5A5E")
            txt_col = QColor("#8E8E93")

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(dot_col))
        p.drawEllipse(QPointF(dot_x, cy), 3.6, 3.6)

        font = QFont(UI_FONT_FAMILY, 9)
        font.setPixelSize(11)
        font.setWeight(QFont.Weight.DemiBold)
        p.setFont(font)
        p.setPen(txt_col)
        p.drawText(
            QRectF(18.0, 0.0, w - 18.0, h),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            "Live",
        )
        p.end()


class SeekBarWidget(QWidget):
    """4px hairline scrubber bar with 12px circular thumb on hover/drag (DESIGN.md)."""

    seek_pressed = Signal()
    seek_moved = Signal(float)
    seek_released = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._min_val = 0.0
        self._max_val = 100.0
        self._val = 0.0
        self._enabled = False
        self._hovered = False
        self._dragging = False
        self._accent = QColor(TOKEN_ACCENT_PRIMARY)
        self._accent_hover = QColor(TOKEN_ACCENT_HOVER)

        self.setFixedHeight(18)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_range(self, min_v: float, max_v: float):
        self._min_val = float(min_v)
        self._max_val = max(float(min_v) + 0.001, float(max_v))
        self.update()

    def set_value(self, val: float):
        self._val = max(self._min_val, min(self._max_val, float(val)))
        self.update()

    def value(self) -> float:
        return self._val

    def set_seek_enabled(self, enabled: bool):
        self._enabled = bool(enabled)
        self.setCursor(Qt.CursorShape.PointingHandCursor if self._enabled else Qt.CursorShape.ArrowCursor)
        self.update()

    def set_theme_colors(self, accent: str, accent_hover: str):
        self._accent = QColor(accent)
        self._accent_hover = QColor(accent_hover)
        self.update()

    def _pos_to_value(self, x: float) -> float:
        pad = 6.0
        usable = max(1.0, float(self.width()) - pad * 2.0)
        ratio = max(0.0, min(1.0, (x - pad) / usable))
        return self._min_val + ratio * (self._max_val - self._min_val)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._enabled:
            self._dragging = True
            self._val = self._pos_to_value(event.position().x())
            self.update()
            self.seek_pressed.emit()
            self.seek_moved.emit(self._val)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging and self._enabled:
            self._val = self._pos_to_value(event.position().x())
            self.update()
            self.seek_moved.emit(self._val)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._dragging and event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            if self._enabled:
                self._val = self._pos_to_value(event.position().x())
                self.update()
                self.seek_released.emit(self._val)
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w = float(self.width())
        cy = float(self.height()) / 2.0
        pad = 6.0
        track_w = max(4.0, w - pad * 2.0)
        track_h = 5.0 if (self._hovered or self._dragging) and self._enabled else 4.0

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(TOKEN_BG_TERTIARY)))
        p.drawRoundedRect(QRectF(pad, cy - track_h / 2.0, track_w, track_h), track_h / 2.0, track_h / 2.0)

        span = max(0.001, self._max_val - self._min_val)
        ratio = max(0.0, min(1.0, (self._val - self._min_val) / span))
        fill_w = track_w * ratio
        if fill_w > 0.5:
            is_apple = self._accent.lightness() < 150; fill_col = QColor("#D1D1D6" if (self._hovered or self._dragging) else "#FFFFFF") if is_apple else (self._accent_hover if (self._hovered or self._dragging) else self._accent)
            p.setBrush(QBrush(fill_col))
            p.drawRoundedRect(QRectF(pad, cy - track_h / 2.0, fill_w, track_h), track_h / 2.0, track_h / 2.0)

        if self._enabled and (self._hovered or self._dragging):
            tx = pad + fill_w
            p.setBrush(QBrush(self._accent_hover))
            p.drawEllipse(QPointF(tx, cy), 6.0, 6.0)


class VolumeSliderWidget(QWidget):
    """Compact 80px volume slider matching DESIGN.md."""

    volume_changed = Signal(int)

    def __init__(self, initial: int = 80, parent=None):
        super().__init__(parent)
        self._val = max(0, min(100, int(initial)))
        self._hovered = False
        self._dragging = False
        self._accent = QColor(TOKEN_ACCENT_PRIMARY)
        self._accent_hover = QColor(TOKEN_ACCENT_HOVER)

        self.setFixedSize(80, 18)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_value(self, val: int):
        self._val = max(0, min(100, int(val)))
        self.update()

    def value(self) -> int:
        return self._val

    def set_theme_colors(self, accent: str, accent_hover: str):
        self._accent = QColor(accent)
        self._accent_hover = QColor(accent_hover)
        self.update()

    def _x_to_vol(self, x: float) -> int:
        pad = 6.0
        usable = max(1.0, float(self.width()) - pad * 2.0)
        ratio = max(0.0, min(1.0, (x - pad) / usable))
        return int(round(ratio * 100))

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            new_v = self._x_to_vol(event.position().x())
            if new_v != self._val:
                self._val = new_v
                self.update()
                self.volume_changed.emit(self._val)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging:
            new_v = self._x_to_vol(event.position().x())
            if new_v != self._val:
                self._val = new_v
                self.update()
                self.volume_changed.emit(self._val)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            self.update()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w = float(self.width())
        cy = float(self.height()) / 2.0
        pad = 6.0
        track_w = max(4.0, w - pad * 2.0)
        track_h = 4.0

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(TOKEN_BG_TERTIARY)))
        p.drawRoundedRect(QRectF(pad, cy - track_h / 2.0, track_w, track_h), 2.0, 2.0)

        ratio = self._val / 100.0
        fill_w = track_w * ratio
        if fill_w > 0.5:
            is_apple_v = self._accent.lightness() < 150; p.setBrush(QBrush(QColor("#D1D1D6" if (self._hovered or self._dragging) else "#FFFFFF") if is_apple_v else (self._accent_hover if (self._hovered or self._dragging) else self._accent)))
            p.drawRoundedRect(QRectF(pad, cy - track_h / 2.0, fill_w, track_h), 2.0, 2.0)

        tx = pad + fill_w
        r = 5.5 if (self._hovered or self._dragging) else 4.5
        p.setBrush(QBrush(self._accent_hover if (self._hovered or self._dragging) else QColor(TOKEN_TEXT_PRIMARY)))
        p.drawEllipse(QPointF(tx, cy), r, r)


class ArtworkWidget(QWidget):
    """GPU-rendered rounded thumbnail / album cover with placeholder state."""

    def __init__(self, width: int, height: int, radius: int = 8, parent=None):
        super().__init__(parent)
        self._w = width
        self._h = height
        self._radius = radius
        self._pixmap: QPixmap | None = None
        self.setFixedSize(width, height)

    def set_pixmap(self, pm: QPixmap | None):
        self._pixmap = pm
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        rect = QRectF(0.0, 0.0, float(self._w), float(self._h))

        if self._pixmap and not self._pixmap.isNull():
            p.drawPixmap(QPoint(0, 0), self._pixmap)
        else:
            p.setPen(QPen(QColor(TOKEN_BORDER_SUBTLE), 1.0))
            p.setBrush(QBrush(QColor(TOKEN_BG_TERTIARY)))
            p.drawRoundedRect(rect.adjusted(0.5, 0.5, -0.5, -0.5), float(self._radius), float(self._radius))
            # Subtle sage music note glyph
            cx, cy = self._w / 2.0, self._h / 2.0
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(QColor(TOKEN_TEXT_MUTED)))
            p.drawEllipse(QPointF(cx - 2.0, cy + 4.0), 3.2, 2.4)
            p.drawRoundedRect(QRectF(cx + 0.2, cy - 6.0, 1.8, 10.0), 0.9, 0.9)
            p.drawRoundedRect(QRectF(cx + 0.2, cy - 6.0, 5.5, 2.2), 1.0, 1.0)


class TrackRowWidget(QWidget):
    """Single-widget custom-painted 56px track row implementing all 4 DESIGN.md states + marquee text."""

    clicked = Signal(dict)

    def __init__(self, item: dict, is_active: bool = False, accent_hex: str = TOKEN_ACCENT_PRIMARY, parent=None):
        super().__init__(parent)
        self.item = item
        self._is_active = is_active
        self._hovered = False
        self._pressed = False
        self._thumb: QPixmap | None = None
        self._accent = QColor(accent_hex)
        self._row_active = QColor(TOKEN_ROW_ACTIVE)

        self._title_offset = 0.0
        self._sub_offset = 0.0
        self._title_pause = 47
        self._sub_pause = 47
        self._gap = 48
        self._step = 1.15
        self._avail_text_w = 0

        self._marquee_timer = QTimer(self)
        self._marquee_timer.setInterval(30)
        self._marquee_timer.timeout.connect(self._on_marquee_tick)
        _ACTIVE_MARQUEES.add(self)
        self.destroyed.connect(lambda *_: _ACTIVE_MARQUEES.discard(self))

        self.setFixedHeight(56)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _fonts(self):
        title_font = QFont(UI_FONT_FAMILY, 10)
        title_font.setPixelSize(13)
        title_font.setWeight(QFont.Weight.DemiBold)
        sub_font = QFont(UI_FONT_FAMILY, 9)
        sub_font.setPixelSize(11)
        sub_font.setWeight(QFont.Weight.Normal)
        return title_font, sub_font

    def _needs_scroll(self) -> tuple[bool, bool]:
        if self._avail_text_w <= 12:
            return False, False
        tf, sf = self._fonts()
        title_txt = str(self.item.get("title") or "")
        sub_txt = str(self.item.get("channel") or "")
        t_over = QFontMetrics(tf).horizontalAdvance(title_txt) > self._avail_text_w
        s_over = QFontMetrics(sf).horizontalAdvance(sub_txt) > self._avail_text_w
        return t_over, s_over

    def _sync_marquee_timer(self, reset: bool = False, delay_ticks: int = 47):
        if reset:
            self._title_offset = 0.0
            self._sub_offset = 0.0
            self._title_pause = delay_ticks
            self._sub_pause = delay_ticks
        t_over, s_over = self._needs_scroll()
        if _is_widget_window_shown(self) and (t_over or s_over):
            if not self._marquee_timer.isActive():
                self._marquee_timer.start()
        else:
            self._marquee_timer.stop()
            self._title_offset = 0.0
            self._sub_offset = 0.0

    def _pause_for_hidden_window(self):
        self._marquee_timer.stop()
        self._title_offset = 0.0
        self._sub_offset = 0.0
        self._title_pause = 27
        self._sub_pause = 27

    def _resume_for_shown_window(self, delay_ticks: int = 27):
        self._sync_marquee_timer(reset=True, delay_ticks=delay_ticks)
        self.update()

    def _on_marquee_tick(self):
        if not _is_widget_window_shown(self):
            self._pause_for_hidden_window()
            return
        t_over, s_over = self._needs_scroll()
        if not (t_over or s_over):
            self._marquee_timer.stop()
            self._title_offset = 0.0
            self._sub_offset = 0.0
            self.update()
            return
        if self._hovered:
            return
        tf, sf = self._fonts()
        if t_over:
            if self._title_pause > 0:
                self._title_pause -= 1
            else:
                span_t = QFontMetrics(tf).horizontalAdvance(str(self.item.get("title") or "")) + self._gap
                self._title_offset += self._step
                if self._title_offset >= span_t:
                    self._title_offset = 0.0
                    self._title_pause = 47
        else:
            self._title_offset = 0.0

        if s_over:
            if self._sub_pause > 0:
                self._sub_pause -= 1
            else:
                span_s = QFontMetrics(sf).horizontalAdvance(str(self.item.get("channel") or "")) + self._gap
                self._sub_offset += self._step
                if self._sub_offset >= span_s:
                    self._sub_offset = 0.0
                    self._sub_pause = 47
        else:
            self._sub_offset = 0.0

        self.update()

    def showEvent(self, event):
        super().showEvent(event)
        self._sync_marquee_timer(reset=True, delay_ticks=27)

    def hideEvent(self, event):
        self._pause_for_hidden_window()
        super().hideEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_marquee_timer(reset=False)

    def set_active(self, active: bool):
        if self._is_active != active:
            self._is_active = active
            self.update()

    def set_theme_colors(self, accent_hex: str, row_active_hex: str):
        self._accent = QColor(accent_hex)
        self._row_active = QColor(row_active_hex)
        self.update()

    def set_thumbnail(self, pm: QPixmap | None):
        self._thumb = pm
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self._pressed = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self.update()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        was_pressed = self._pressed
        self._pressed = False
        self.update()
        if was_pressed and event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit(self.item)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        r = self.rect().adjusted(0, 1, 0, -1)
        if self._pressed:
            bg = QColor(TOKEN_ROW_PRESSED)
        elif self._is_active:
            bg = QColor(self._row_active)
        elif self._hovered:
            bg = QColor(TOKEN_ROW_HOVER)
        else:
            bg = None

        if bg is not None:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(bg)
            painter.drawRoundedRect(QRectF(r), 8.0, 8.0)

        thumb_rect = QRectF(12.0, 10.0, 64.0, 36.0)
        if self._thumb is not None and not self._thumb.isNull():
            painter.drawPixmap(thumb_rect.topLeft(), self._thumb)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#2C2C2E"))
            painter.drawRoundedRect(thumb_rect, 6.0, 6.0)

        title_font, sub_font = self._fonts()
        is_mix = bool(self.item.get("is_mix_card") or self.item.get("is_mix"))
        dur_str = str(self.item.get("duration_str") or "")

        right_limit = float(self.width() - 14)
        if is_mix:
            badge_txt = "YouTube Mix"
            painter.setFont(sub_font)
            bw = QFontMetrics(sub_font).horizontalAdvance(badge_txt) + 18
            bh = 22.0
            bx = right_limit - bw
            by = (self.height() - bh) / 2.0
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#2C2C2E"))
            painter.drawRoundedRect(QRectF(bx, by, bw, bh), 11.0, 11.0)
            painter.setPen(QColor("#FFFFFF"))
            painter.drawText(QRectF(bx, by, bw, bh), Qt.AlignmentFlag.AlignCenter, badge_txt)
            right_limit = bx - 12.0
        elif dur_str:
            painter.setFont(sub_font)
            dw = QFontMetrics(sub_font).horizontalAdvance(dur_str)
            dx = right_limit - dw
            painter.setPen(QColor(TOKEN_TEXT_MUTED))
            painter.drawText(QRectF(dx, 0.0, dw + 2.0, float(self.height())), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, dur_str)
            right_limit = dx - 14.0

        text_x = 90.0
        avail_w = max(0.0, right_limit - text_x)
        if int(avail_w) != self._avail_text_w:
            self._avail_text_w = int(avail_w)
            QTimer.singleShot(0, lambda: self._sync_marquee_timer(reset=False))

        if avail_w > 8.0:
            title_txt = str(self.item.get("title") or "")
            painter.setFont(title_font)
            painter.setPen(QColor(TOKEN_TEXT_PRIMARY))
            t_rect = QRectF(text_x, 9.0, avail_w, 20.0)
            painter.save()
            painter.setClipRect(t_rect)
            tw = QFontMetrics(title_font).horizontalAdvance(title_txt)
            flags = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
            if tw <= avail_w:
                painter.drawText(t_rect, flags, title_txt)
            else:
                span_t = tw + self._gap
                x1 = text_x - self._title_offset
                x2 = x1 + span_t
                painter.drawText(QRectF(x1, 9.0, tw + 12.0, 20.0), flags, title_txt)
                if x2 < text_x + avail_w:
                    painter.drawText(QRectF(x2, 9.0, tw + 12.0, 20.0), flags, title_txt)
            painter.restore()

            sub_txt = str(self.item.get("channel") or "")
            painter.setFont(sub_font)
            painter.setPen(QColor(TOKEN_TEXT_SECONDARY))
            s_rect = QRectF(text_x, 29.0, avail_w, 18.0)
            painter.save()
            painter.setClipRect(s_rect)
            sw = QFontMetrics(sub_font).horizontalAdvance(sub_txt)
            if sw <= avail_w:
                painter.drawText(s_rect, flags, sub_txt)
            else:
                span_s = sw + self._gap
                sx1 = text_x - self._sub_offset
                sx2 = sx1 + span_s
                painter.drawText(QRectF(sx1, 29.0, sw + 12.0, 18.0), flags, sub_txt)
                if sx2 < text_x + avail_w:
                    painter.drawText(QRectF(sx2, 29.0, sw + 12.0, 18.0), flags, sub_txt)
            painter.restore()

        painter.end()


class TickCheckBox(QCheckBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.isChecked():
            return

        option = QStyleOptionButton()
        self.initStyleOption(option)
        indicator = self.style().subElementRect(
            QStyle.SubElement.SE_CheckBoxIndicator,
            option,
            self,
        )
        if indicator.isEmpty():
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(
            QPen(
                QColor("#FFFFFF"),
                2.0,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        middle = QPointF(indicator.left() + 6.0, indicator.bottom() - 4.0)
        painter.drawLine(
            QPointF(indicator.left() + 3.0, indicator.center().y()),
            middle,
        )
        painter.drawLine(
            middle,
            QPointF(indicator.right() - 3.0, indicator.top() + 4.0),
        )
        painter.end()


class YouTubeAudioWindow(QMainWindow):
    def __init__(self, preflight: bool = False):
        super().__init__()
        self._preflight = preflight
        self._ui_invoker = _UiInvoker(self)

        # Playback & Session State
        self.session_id = 0
        self.stop_requested = False
        self.skip_requested = False
        self._interrupt_event = threading.Event()
        self.is_paused = False
        self.desired_paused = False
        self.is_buffering = False
        self.repeat_enabled = False
        self.volume = 80
        self.current_video_id: str | None = None
        self.current_duration = 0
        self.current_elapsed = 0.0
        self.current_is_live = False
        self.live_start_timestamp: float | None = None
        self._live_at_edge = True
        self._live_dvr_min = 0.0
        self._live_dvr_max = 0.0
        self._live_edge_lag = 0.0
        self._live_has_seekable_range = False
        self._live_has_mpv_duration = False
        self._live_behind_sec = 0.0
        self._live_jump_guard_until = 0.0
        self._last_rendered_sec = -1
        self._clock_anchor_pos = 0.0
        self._clock_anchor_mono = time.monotonic()
        self._clock_running = False
        self._clock_resolution_pending = False
        self.is_seeking = False
        self._subtitle_lock = threading.RLock()
        self._subtitle_track_token = ""
        self._subtitle_request_token = 0
        self.subtitle_tracks: list[dict[str, str]] = []
        self.selected_subtitle_track: dict[str, str] | None = None
        self.subtitle_cues: list[tuple[float, float, str]] = []
        self._subtitle_cue_starts: list[float] = []
        self.subtitle_enabled = False
        self.subtitle_scrolling_enabled = True
        self._subtitle_base_font_size = 16
        self._subtitle_min_font_size = 12
        self._subtitle_error_text = ""
        self.subtitle_preferred_language: str | None = None
        self._subtitle_dock_anim: QVariantAnimation | None = None
        self._subtitle_text_anim: QVariantAnimation | None = None
        self._subtitle_exit_animating = False
        self._subtitle_language_popup: QFrame | None = None
        self._dock_base_height = 92
        self._dock_subtitle_base_height = 154
        self._dock_subtitle_height = self._dock_subtitle_base_height

        # Queue & Mix State
        self.is_mix_mode = False
        self.mix_playlist_id: str | None = None
        self.mix_title: str | None = None
        self.mix_index: int | None = None
        self.mix_params: str | None = None
        self.mix_continuation: str | None = None
        self.automix_info: dict | None = None
        self.mix_queue: list[dict] = []
        self.played_ids: set[str] = set()
        self.play_history: list[dict] = []
        self.prev_track_override: dict | None = None

        # View & Caching State
        self.list_mode = "home"
        self.home_feed_items: list[dict] = []
        self.search_results: list[dict] = []
        self.row_widgets: dict[str, TrackRowWidget] = {}
        self.thumb_cache: OrderedDict[str, Image.Image] = OrderedDict()
        self.thumb_inflight: set[str] = set()
        self.tray_icon = None
        self._quitting = False
        self._signin_in_progress = False
        self._dock_visible = False

        # Process & IPC Locks
        self._mpv_lock = threading.Lock()
        self.mpv_proc: subprocess.Popen | None = None
        self.mpv_ipc: MpvIpcClient | None = None
        self.current_mpv_pipe: str | None = None
        self._pending_pause_req_id: int | None = None

        # Active Theme State & Smooth Color Transition
        self._theme = _build_idle_theme()
        self._theme_anim: QVariantAnimation | None = None
        self._last_titlebar_hex = ""

        # Window Configuration (760x720 default, min 640x560 per DESIGN.md)
        self.setWindowTitle(f"{APP_NAME}  v.{APP_VERSION}")
        self.resize(760, 720)
        self.setMinimumSize(640, 560)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._player_started = False
        self._signin_view = None
        self._signin_page = None
        self._signin_profile = None
        self._signin_proc: subprocess.Popen | None = None
        self._signin_cdp_port: int | None = None
        self._signin_edge_hwnd: int | None = None
        self._signin_poll_gen = 0
        self._signin_completing = False
        self._signin_cookie_map: dict[tuple[str, str, str], dict] = {}
        self._winget_proc: QProcess | None = None

        self._apply_window_icons()
        self._build_ui()
        self._apply_theme_colors(self._theme)
        self._subtitle_timer = QTimer(self)
        self._subtitle_timer.setInterval(120)
        self._subtitle_timer.timeout.connect(self._update_subtitle_caption)

        if self._preflight:
            QTimer.singleShot(25, self._finish_preflight)
            return

        _init_mpv_kill_job()
        reload_persistent_session_cookies()
        self._update_signin_btn_style()

        # 20Hz smooth clock timer (lightweight, only updates when playing)
        self._clock_timer = QTimer(self)
        self._clock_timer.setInterval(50)
        self._clock_timer.timeout.connect(self._ui_clock_tick)
        self._clock_timer.start()
        self._marquee_win_filter = _WindowMarqueeVisibilityFilter(self)
        self.installEventFilter(self._marquee_win_filter)

        self._start_single_instance_listener()
        self._register_hotkeys()
        threading.Thread(target=register_windows_installed_app, daemon=True).start()
        self._route_startup_page()

    def _run_on_ui(self, fn):
        if self._quitting:
            return
        self._ui_invoker.invoke_signal.emit(fn)

    def _finish_preflight(self):
        self._quitting = True
        QApplication.quit()

    def _apply_window_icons(self):
        if not os.path.exists(APP_ICON_FILE):
            return
        try:
            from PySide6.QtGui import QIcon
            from PySide6.QtWidgets import QApplication
            ico = QIcon(APP_ICON_FILE)
            app_inst = QApplication.instance()
            if app_inst is not None:
                app_inst.setWindowIcon(ico)
            self.setWindowIcon(ico)
        except Exception:
            pass
        if os.name == "nt":
            try:
                user32 = ctypes.windll.user32
                hwnd = int(self.winId())
                root_hwnd = user32.GetAncestor(hwnd, 2) or hwnd
                h_big = user32.LoadImageW(None, APP_ICON_FILE, 1, 48, 48, 0x00000010)
                h_small = user32.LoadImageW(None, APP_ICON_FILE, 1, 16, 16, 0x00000010)
                for target_h in {hwnd, root_hwnd}:
                    if target_h:
                        if h_big:
                            user32.SendMessageW(target_h, 0x0080, 1, h_big)
                        if h_small:
                            user32.SendMessageW(target_h, 0x0080, 0, h_small)
            except Exception:
                pass

    def showEvent(self, event):
        super().showEvent(event)
        self._sync_titlebar_once(self._theme["bg"])

    def closeEvent(self, event):
        if self._quitting:
            event.accept()
            return
        event.ignore()
        self.hide_to_tray()

    def _start_single_instance_listener(self):
        import socket

        if isinstance(_SINGLE_INSTANCE_LOCK, socket.socket):
            srv = _SINGLE_INSTANCE_LOCK
        else:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                srv.bind(("127.0.0.1", SINGLE_INSTANCE_PORT))
                srv.listen(2)
            except OSError:
                return

        def server():
            while not self._quitting:
                try:
                    conn, _ = srv.accept()
                    with conn:
                        data = conn.recv(64)
                        if data:
                            self._run_on_ui(self.bring_to_front)
                except Exception:
                    time.sleep(0.2)

        threading.Thread(target=server, daemon=True).start()

    def bring_to_front(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self._sync_titlebar_once(self._theme["bg"])

    def _sync_titlebar_once(self, bg_hex: str):
        if bg_hex == self._last_titlebar_hex:
            return
        self._last_titlebar_hex = bg_hex
        try:
            hwnd = int(self.winId())
            _apply_windows_titlebar_color(hwnd, bg_hex)
        except Exception:
            pass

    # ---------------- UI Construction (DESIGN.md Layout Architecture) ----------------
    def _create_setup_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("MainCanvas")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 36, 40, 36)
        layout.setSpacing(14)

        title = QLabel("Audio Engine Unavailable")
        title.setObjectName("SectionHeading")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        blurb = QLabel(
            "YouTube Audio could not locate its built-in audio playback engine (mpv.exe) "
            "inside this application folder. Please reinstall or re-extract the app folder, "
            "or restore the missing file below."
        )
        blurb.setWordWrap(True)
        blurb.setObjectName("DockTrackMeta")

        self.setup_status = QLabel("Checking audio engine…")
        self.setup_status.setWordWrap(True)
        self.setup_status.setObjectName("DockStatusText")

        btn_row = QHBoxLayout()
        self.setup_install_mpv_btn = QPushButton("Download Audio Engine")
        self.setup_install_mpv_btn.setObjectName("PrimaryActionBtn")
        self.setup_install_mpv_btn.setFixedHeight(36)
        self.setup_install_mpv_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setup_install_mpv_btn.clicked.connect(self._install_mpv_via_winget)

        self.setup_recheck_btn = QPushButton("Retry")
        self.setup_recheck_btn.setObjectName("UtilPillBtn")
        self.setup_recheck_btn.setFixedHeight(36)
        self.setup_recheck_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setup_recheck_btn.clicked.connect(self._refresh_setup_status)

        self.setup_continue_btn = QPushButton("Continue")
        self.setup_continue_btn.setObjectName("PrimaryActionBtn")
        self.setup_continue_btn.setFixedHeight(36)
        self.setup_continue_btn.setEnabled(False)
        self.setup_continue_btn.clicked.connect(self._setup_continue)

        btn_row.addWidget(self.setup_install_mpv_btn)
        btn_row.addWidget(self.setup_recheck_btn)
        btn_row.addStretch(1)
        btn_row.addWidget(self.setup_continue_btn)

        layout.addStretch(1)
        layout.addWidget(title)
        layout.addWidget(blurb)
        layout.addWidget(self.setup_status)
        layout.addLayout(btn_row)
        layout.addStretch(2)
        return page

    def _create_signin_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("MainCanvas")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        bar = QFrame()
        bar.setObjectName("NavBar")
        bar.setFixedHeight(52)
        bar_l = QHBoxLayout(bar)
        bar_l.setContentsMargins(16, 8, 16, 8)
        self.signin_heading = QLabel("Sign in to YouTube")
        self.signin_heading.setObjectName("SectionHeading")
        self.signin_skip_btn = QPushButton("Continue without signing in")
        self.signin_skip_btn.setObjectName("UtilPillBtn")
        self.signin_skip_btn.setFixedHeight(28)
        self.signin_skip_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.signin_skip_btn.clicked.connect(self._skip_signin_and_enter)
        self.signin_done_btn = QPushButton("Use this session")
        self.signin_done_btn.setObjectName("PrimaryActionBtn")
        self.signin_done_btn.setFixedHeight(28)
        self.signin_done_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.signin_done_btn.clicked.connect(self._finish_signin_from_browser)
        bar_l.addWidget(self.signin_heading)
        bar_l.addStretch(1)
        bar_l.addWidget(self.signin_skip_btn)
        bar_l.addWidget(self.signin_done_btn)

        self.signin_host = QWidget()
        self.signin_host_layout = QVBoxLayout(self.signin_host)
        self.signin_host.installEventFilter(self)
        self.installEventFilter(self)
        self.signin_host_layout.setContentsMargins(0, 0, 0, 0)
        self.signin_host_layout.setSpacing(0)
        self.signin_fallback = QLabel("Loading YouTube sign-in…")
        self.signin_fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.signin_fallback.setWordWrap(True)
        self.signin_fallback.setContentsMargins(24, 24, 24, 24)
        self.signin_host_layout.addWidget(self.signin_fallback)

        layout.addWidget(bar)
        layout.addWidget(self.signin_host, 1)
        return page

    def _route_startup_page(self):
        mpv = resolve_mpv_executable()
        if mpv:
            save_setup_state(mpv=mpv, setup_core=True)
        else:
            save_setup_state(setup_core=False)
            self.stack.setCurrentIndex(PAGE_SETUP)
            self._refresh_setup_status()
            return
        state = load_setup_state()
        if not has_youtube_login_info() and not state.get("signin_dismissed"):
            self.stack.setCurrentIndex(PAGE_SIGNIN)
            QTimer.singleShot(50, self._ensure_signin_browser)
            return
        self._enter_player()

    def _refresh_setup_status(self):
        mpv = resolve_mpv_executable()
        mpv_ok = bool(mpv)
        self.setup_continue_btn.setEnabled(mpv_ok)
        self.setup_install_mpv_btn.setEnabled(not mpv_ok)
        if mpv_ok:
            save_setup_state(mpv=mpv, setup_core=True)
            self.setup_status.setText("Audio engine ready. Click Continue to open YouTube Audio.")
            self._setup_continue()
        else:
            self.setup_status.setText(
                "Audio engine not found. Click Download Audio Engine or place mpv.exe inside runtime\\mpv\\."
            )

    def _install_mpv_via_winget(self):
        if self._winget_proc is not None:
            return
        self.setup_install_mpv_btn.setEnabled(False)
        self.setup_status.setText("Downloading audio engine… This can take a minute.")
        proc = QProcess(self)
        proc.setProgram("winget")
        proc.setArguments(
            [
                "install",
                "--id",
                "shinchiro.mpv",
                "--exact",
                "--accept-package-agreements",
                "--accept-source-agreements",
                "--disable-interactivity",
            ]
        )

        def on_done():
            self._winget_proc = None
            refresh_os_path()
            mpv = resolve_mpv_executable()
            if mpv:
                save_setup_state(mpv=mpv, setup_core=True)
                self.setup_status.setText("Audio engine installed.")
            else:
                self.setup_status.setText(
                    "Automatic download did not complete. Click Retry or reinstall the app folder."
                )
            self._refresh_setup_status()

        proc.finished.connect(lambda *_: on_done())
        self._winget_proc = proc
        proc.start()
        if proc.error() == QProcess.ProcessError.FailedToStart:
            self._winget_proc = None
            self.setup_status.setText("Windows App Installer is unavailable. Reinstall the app folder to restore mpv.exe.")
            self.setup_install_mpv_btn.setEnabled(True)

    def _setup_continue(self):
        if resolve_mpv_executable() is None:
            self._refresh_setup_status()
            return
        state = load_setup_state()
        if has_youtube_login_info() or state.get("signin_dismissed"):
            self._enter_player()
            return
        self.stack.setCurrentIndex(PAGE_SIGNIN)
        self._ensure_signin_browser()

    def _skip_signin_and_enter(self):
        save_setup_state(signin_dismissed=True)
        self._enter_player()

    def _find_system_signin_browser(self) -> str | None:
        candidates = [
            os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
            shutil.which("msedge.exe"),
            os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
            shutil.which("chrome.exe"),
        ]
        for cand in candidates:
            if cand and os.path.isfile(cand):
                return cand
        return None

    def _enum_top_browser_hwnds(self) -> set[int]:
        found: set[int] = set()
        if os.name != "nt":
            return found
        user32 = ctypes.windll.user32
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def cb(hwnd, _lparam):
            if user32.IsWindowVisible(hwnd) and not user32.GetWindow(hwnd, 4):
                cls_buf = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(hwnd, cls_buf, 64)
                if cls_buf.value == "Chrome_WidgetWin_1":
                    found.add(int(hwnd))
            return True

        user32.EnumWindows(WNDENUMPROC(cb), 0)
        return found

    def _sync_embedded_signin_bounds(self):
        hwnd = self._signin_edge_hwnd
        if os.name != "nt" or not hwnd:
            return
        try:
            user32 = ctypes.windll.user32
            if not user32.IsWindow(hwnd):
                self._signin_edge_hwnd = None
                return
            if self.isMinimized() or not self.isVisible() or not self.signin_host.isVisible():
                user32.ShowWindow(hwnd, 0)
                return
            user32.ShowWindow(hwnd, 8)
            host_hwnd = int(self.signin_host.winId())
            rect = wintypes.RECT()
            if user32.GetWindowRect(host_hwnd, ctypes.byref(rect)):
                w_px = max(200, rect.right - rect.left)
                h_px = max(200, rect.bottom - rect.top)
                user32.SetWindowPos(hwnd, 0, rect.left, rect.top, w_px, h_px, 0x0004 | 0x0010)
        except Exception:
            pass

    def _embed_signin_hwnd(self, hwnd: int):
        if os.name != "nt" or not hwnd:
            return
        try:
            user32 = ctypes.windll.user32
            main_hwnd = int(self.winId())
            GWLP_HWNDPARENT = -8
            set_ptr = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
            set_ptr.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
            set_ptr.restype = ctypes.c_void_p
            set_ptr(hwnd, GWLP_HWNDPARENT, ctypes.c_void_p(main_hwnd))

            self._signin_edge_hwnd = hwnd
            self.signin_fallback.hide()
            self._sync_embedded_signin_bounds()
            user32.SetForegroundWindow(hwnd)
        except Exception:
            pass

    def _cdp_get_all_cookies(self, ws_url: str) -> list[dict]:
        from urllib.parse import urlsplit
        import base64
        import socket
        import struct

        parts = urlsplit(ws_url)
        host = parts.hostname or "127.0.0.1"
        port = parts.port or 80
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")

        with socket.create_connection((host, port), timeout=1.8) as sock:
            sock.settimeout(1.8)
            sock.sendall(req)
            hdr = b""
            while b"\r\n\r\n" not in hdr:
                chunk = sock.recv(1024)
                if not chunk:
                    return []
                hdr += chunk
            if b" 101 " not in hdr.split(b"\r\n", 1)[0]:
                return []

            payload = json.dumps({"id": 1, "method": "Network.getAllCookies"}).encode("utf-8")
            mask = os.urandom(4)
            masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            n = len(payload)
            if n < 126:
                frame_hdr = struct.pack("!BB", 0x81, 0x80 | n)
            elif n < 65536:
                frame_hdr = struct.pack("!BBH", 0x81, 0x80 | 126, n)
            else:
                frame_hdr = struct.pack("!BBQ", 0x81, 0x80 | 127, n)
            sock.sendall(frame_hdr + mask + masked)

            def recv_exact(cnt: int) -> bytes:
                buf = bytearray()
                while len(buf) < cnt:
                    c = sock.recv(cnt - len(buf))
                    if not c:
                        raise EOFError()
                    buf.extend(c)
                return bytes(buf)

            _b1, b2 = struct.unpack("!BB", recv_exact(2))
            length = b2 & 0x7F
            if length == 126:
                (length,) = struct.unpack("!H", recv_exact(2))
            elif length == 127:
                (length,) = struct.unpack("!Q", recv_exact(8))
            if b2 & 0x80:
                rmask = recv_exact(4)
                raw = bytes(b ^ rmask[i % 4] for i, b in enumerate(recv_exact(length)))
            else:
                raw = recv_exact(length)

            data = json.loads(raw.decode("utf-8", errors="replace"))
            return ((data.get("result") or {}).get("cookies")) or []

    def _fetch_cdp_cookies_and_url(self, port: int | None) -> tuple[list[dict], str]:
        if not port:
            return [], ""
        try:
            from urllib.request import urlopen

            with urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.2) as resp:
                targets = json.loads(resp.read().decode("utf-8", errors="replace"))
            if not isinstance(targets, list):
                return [], ""
            page_target = next((t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")), None)
            if not page_target:
                return [], ""
            ws_url = page_target["webSocketDebuggerUrl"]
            cur_url = str(page_target.get("url") or "")
            raw_cookies = self._cdp_get_all_cookies(ws_url)
            records = []
            for c in raw_cookies:
                name = str(c.get("name") or "").strip()
                val = str(c.get("value") or "")
                dom = str(c.get("domain") or ".youtube.com").strip()
                path = str(c.get("path") or "/").strip() or "/"
                exp_raw = c.get("expires")
                exp = int(exp_raw) if isinstance(exp_raw, (int, float)) and exp_raw > 0 else None
                if name and dom:
                    records.append(
                        {
                            "name": name,
                            "value": val,
                            "domain": dom,
                            "path": path,
                            "expires": exp,
                            "secure": bool(c.get("secure", True)),
                            "http_only": bool(c.get("httpOnly", False)),
                        }
                    )
            return records, cur_url
        except Exception:
            return [], ""

    def _dispose_signin_browser(self):
        self._signin_poll_gen += 1
        proc = self._signin_proc
        self._signin_proc = None
        self._signin_cdp_port = None
        self._signin_edge_hwnd = None
        if proc is not None:
            self._terminate_proc_tree(proc)
        if os.name == "nt":
            try:
                subprocess.run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-Command",
                        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*YouTubeAudioV3*edge_signin_profile*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }",
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=3,
                )
            except Exception:
                pass
        self.signin_fallback.show()

    def _ensure_signin_browser(self):
        import socket

        self._dispose_signin_browser()
        self._signin_completing = False
        self._signin_cookie_map.clear()

        browser_exe = self._find_system_signin_browser()
        if not browser_exe:
            self.signin_fallback.setText(
                "Microsoft Edge or Chrome was not found on this PC.\n"
                "Click Continue without signing in to listen right away."
            )
            return

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            cdp_port = s.getsockname()[1]

        edge_profile_dir = os.path.join(DATA_DIR, "edge_signin_profile")
        os.makedirs(edge_profile_dir, exist_ok=True)
        before_hwnds = self._enum_top_browser_hwnds()

        cmd = [
            browser_exe,
            f"--user-data-dir={edge_profile_dir}",
            f"--remote-debugging-port={cdp_port}",
            "--remote-allow-origins=*",
            f"--app={SIGNIN_URL}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-features=msEdgeSidebarV2,EdgeWorkspaces",
            "--window-size=740,640",
        ]
        try:
            proc = subprocess.Popen(cmd, cwd=DATA_DIR)
        except Exception as exc:
            self.signin_fallback.setText(
                f"Could not start sign-in browser ({str(exc)[:60]}).\n"
                "Click Continue without signing in to listen right away."
            )
            return

        _assign_proc_to_kill_job(proc)
        self._signin_proc = proc
        self._signin_cdp_port = cdp_port
        self._signin_poll_gen += 1
        gen = self._signin_poll_gen

        self.signin_heading.setText("Sign in to YouTube")
        self.signin_fallback.setText("Loading Google sign-in inside window...")
        self.signin_fallback.show()

        def watch_embed_and_cookies():
            embedded = False
            deadline = time.monotonic() + 10.0
            while gen == self._signin_poll_gen and not embedded and time.monotonic() < deadline:
                after_hwnds = self._enum_top_browser_hwnds()
                new_hwnds = list(after_hwnds - before_hwnds)
                if new_hwnds:
                    chosen = new_hwnds[0]
                    if os.name == "nt":
                        pid_out = wintypes.DWORD(0)
                        for h in new_hwnds:
                            ctypes.windll.user32.GetWindowThreadProcessId(h, ctypes.byref(pid_out))
                            if pid_out.value == proc.pid:
                                chosen = h
                                break
                    embedded = True
                    self._run_on_ui(lambda h=chosen: self._embed_signin_hwnd(h) if gen == self._signin_poll_gen else None)
                    break
                time.sleep(0.08)

            while gen == self._signin_poll_gen and not self._quitting:
                records, cur_url = self._fetch_cdp_cookies_and_url(cdp_port)
                if records:
                    for rec in records:
                        self._signin_cookie_map[(rec["domain"], rec["path"], rec["name"])] = rec
                    merged = list(self._signin_cookie_map.values())
                    if (
                        not self._signin_completing
                        and _records_have_full_youtube_auth(merged)
                        and ("youtube.com" in cur_url and "accounts.google.com" not in cur_url)
                    ):
                        self._signin_completing = True
                        self._run_on_ui(
                            lambda: self.signin_heading.setText("Signed in. Saving session...")
                            if gen == self._signin_poll_gen
                            else None
                        )
                        time.sleep(0.6)
                        final_records, _ = self._fetch_cdp_cookies_and_url(cdp_port)
                        for rec in final_records:
                            self._signin_cookie_map[(rec["domain"], rec["path"], rec["name"])] = rec
                        write_cookies_to_disk(list(self._signin_cookie_map.values()))
                        self._run_on_ui(
                            lambda: self._finish_signin_from_browser()
                            if gen == self._signin_poll_gen
                            else None
                        )
                        return
                time.sleep(0.75)

        threading.Thread(target=watch_embed_and_cookies, daemon=True).start()

    def _finish_signin_from_browser(self):
        if self._signin_cdp_port:
            latest_records, _ = self._fetch_cdp_cookies_and_url(self._signin_cdp_port)
            for rec in latest_records:
                self._signin_cookie_map[(rec["domain"], rec["path"], rec["name"])] = rec
        records = list(self._signin_cookie_map.values())
        if records:
            write_cookies_to_disk(records)
        reload_persistent_session_cookies()
        _YTCFG_CACHE.clear()
        self._signin_in_progress = False
        if has_youtube_login_info():
            save_setup_state(signin_dismissed=False)
            self._enter_player(refresh_feed=True)
        else:
            self._signin_completing = False
            self.signin_heading.setText("Finish Google sign-in, then click Use this session")

    def _enter_player(self, refresh_feed: bool = False):
        self._signin_in_progress = False
        self._signin_completing = False
        reload_persistent_session_cookies()
        self.stack.setCurrentIndex(PAGE_PLAYER)
        self._update_signin_btn_style()
        QTimer.singleShot(150, self._dispose_signin_browser)
        if not self._player_started or refresh_feed:
            self._player_started = True
            self.load_home_feed(force_refresh=True)

    def _build_ui(self):
        self.stack = QStackedWidget(self)
        self.stack.setObjectName("AppStack")
        self.setCentralWidget(self.stack)

        setup_page = self._create_setup_page()
        signin_page = self._create_signin_page()
        central = QWidget()
        central.setObjectName("MainCanvas")
        self.player_page = central
        self.stack.addWidget(setup_page)
        self.stack.addWidget(signin_page)
        self.stack.addWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 1. Top Header & Search Zone (Fixed 60px)
        self.header_bar = QFrame(central)
        self.header_bar.setObjectName("HeaderBar")
        self.header_bar.setFixedHeight(60)
        header_layout = QHBoxLayout(self.header_bar)
        header_layout.setContentsMargins(20, 12, 20, 12)
        header_layout.setSpacing(8)

        # Pill Search Container (36px height, radius 18px)
        self.search_box = QFrame(self.header_bar)
        self.search_box.setObjectName("SearchBox")
        self.search_box.setFixedHeight(36)
        search_box_layout = QHBoxLayout(self.search_box)
        search_box_layout.setContentsMargins(14, 0, 8, 0)
        search_box_layout.setSpacing(4)

        self.search_input = QLineEdit(self.search_box)
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText("Search YouTube or paste video / Mix URL...")
        self.search_input.setFrame(False)
        self.search_input.textChanged.connect(self._update_clear_search_btn)
        self.search_input.returnPressed.connect(lambda: self.on_search_or_play(force_play_url=False))
        self.search_input.installEventFilter(self)

        self.clear_search_btn = QPushButton("✕", self.search_box)
        self.clear_search_btn.setObjectName("ClearSearchBtn")
        self.clear_search_btn.setFixedSize(22, 22)
        self.clear_search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_search_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.clear_search_btn.setVisible(False)
        self.clear_search_btn.clicked.connect(self.clear_search_bar)

        search_box_layout.addWidget(self.search_input, 1)
        search_box_layout.addWidget(self.clear_search_btn, 0)

        self.search_btn = QPushButton("Search", self.header_bar)
        self.search_btn.setObjectName("PrimaryActionBtn")
        self.search_btn.setFixedHeight(34)
        self.search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.search_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.search_btn.clicked.connect(lambda: self.on_search_or_play(force_play_url=False))


        header_layout.addWidget(self.search_box, 1)
        header_layout.addWidget(self.search_btn, 0)
        root_layout.addWidget(self.header_bar)

        # 2. Navigation & View Control Row (Fixed 42px)
        self.nav_bar = QFrame(central)
        self.nav_bar.setObjectName("NavBar")
        self.nav_bar.setFixedHeight(42)
        nav_layout = QHBoxLayout(self.nav_bar)
        nav_layout.setContentsMargins(20, 4, 20, 6)
        nav_layout.setSpacing(6)

        self.tab_home_btn = QPushButton("Home", self.nav_bar)
        self.tab_results_btn = QPushButton("Results", self.nav_bar)
        self.tab_results_btn.setVisible(False)
        self.tab_queue_btn = QPushButton("Up Next", self.nav_bar)
        for btn in (self.tab_home_btn, self.tab_results_btn, self.tab_queue_btn):
            btn.setObjectName("NavTabBtn")
            btn.setFixedHeight(28)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.tab_home_btn.clicked.connect(lambda: self.load_home_feed(force_refresh=(self.list_mode == "home")))
        self.tab_results_btn.clicked.connect(self.show_search_results_view)
        self.tab_queue_btn.clicked.connect(self.show_mix_queue_view)

        self.signin_btn = QPushButton("Sign in", self.nav_bar)
        self.signin_btn.setObjectName("UtilPillBtn")
        self.signin_btn.setFixedHeight(26)
        self.signin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.signin_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.signin_btn.clicked.connect(self.open_builtin_signin)

        self.update_btn = QPushButton("Update yt-dlp", self.nav_bar)
        self.update_btn.setObjectName("UtilPillBtn")
        self.update_btn.setFixedHeight(26)
        self.update_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.update_btn.clicked.connect(self.update_ytdlp)

        nav_layout.addWidget(self.tab_home_btn)
        nav_layout.addWidget(self.tab_results_btn)
        nav_layout.addWidget(self.tab_queue_btn)
        nav_layout.addStretch(1)
        nav_layout.addWidget(self.signin_btn)
        nav_layout.addWidget(self.update_btn)
        root_layout.addWidget(self.nav_bar)

        # 3. Primary Track List Viewport (Fluid Remaining Height, 20px side margins)
        list_wrapper = QWidget(central)
        list_wrapper_layout = QVBoxLayout(list_wrapper)
        list_wrapper_layout.setContentsMargins(20, 4, 20, 12)
        list_wrapper_layout.setSpacing(6)

        feed_header_row = QHBoxLayout()
        feed_header_row.setContentsMargins(0, 0, 0, 0)
        feed_header_row.setSpacing(8)
        self.view_heading_label = QLabel("Home Feed", list_wrapper)
        self.view_heading_label.setObjectName("SectionHeading")
        self.refresh_feed_btn = VectorIconButton("refresh", size=30, tooltip="Refresh Home Feed", parent=list_wrapper)
        self.refresh_feed_btn.clicked.connect(lambda: self.load_home_feed(force_refresh=True))
        feed_header_row.addWidget(self.view_heading_label)
        feed_header_row.addStretch(1)
        feed_header_row.addWidget(self.refresh_feed_btn)
        list_wrapper_layout.addLayout(feed_header_row)

        self.scroll_area = QScrollArea(list_wrapper)
        self.scroll_area.setObjectName("TrackScrollArea")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.list_container = QWidget()
        self.list_container.setObjectName("TrackListContainer")
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 0, 0, 8)
        self.list_layout.setSpacing(2)
        self.list_layout.addStretch(1)
        self.scroll_area.setWidget(self.list_container)

        list_wrapper_layout.addWidget(self.scroll_area, 1)
        root_layout.addWidget(list_wrapper, 1)

        # 4. Elevated Bottom Player Dock (Fixed 92px, #24282A, hidden until playback starts)
        self.player_dock = QFrame(central)
        self.player_dock.setObjectName("PlayerDock")
        self.player_dock.setFixedHeight(self._dock_base_height)
        self.player_dock.setVisible(False)

        dock_outer = QVBoxLayout(self.player_dock)
        dock_outer.setContentsMargins(20, 10, 20, 10)
        dock_outer.setSpacing(6)

        # Top row inside dock: Left Metadata + Center Controls + Right Volume/YT
        dock_top = QGridLayout()
        dock_top.setContentsMargins(0, 0, 0, 0)
        dock_top.setSpacing(9)
        dock_top.setColumnStretch(0, 1)
        dock_top.setColumnStretch(2, 1)
        self._dock_top_layout = dock_top

        # Left Cluster: 56x56px rounded artwork + Track Title + Channel/Mix + Status
        left_cluster = QWidget(self.player_dock)
        self._left_cluster = left_cluster
        left_layout = QHBoxLayout(left_cluster)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)

        self.dock_art = ArtworkWidget(56, 56, radius=8, parent=left_cluster)
        left_layout.addWidget(self.dock_art, 0)

        meta_col = QVBoxLayout()
        meta_col.setContentsMargins(0, 1, 0, 1)
        meta_col.setSpacing(2)

        self.title_label = MarqueeLabel("Ready to stream", left_cluster)
        self.title_label.setObjectName("DockTrackTitle")
        self.title_label.setMinimumWidth(80)

        self.meta_label = MarqueeLabel("Audio-only mode", left_cluster)
        self.meta_label.setObjectName("DockTrackMeta")

        self.status_label = QLabel("Idle", left_cluster)
        self.status_label.setObjectName("DockStatusText")

        meta_col.addWidget(self.title_label)
        meta_col.addWidget(self.meta_label)
        meta_col.addWidget(self.status_label)
        left_layout.addLayout(meta_col, 1)

        # Center Cluster: Prev, 38x38px Sage Play/Pause, Next, Repeat
        center_cluster = QWidget(self.player_dock)
        center_layout = QHBoxLayout(center_cluster)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(10)

        self.prev_btn = VectorIconButton("prev", size=32, tooltip="Previous Track", parent=center_cluster)
        self.pause_btn = VectorIconButton("play", size=38, circle_accent=True, tooltip="Play / Pause", parent=center_cluster)
        self.next_btn = VectorIconButton("next", size=32, tooltip="Next Track", parent=center_cluster)
        self.stop_btn = VectorIconButton("stop", size=30, tooltip="Stop Playback", parent=center_cluster)
        self.repeat_btn = VectorIconButton(
            "repeat", size=30, active_circle=True, tooltip="Toggle Repeat Track", parent=center_cluster
        )
        self.subtitle_btn = VectorIconButton(
            "cc", size=30, active_circle=True, tooltip="Show subtitles", parent=center_cluster
        )

        self.prev_btn.clicked.connect(self.prev_track)
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.next_btn.clicked.connect(self.skip_track)
        self.stop_btn.clicked.connect(self.stop_playback)
        self.repeat_btn.clicked.connect(self.toggle_repeat)
        self.subtitle_btn.clicked.connect(self.toggle_subtitles)
        self.subtitle_btn.setVisible(False)
        subtitle_btn_policy = self.subtitle_btn.sizePolicy()
        subtitle_btn_policy.setRetainSizeWhenHidden(True)
        self.subtitle_btn.setSizePolicy(subtitle_btn_policy)
        self._center_playback_cluster = center_cluster

        center_layout.addWidget(self.prev_btn)
        center_layout.addWidget(self.pause_btn)
        center_layout.addWidget(self.next_btn)
        center_layout.addWidget(self.stop_btn)
        center_layout.addWidget(self.repeat_btn)
        center_layout.addWidget(self.subtitle_btn)
        center_size = center_layout.sizeHint()
        center_cluster.setFixedSize(center_size)
        center_anchor = QWidget(self.player_dock)
        center_anchor.setFixedSize(center_size)
        center_anchor.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._center_playback_anchor = center_anchor

        # Right Cluster: Volume Icon + 80px Slider + Open in YouTube Button
        right_cluster = QWidget(self.player_dock)
        right_layout = QHBoxLayout(right_cluster)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)

        self.vol_icon = VectorIconButton("volume", size=26, tooltip="Volume", parent=right_cluster)
        self.vol_icon.setEnabled(False)
        self.vol_slider = VolumeSliderWidget(initial=self.volume, parent=right_cluster)
        self.vol_slider.volume_changed.connect(self.set_volume)

        self.open_yt_btn = VectorIconButton("external", size=28, tooltip="Open in Browser", parent=right_cluster)
        self.open_yt_btn.setEnabled(False)
        self.open_yt_btn.clicked.connect(self.open_current_in_browser)

        right_layout.addWidget(self.vol_icon)
        right_layout.addWidget(self.vol_slider)
        right_layout.addWidget(self.open_yt_btn)

        dock_top.addWidget(left_cluster, 0, 0, Qt.AlignmentFlag.AlignVCenter)
        dock_top.addWidget(center_anchor, 0, 1, Qt.AlignmentFlag.AlignCenter)
        dock_top.addWidget(
            right_cluster,
            0,
            2,
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
        )

        self.subtitle_row_widget = QWidget(self.player_dock)
        self.subtitle_row_widget.setObjectName("DockSubtitleBay")
        subtitle_row = QHBoxLayout(self.subtitle_row_widget)
        subtitle_row.setContentsMargins(12, 2, 12, 2)
        subtitle_row.setSpacing(0)
        self.subtitle_label = MarqueeLabel(
            "",
            self.subtitle_row_widget,
            scroll_step=3.0,
            scroll_gap=36,
            scroll_interval_ms=20,
            scroll_delay_ticks=5,
        )
        self._subtitle_base_font = QFont("Segoe UI")
        self._subtitle_base_font.setPixelSize(self._subtitle_base_font_size)
        self._subtitle_base_font.setWeight(QFont.Weight.Medium)
        self.subtitle_label.setFont(QFont(self._subtitle_base_font))
        self.subtitle_label.setObjectName("DockSubtitleText")
        self.subtitle_label.setMinimumHeight(28)
        self.subtitle_label.setMaximumHeight(40)
        self.subtitle_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setWordWrap(False)
        self.subtitle_label.set_scrolling_enabled(False)
        self.subtitle_label.setToolTip("Current subtitle")
        self._subtitle_opacity_effect = QGraphicsOpacityEffect(self.subtitle_label)
        self._subtitle_opacity_effect.setOpacity(1.0)
        self.subtitle_label.setGraphicsEffect(self._subtitle_opacity_effect)
        self.subtitle_settings_btn = VectorIconButton(
            "settings",
            size=26,
            tooltip="Subtitle settings",
            parent=self.subtitle_row_widget,
        )
        self.subtitle_settings_btn.clicked.connect(self.open_subtitle_settings)
        self.subtitle_settings_btn.setVisible(False)
        settings_policy = self.subtitle_settings_btn.sizePolicy()
        settings_policy.setRetainSizeWhenHidden(True)
        self.subtitle_settings_btn.setSizePolicy(settings_policy)
        subtitle_row.addSpacing(32)
        subtitle_row.addWidget(self.subtitle_label, 1)
        subtitle_row.addSpacing(6)
        subtitle_row.addWidget(self.subtitle_settings_btn, 0, Qt.AlignmentFlag.AlignRight)
        self.subtitle_row_widget.setVisible(False)

        # Bottom Scrubber Row inside Dock: Live Indicator + Elapsed + SeekBar + Duration
        scrubber_row = QHBoxLayout()
        scrubber_row.setContentsMargins(0, 0, 0, 0)
        scrubber_row.setSpacing(8)

        scrubber_left = QWidget(self.player_dock)
        scrubber_left.setFixedWidth(110)
        scrubber_left_layout = QHBoxLayout(scrubber_left)
        scrubber_left_layout.setContentsMargins(0, 0, 0, 0)
        scrubber_left_layout.setSpacing(8)

        self.live_indicator = LiveIndicatorWidget(scrubber_left)
        self.live_indicator.clicked.connect(self._jump_to_live)

        self.elapsed_label = QLabel("0:00", scrubber_left)
        self.elapsed_label.setObjectName("TimestampText")
        self.elapsed_label.setFixedWidth(48)
        self.elapsed_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        _sp_elapsed = self.elapsed_label.sizePolicy()
        _sp_elapsed.setRetainSizeWhenHidden(True)
        self.elapsed_label.setSizePolicy(_sp_elapsed)

        scrubber_left_layout.addWidget(self.live_indicator)
        scrubber_left_layout.addWidget(self.elapsed_label)

        self.seek_slider = SeekBarWidget(self.player_dock)
        self.seek_slider.seek_pressed.connect(self._on_seek_press)
        self.seek_slider.seek_moved.connect(self._on_seek_drag)
        self.seek_slider.seek_released.connect(self._on_seek_release)

        scrubber_right = QWidget(self.player_dock)
        scrubber_right.setFixedWidth(110)
        scrubber_right_layout = QHBoxLayout(scrubber_right)
        scrubber_right_layout.setContentsMargins(0, 0, 0, 0)
        scrubber_right_layout.setSpacing(0)
        scrubber_right_layout.addStretch(1)

        self.duration_label = QLabel("0:00", scrubber_right)
        self.duration_label.setObjectName("TimestampText")
        self.duration_label.setFixedWidth(54)
        self.duration_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        scrubber_right_layout.addWidget(self.duration_label)

        scrubber_row.addWidget(scrubber_left, 0, Qt.AlignmentFlag.AlignVCenter)
        scrubber_row.addWidget(self.seek_slider, 1, Qt.AlignmentFlag.AlignVCenter)
        scrubber_row.addWidget(scrubber_right, 0, Qt.AlignmentFlag.AlignVCenter)

        dock_outer.addLayout(dock_top)
        dock_outer.addWidget(self.subtitle_row_widget)
        dock_outer.addLayout(scrubber_row)
        root_layout.addWidget(self.player_dock)

        self._update_tab_styles()
        QTimer.singleShot(0, self._center_playback_controls)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if getattr(self, "subtitle_cues", None):
            QTimer.singleShot(0, self._refit_subtitle_layout)
        if hasattr(self, "_center_playback_cluster"):
            QTimer.singleShot(0, self._center_playback_controls)

    def _center_playback_controls(self):
        if (
            not hasattr(self, "_center_playback_cluster")
            or not self.player_dock.isVisible()
            or self.player_dock.width() < 200
        ):
            return
        dock = self.player_dock
        cluster = self._center_playback_cluster
        anchor = self._center_playback_anchor
        left_cluster = self._left_cluster
        right_cluster = self.open_yt_btn.parentWidget()
        target_left = round(
            dock.width() / 2
            - self.pause_btn.mapTo(
                cluster,
                QPoint(self.pause_btn.width() // 2, self.pause_btn.height() // 2),
            ).x()
        )
        target_right = target_left + cluster.width()
        margins = dock.layout().contentsMargins()
        needed_gap = self._dock_top_layout.spacing()
        desired_left_width = min(
            287,
            max(
                left_cluster.minimumSizeHint().width(),
                target_left - margins.left() - needed_gap,
            ),
        )
        right_fixed_width = (
            self.vol_icon.width()
            + self.open_yt_btn.width()
            + right_cluster.layout().spacing() * 2
        )
        volume_width = max(
            40,
            min(
                80,
                dock.width()
                - margins.right()
                - target_right
                - needed_gap
                - right_fixed_width,
            ),
        )
        layout_changed = False
        if left_cluster.minimumWidth() != desired_left_width:
            left_cluster.setMinimumWidth(desired_left_width)
            layout_changed = True
        if self.vol_slider.width() != volume_width:
            self.vol_slider.setFixedSize(volume_width, 18)
            layout_changed = True
        if layout_changed:
            self._dock_top_layout.activate()
            dock.layout().activate()
            right_cluster.layout().activate()
            target_left = round(
                dock.width() / 2
                - self.pause_btn.mapTo(
                    cluster,
                    QPoint(self.pause_btn.width() // 2, self.pause_btn.height() // 2),
                ).x()
            )
        cluster.setGeometry(target_left, anchor.y(), cluster.width(), anchor.height())
        cluster.show()
        cluster.raise_()

    def eventFilter(self, obj, event):
        search_input = getattr(self, "search_input", None)
        if search_input is not None and obj is search_input and event.type() == QEvent.Type.FocusIn:
            self.search_box.setProperty("focused", True)
            self.search_box.style().unpolish(self.search_box)
            self.search_box.style().polish(self.search_box)
        elif search_input is not None and obj is search_input and event.type() == QEvent.Type.FocusOut:
            self.search_box.setProperty("focused", False)
            self.search_box.style().unpolish(self.search_box)
            self.search_box.style().polish(self.search_box)
        elif (obj is self and event.type() in (QEvent.Type.Move, QEvent.Type.Resize, QEvent.Type.WindowStateChange)) or (getattr(self, "signin_host", None) is not None and obj is self.signin_host and event.type() in (QEvent.Type.Resize, QEvent.Type.Show, QEvent.Type.Hide)):
            self._sync_embedded_signin_bounds()
        return super().eventFilter(obj, event)

    def _show_player_dock(self):
        if getattr(self, "_hide_dock_when_stopped", False):
            return
        if self.player_dock.parentWidget() is None and getattr(self, "_dock_layout", None) is not None:
            self._dock_layout.addWidget(self.player_dock)
        self.player_dock.setFixedHeight(
            self._dock_subtitle_height if self.subtitle_enabled else self._dock_base_height
        )
        self._dock_visible = True
        if hasattr(self, "_orig_dock_set_visible"):
            self._orig_dock_set_visible(True)
        else:
            self.player_dock.setVisible(True)
        QTimer.singleShot(0, self._center_playback_controls)

    # ---------------- Theme Styling & Smooth Ambient Transition ----------------
    def _apply_theme_colors(self, theme: dict[str, str]):
        self._theme = dict(theme)
        self._sync_titlebar_once(theme["bg"])
        fg_accent = "#FFFFFF" if QColor(theme["accent"]).lightness() < 150 else theme["accent"]

        qss = f"""
        QWidget#MainCanvas {{
            background-color: {theme['bg']};
            color: {TOKEN_TEXT_PRIMARY};
            font-family: "{UI_FONT_FAMILY}", "Segoe UI", sans-serif;
        }}
        QFrame#HeaderBar, QFrame#NavBar {{
            background-color: transparent;
            border: none;
        }}
        QFrame#SearchBox {{
            background-color: {TOKEN_BG_TERTIARY};
            border: 1px solid {TOKEN_BORDER_FOCUS};
            border-radius: 18px;
        }}
        QFrame#SearchBox[focused="true"] {{
            border: 1px solid {theme['accent']};
        }}
        QLineEdit#SearchInput {{
            background-color: transparent;
            color: {TOKEN_TEXT_PRIMARY};
            font-size: 13px;
            selection-background-color: {TOKEN_BORDER_FOCUS};
            selection-color: #FFFFFF;
        }}
        QPushButton#ClearSearchBtn {{
            background-color: transparent;
            color: {TOKEN_TEXT_MUTED};
            border: none;
            border-radius: 11px;
            font-size: 11px;
            font-weight: 600;
        }}
        QPushButton#ClearSearchBtn:hover {{
            background-color: {TOKEN_ROW_PRESSED};
            color: {TOKEN_TEXT_PRIMARY};
        }}
        QPushButton#PrimaryActionBtn {{
            background-color: {theme['accent']};
            color: #FFFFFF;
            border: 1px solid {TOKEN_BORDER_FOCUS};
            border-radius: 17px;
            padding: 0 16px;
            font-size: 13px;
            font-weight: 600;
        }}
        QPushButton#PrimaryActionBtn:hover {{
            background-color: {theme['accent_hover']};
        }}
        QPushButton#PrimaryActionBtn:pressed {{
            background-color: {theme['accent_active']};
        }}
        QPushButton#SecondaryActionBtn {{
            background-color: {TOKEN_BG_TERTIARY};
            color: {TOKEN_TEXT_PRIMARY};
            border: 1px solid {TOKEN_BORDER_SUBTLE};
            border-radius: 17px;
            padding: 0 14px;
            font-size: 13px;
            font-weight: 500;
        }}
        QPushButton#SecondaryActionBtn:hover {{
            background-color: {TOKEN_ROW_HOVER};
            border-color: {TOKEN_BORDER_FOCUS};
        }}
        QPushButton#NavTabBtn {{
            background-color: {TOKEN_BG_TERTIARY};
            color: {TOKEN_TEXT_SECONDARY};
            border: 1px solid transparent;
            border-radius: 14px;
            padding: 0 14px;
            font-size: 12px;
            font-weight: 600;
        }}
        QPushButton#NavTabBtn:hover {{
            background-color: {TOKEN_ROW_HOVER};
            color: {TOKEN_TEXT_PRIMARY};
        }}
        QPushButton#NavTabBtn[active="true"] {{
            background-color: {theme['accent']};
            color: #FFFFFF;
            border: 1px solid {TOKEN_BORDER_FOCUS};
        }}
        QPushButton#UtilPillBtn {{
            background-color: transparent;
            color: {TOKEN_TEXT_SECONDARY};
            border: 1px solid {TOKEN_BORDER_SUBTLE};
            border-radius: 13px;
            padding: 0 11px;
            font-size: 11px;
            font-weight: 500;
        }}
        QPushButton#UtilPillBtn:hover {{
            background-color: {TOKEN_BG_TERTIARY};
            color: {TOKEN_TEXT_PRIMARY};
        }}
        QPushButton#UtilPillBtn[authed="true"] {{
            background-color: {TOKEN_ACCENT_SUBTLE};
            color: {fg_accent};
            border-color: {TOKEN_BORDER_FOCUS};
        }}
        QPushButton#UtilPillBtn[expired="true"] {{
            background-color: rgba(212, 163, 89, 0.16);
            color: {TOKEN_STATUS_WARNING};
            border-color: {TOKEN_STATUS_WARNING};
        }}
        QLabel#SectionHeading {{
            color: {TOKEN_TEXT_PRIMARY};
            font-size: 16px;
            font-weight: 600;
            padding-left: 2px;
        }}
        QScrollArea#TrackScrollArea, QWidget#TrackListContainer {{
            background-color: transparent;
            border: none;
        }}
        QScrollBar:vertical {{
            background: #141416;
            width: 8px;
            margin: 2px 0 2px 0;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical {{
            background: #48484A;
            min-height: 28px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: #636366;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
            background: none;
        }}
        QFrame#PlayerDock {{
            background-color: {theme['dock']};
            border-top: 1px solid {TOKEN_BORDER_FOCUS};
        }}
        QLabel#DockTrackTitle {{
            color: {TOKEN_TEXT_PRIMARY};
            font-size: 14px;
            font-weight: 600;
        }}
        QLabel#DockTrackMeta {{
            color: {TOKEN_TEXT_SECONDARY};
            font-size: 12px;
            font-weight: 400;
        }}
        QLabel#DockStatusText {{
            color: {fg_accent};
            font-size: 11px;
            font-weight: 500;
        }}
        QWidget#DockSubtitleBay {{
            background-color: transparent;
            border: none;
        }}
        QLabel#DockSubtitleText {{
            color: #f5f5f7;
            letter-spacing: -0.224px;
        }}
        QLabel#TimestampText {{
            color: {TOKEN_TEXT_MUTED};
            font-size: 11px;
            font-weight: 400;
        }}
        """
        self.setStyleSheet(qss)
        self.pause_btn.set_theme_colors(
            theme["accent"], theme["accent_hover"], theme["accent_active"], theme["accent_subtle"]
        )
        self.repeat_btn.set_theme_colors(
            theme["accent"], theme["accent_hover"], theme["accent_active"], theme["accent_subtle"]
        )
        self.subtitle_btn.set_theme_colors(
            theme["accent"], theme["accent_hover"], theme["accent_active"], theme["accent_subtle"]
        )
        self.subtitle_settings_btn.set_theme_colors(
            theme["accent"], theme["accent_hover"], theme["accent_active"], theme["accent_subtle"]
        )
        self.seek_slider.set_theme_colors(theme["accent"], theme["accent_hover"])
        self.vol_slider.set_theme_colors(theme["accent"], theme["accent_hover"])
        for row in self.row_widgets.values():
            row.set_theme_colors(theme["accent"], theme["row_active"])

    def _animate_theme_to(self, target_theme: dict[str, str]):
        if self._theme_anim is not None:
            self._theme_anim.stop()
            self._theme_anim = None

        start_theme = dict(self._theme)
        keys = ("bg", "surface", "dock", "row_active", "accent", "accent_hover")
        start_rgbs = {k: _hex_to_rgb(start_theme[k]) for k in keys}
        end_rgbs = {k: _hex_to_rgb(target_theme[k]) for k in keys}

        anim = QVariantAnimation(self)
        anim.setDuration(420)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        def on_step(val):
            t = float(val)
            blended = dict(target_theme)
            for k in keys:
                blended[k] = _rgb_to_hex(_blend_rgb(start_rgbs[k], end_rgbs[k], t))
            self._apply_theme_colors(blended)

        anim.valueChanged.connect(on_step)
        self._theme_anim = anim
        anim.start()

    def _update_tab_styles(self):
        if hasattr(self, "refresh_feed_btn"):
            self.refresh_feed_btn.setVisible(self.list_mode == "home")
        if hasattr(self, "tab_results_btn"):
            self.tab_results_btn.setVisible(bool(self.search_results) or self.list_mode == "search")
        mapping = {
            "home": self.tab_home_btn,
            "search": self.tab_results_btn,
            "queue": self.tab_queue_btn,
        }
        for mode, btn in mapping.items():
            btn.setProperty("active", self.list_mode == mode)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _update_signin_btn_style(self):
        expired = is_session_expired()
        authed = has_youtube_login_info()
        if expired:
            self.signin_btn.setText("Session expired - Sign in")
            self.signin_btn.setProperty("authed", False)
            self.signin_btn.setProperty("expired", True)
        elif authed:
            self.signin_btn.setText("Signed in ✓")
            self.signin_btn.setProperty("authed", True)
            self.signin_btn.setProperty("expired", False)
        else:
            self.signin_btn.setText("Sign in")
            self.signin_btn.setProperty("authed", False)
            self.signin_btn.setProperty("expired", False)
        self.signin_btn.style().unpolish(self.signin_btn)
        self.signin_btn.style().polish(self.signin_btn)

    # ---------------- Global Media Hotkeys ----------------
    def _register_hotkeys(self):
        try:
            keyboard.add_hotkey("play/pause media", lambda: self._run_on_ui(self.toggle_pause))
            keyboard.add_hotkey("next track", lambda: self._run_on_ui(self.skip_track))
            keyboard.add_hotkey("previous track", lambda: self._run_on_ui(self.prev_track))
            keyboard.add_hotkey("stop media", lambda: self._run_on_ui(self.stop_playback))
        except Exception as e:
            print(f"[Media hotkey warning]: {e}")

    # ---------------- Built-in WebView2 YouTube Sign-In ----------------
    def open_builtin_signin(self):
        if has_youtube_login_info():
            menu = QMenu(self)
            menu.setStyleSheet(
                f"QMenu {{ background-color: {TOKEN_BG_ELEVATED}; color: {TOKEN_TEXT_PRIMARY}; "
                f"border: 1px solid {TOKEN_BORDER_FOCUS}; border-radius: 8px; padding: 4px; }}"
                f"QMenu::item {{ padding: 6px 14px; border-radius: 6px; }}"
                f"QMenu::item:selected {{ background-color: {TOKEN_ROW_HOVER}; }}"
            )
            switch_act = QAction("Switch Google Account", menu)
            signout_act = QAction("Sign Out", menu)
            switch_act.triggered.connect(lambda: self._start_signin_flow(clear_existing=True))
            signout_act.triggered.connect(self.sign_out_youtube)
            menu.addAction(switch_act)
            menu.addAction(signout_act)
            pos = self.signin_btn.mapToGlobal(QPoint(0, self.signin_btn.height() + 4))
            menu.exec(pos)
            return
        self._start_signin_flow(clear_existing=False)

    def _start_signin_flow(self, clear_existing: bool = False):
        if clear_existing:
            self._clear_webengine_and_cookies(reset_dismissed=False)
        else:
            save_setup_state(signin_dismissed=False)
        self._signin_in_progress = True
        self.signin_btn.setText("Signing in...")
        self.stack.setCurrentIndex(PAGE_SIGNIN)
        self._ensure_signin_browser()

    def _clear_webengine_and_cookies(self, reset_dismissed: bool = True):
        self._dispose_signin_browser()
        self._signin_cookie_map.clear()
        clear_persistent_session_cookies()
        if reset_dismissed:
            save_setup_state(signin_dismissed=True)
        for p_dir in (WEBENGINE_PROFILE_DIR, os.path.join(DATA_DIR, "edge_signin_profile")):
            try:
                if os.path.isdir(p_dir):
                    shutil.rmtree(p_dir, ignore_errors=True)
            except Exception:
                pass

    def sign_out_youtube(self):
        self._clear_webengine_and_cookies(reset_dismissed=True)
        self._update_signin_btn_style()
        self.load_home_feed(force_refresh=True)

    # ---------------- Feed, Search & Queue Views ----------------
    def load_home_feed(self, force_refresh: bool = False):
        self.list_mode = "home"
        self._update_tab_styles()
        self.view_heading_label.setText("Home Feed")

        if self.home_feed_items and not force_refresh and not is_session_expired():
            self._render_track_list(self.home_feed_items)
            return

        self._render_placeholder_message(
            "Loading personalized YouTube feed..." if has_authenticated_cookies() else "Loading YouTube Music..."
        )

        def worker():
            items, feed_status = fetch_youtube_home_feed_with_status(limit=36)

            def apply():
                self._update_signin_btn_style()
                if feed_status == "expired":
                    self.home_feed_items = []
                    if self.list_mode == "home":
                        self.view_heading_label.setText("Home Feed")
                        self._render_home_expired_state()
                    return
                self.home_feed_items = items
                if self.list_mode == "home":
                    if feed_status == "signed_out":
                        self.view_heading_label.setText("YouTube Music")
                    else:
                        self.view_heading_label.setText("Home Feed")
                    if items:
                        self._render_track_list(items)
                    else:
                        self._render_placeholder_message("Could not load Home Feed. Check your connection and click Refresh.")

            self._run_on_ui(apply)

        threading.Thread(target=worker, daemon=True).start()

    def _render_home_expired_state(self):
        self._clear_list_widgets()
        box = QWidget(self.list_container)
        lay = QVBoxLayout(box)
        lay.setContentsMargins(24, 48, 24, 24)
        lay.setSpacing(10)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Your YouTube session expired", box)
        title.setStyleSheet(f"color: {TOKEN_TEXT_PRIMARY}; font-size: 15px; font-weight: 600;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sub = QLabel(
            "Sign in again to restore your personalized Home Feed and mixes.",
            box,
        )
        sub.setStyleSheet(f"color: {TOKEN_TEXT_SECONDARY}; font-size: 12px;")
        sub.setWordWrap(True)
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        relogin_btn = QPushButton("Sign in again", box)
        relogin_btn.setObjectName("PrimaryActionBtn")
        relogin_btn.setFixedHeight(32)
        relogin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        relogin_btn.clicked.connect(lambda: self._start_signin_flow(clear_existing=False))

        signedout_btn = QPushButton("Browse signed out", box)
        signedout_btn.setObjectName("UtilPillBtn")
        signedout_btn.setFixedHeight(32)
        signedout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        signedout_btn.clicked.connect(self.sign_out_youtube)

        btn_row.addWidget(relogin_btn)
        btn_row.addWidget(signedout_btn)

        lay.addWidget(title)
        lay.addWidget(sub)
        lay.addSpacing(4)
        lay.addLayout(btn_row)
        self.list_layout.insertWidget(0, box)

    def show_search_results_view(self):
        if not self.search_results and self.list_mode != "search":
            self._update_tab_styles()
            return
        self.list_mode = "search"
        self._update_tab_styles()
        self.view_heading_label.setText("Search Results")
        if self.search_results:
            self._render_track_list(self.search_results)
        else:
            self._render_placeholder_message("Search for a song or artist above to see results.")

    def show_mix_queue_view(self):
        self.list_mode = "queue"
        self._update_tab_styles()
        heading = (self.mix_title or "Mix Queue") if self.is_mix_mode else "Up Next Autoplay"
        self.view_heading_label.setText(heading)
        if self.mix_queue:
            self._render_track_list(self.mix_queue)
        else:
            self._render_placeholder_message(("Loading YouTube Mix tracks..." if self.is_mix_mode else "Start playing a track or YouTube Mix to populate the queue."))

    def _render_placeholder_message(self, text: str):
        self._clear_list_widgets()
        lbl = QLabel(text, self.list_container)
        lbl.setStyleSheet(f"color: {TOKEN_TEXT_SECONDARY}; font-size: 13px; padding: 24px 8px;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.list_layout.insertWidget(0, lbl)

    def _clear_list_widgets(self):
        self.row_widgets.clear()
        while self.list_layout.count() > 1:
            child = self.list_layout.takeAt(0)
            if child and child.widget():
                child.widget().deleteLater()

    def _render_track_list(self, items: list[dict]):
        self._clear_list_widgets()
        if not items:
            self._render_placeholder_message("No tracks found.")
            return

        dpr = self.devicePixelRatioF()
        for idx, item in enumerate(items):
            vid = item.get("id") or ""
            is_act = bool(vid and vid == self.current_video_id)
            row = TrackRowWidget(
                item=item,
                is_active=is_act,
                accent_hex=self._theme["accent"],
                parent=self.list_container,
            )
            row.set_theme_colors(self._theme["accent"], self._theme["row_active"])
            row.clicked.connect(self.play_selected_result)
            if vid:
                self.row_widgets[vid] = row
                fetch_id = item.get("thumb_video_id") or (
                    vid if not item.get("is_mix_card") and len(str(vid)) == 11 else _seed_vid_from_rd_playlist(vid)
                )
                thumb_url = item.get("thumb_url")
                cache_key = fetch_id or thumb_url
                if cache_key and cache_key in self.thumb_cache:
                    pm = _render_rounded_artwork_pixmap(self.thumb_cache[cache_key], 64, 36, 6, dpr=dpr)
                    row.set_thumbnail(pm)
                elif fetch_id or thumb_url:
                    self._load_row_thumb_async(fetch_id or "", row_key=vid, thumb_url=thumb_url)
            self.list_layout.insertWidget(idx, row)

        self.scroll_area.verticalScrollBar().setValue(0)

    def _highlight_active_result(self, video_id: str | None):
        for vid, row in self.row_widgets.items():
            row.set_active(bool(video_id and vid == video_id))

    def _update_clear_search_btn(self, text: str):
        self.clear_search_btn.setVisible(bool(text))

    def clear_search_bar(self):
        self.search_input.clear()
        self.search_results.clear()
        if self.list_mode == "search":
            if self.is_mix_mode:
                self.show_mix_queue_view()
            else:
                self.load_home_feed(force_refresh=False)
        else:
            self._update_tab_styles()
        self.search_input.setFocus()

    def on_search_or_play(self, force_play_url: bool = False):
        query = self.search_input.text().strip()
        if not query:
            return

        if force_play_url or is_direct_url(query):
            self.play_target(query)
            return

        self.list_mode = "search"
        self._update_tab_styles()
        self.view_heading_label.setText(f'Search Results for "{query}"')
        self._render_placeholder_message("Searching YouTube...")

        def worker():
            results = search_youtube(query, limit=SEARCH_LIMIT)

            def apply():
                self.search_results = results
                if self.list_mode == "search":
                    self._render_track_list(results)

            self._run_on_ui(apply)

        threading.Thread(target=worker, daemon=True).start()

    def play_selected_result(self, item: dict):
        if item.get("is_mix_card") and item.get("mix_playlist_id"):
            self.play_target(item["url"])
            return

        if self.list_mode == "queue" and self.is_mix_mode:
            self.mix_index = item.get("mix_index")
            self.mix_params = item.get("mix_params")
            self.play_target(item["url"], prefilled_track=item, preserve_mix=True)
        else:
            self.play_target(item["url"], prefilled_track=item, preserve_mix=False)

    # ---------------- Thumbnail Fetching & Ambient Extraction ----------------
    def _fetch_thumb_pil(self, video_id: str, thumb_url: str | None = None) -> Image.Image | None:
        cache_key = video_id or thumb_url
        if cache_key and cache_key in self.thumb_cache:
            self.thumb_cache.move_to_end(cache_key)
            return self.thumb_cache[cache_key]

        urls: list[str] = []
        if thumb_url:
            urls.append(thumb_url)
        if video_id and len(video_id) == 11:
            urls.extend(
                f"https://i.ytimg.com/vi/{video_id}/{quality}"
                for quality in ("mqdefault.jpg", "hqdefault.jpg", "hq720.jpg")
            )

        for url in urls:
            try:
                resp = requests.get(url, timeout=6)
                if resp.status_code == 200 and resp.content:
                    img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                    if cache_key:
                        self.thumb_cache[cache_key] = img
                    if video_id and video_id != cache_key:
                        self.thumb_cache[video_id] = img
                    if len(self.thumb_cache) > 80:
                        self.thumb_cache.popitem(last=False)
                    return img
            except Exception:
                continue
        return None

    def _load_row_thumb_async(self, video_id: str, row_key: str | None = None, thumb_url: str | None = None):
        row_key = row_key or video_id
        inflight_key = f"{row_key}|{video_id}|{thumb_url or ''}"
        if (not video_id and not thumb_url) or inflight_key in self.thumb_inflight:
            return
        self.thumb_inflight.add(inflight_key)

        def worker():
            try:
                img = self._fetch_thumb_pil(video_id, thumb_url=thumb_url)
                if img is None:
                    return

                def apply():
                    row = self.row_widgets.get(row_key)
                    if row is not None:
                        pm = _render_rounded_artwork_pixmap(img, 64, 36, 6, dpr=self.devicePixelRatioF())
                        row.set_thumbnail(pm)

                self._run_on_ui(apply)
            finally:
                self.thumb_inflight.discard(inflight_key)

        threading.Thread(target=worker, daemon=True).start()

    def _load_thumbnail_async(self, video_id: str, my_session: int):
        def worker():
            img = self._fetch_thumb_pil(video_id)
            if img is None or my_session != self.session_id:
                return
            primary, secondary = _extract_ambient_colors(img)
            ambient_theme = _build_ambient_theme(primary, secondary)

            def apply():
                if my_session != self.session_id:
                    return
                dpr = self.devicePixelRatioF()
                dock_pm = _render_rounded_artwork_pixmap(img, 56, 56, 8, dpr=dpr)
                self.dock_art.set_pixmap(dock_pm)
                row = self.row_widgets.get(video_id)
                if row is not None:
                    row.set_thumbnail(_render_rounded_artwork_pixmap(img, 64, 36, 6, dpr=dpr))
                self._animate_theme_to(ambient_theme)

            self._run_on_ui(apply)

        threading.Thread(target=worker, daemon=True).start()

    def open_current_in_browser(self):
        if self.current_video_id:
            url = f"https://www.youtube.com/watch?v={self.current_video_id}"
            if self.is_mix_mode and self.mix_playlist_id:
                url += f"&list={self.mix_playlist_id}"
            webbrowser.open(url)

    # ---------------- Smooth Clock & Transport Controls ----------------
    def _sync_smooth_clock(self, pos: float, running: bool):
        self._clock_anchor_pos = max(0.0, float(pos))
        self._clock_anchor_mono = time.monotonic()
        self._clock_running = bool(running)

    def _get_smooth_elapsed(self) -> float:
        if not self._clock_running:
            return self._clock_anchor_pos
        est = self._clock_anchor_pos + max(0.0, time.monotonic() - self._clock_anchor_mono)
        if self.current_duration > 0:
            est = min(float(self.current_duration), est)
        return est

    def _get_live_streamed_seconds(self) -> float:
        if self.live_start_timestamp is not None:
            return max(0.0, time.time() - self.live_start_timestamp)
        return max(float(self.current_duration or 0), self._get_smooth_elapsed())

    def _get_live_playable_edge(self) -> float:
        if self._live_dvr_max <= self._live_dvr_min:
            return self._live_dvr_max
        max_lag = max(0.0, (self._live_dvr_max - self._live_dvr_min) * 0.25)
        lag = min(self._live_edge_lag, max_lag)
        return max(self._live_dvr_min, self._live_dvr_max - lag)

    def _get_live_slider_max(self) -> float:
        edge = self._get_live_playable_edge()
        if edge > self._live_dvr_min:
            return edge
        return self._live_dvr_max if self._live_dvr_max > 0 else 1.0

    def _update_live_seek_bounds(self, r_min: float | None, r_max: float | None):
        if r_max is not None and r_max > 0:
            self._live_dvr_max = max(self._live_dvr_max, float(r_max))
        if r_min is not None and r_min >= 0:
            # 1.A: Snap left edge to 0:00 when DVR reaches stream start;
            # 2.B: Shrink left edge to earliest rewindable point when past DVR limit.
            self._live_dvr_min = 0.0 if float(r_min) <= 15.0 else float(r_min)

    def _set_live_indicator_state(self, is_live: bool, at_live_edge: bool | None = None):
        self.current_is_live = bool(is_live)
        if at_live_edge is not None:
            self._live_at_edge = bool(at_live_edge)
        if hasattr(self, "live_indicator"):
            self.live_indicator.set_live_state(self.current_is_live, self._live_at_edge)
        if self.current_is_live:
            can_scrub = (self._live_dvr_max - self._live_dvr_min) >= 5.0
            self.seek_slider.set_seek_enabled(can_scrub)
            s_max = self._get_live_slider_max()
            self.seek_slider.set_range(self._live_dvr_min, s_max)
            if self._live_at_edge:
                self.elapsed_label.setVisible(False)
                self.seek_slider.set_value(s_max)
            else:
                self.elapsed_label.setVisible(True)
                self.elapsed_label.setText(f"-{format_time(int(self._live_behind_sec))}")
            sec_int = int(self._get_live_streamed_seconds())
            self._last_rendered_sec = sec_int
            self.duration_label.setText(format_time(sec_int))
        else:
            self._live_at_edge = True
            self._live_behind_sec = 0.0
            self.elapsed_label.setVisible(True)

    def _jump_to_live(self):
        if not self.current_is_live:
            return
        self._live_at_edge = True
        self._live_behind_sec = 0.0
        self._live_jump_guard_until = time.time() + 2.5
        s_max = self._get_live_slider_max()
        self.seek_slider.set_range(self._live_dvr_min, s_max)
        self.seek_slider.set_value(s_max)
        self.elapsed_label.setVisible(False)
        if hasattr(self, "live_indicator"):
            self.live_indicator.set_live_state(True, True)
        if self._live_dvr_max > 0:
            self._on_seek_release(s_max)

    def _ui_clock_tick(self):
        if self._quitting:
            return
        if self._clock_resolution_pending:
            return
        if self.current_is_live:
            if self._clock_running or self.live_start_timestamp is not None:
                sec_int = int(self._get_live_streamed_seconds())
                if sec_int != self._last_rendered_sec:
                    self._last_rendered_sec = sec_int
                    self.duration_label.setText(format_time(sec_int))
                if self._live_at_edge and not self.is_seeking:
                    s_max = self._get_live_slider_max()
                    self.seek_slider.set_range(self._live_dvr_min, s_max)
                    self.seek_slider.set_value(s_max)
            return
        if not self._clock_running or self.is_seeking:
            return
        pos = self._get_smooth_elapsed()
        self.current_elapsed = pos
        sec_int = int(pos)
        if sec_int != self._last_rendered_sec:
            self._last_rendered_sec = sec_int
            self.elapsed_label.setText(format_time(sec_int))
        if self.current_duration > 0:
            self.seek_slider.set_value(pos)

    def send_mpv_cmd(self, cmd_list: list) -> int | None:
        with self._mpv_lock:
            ipc = self.mpv_ipc
        if ipc is not None:
            return ipc.send_command(cmd_list)
        return None

    def _on_seek_press(self):
        self.is_seeking = True

    def _on_seek_drag(self, val: float):
        if self.current_is_live:
            s_max = self._get_live_slider_max()
            clamped = max(self._live_dvr_min, min(s_max, float(val)))
            behind = max(0.0, s_max - clamped)
            at_edge = behind <= 4.0
            self._live_at_edge = at_edge
            self._live_behind_sec = 0.0 if at_edge else behind
            if hasattr(self, "live_indicator"):
                self.live_indicator.set_live_state(True, at_edge)
            if at_edge:
                self.elapsed_label.setVisible(False)
            else:
                self.elapsed_label.setVisible(True)
                self.elapsed_label.setText(f"-{format_time(int(behind))}")
            return
        self.elapsed_label.setText(format_time(val))

    def _on_seek_release(self, val: float):
        if self.current_is_live:
            s_max = self._get_live_slider_max()
            target = max(self._live_dvr_min, min(s_max, float(val)))
            behind = max(0.0, s_max - target)
            at_edge = behind <= 4.0
            self._live_at_edge = at_edge
            self._live_behind_sec = 0.0 if at_edge else behind
            if at_edge:
                self._live_jump_guard_until = time.time() + 2.5
                self.elapsed_label.setVisible(False)
                self.seek_slider.set_value(s_max)
                target = s_max
            else:
                self.elapsed_label.setVisible(True)
                self.elapsed_label.setText(f"-{format_time(int(behind))}")
            if hasattr(self, "live_indicator"):
                self.live_indicator.set_live_state(True, at_edge)
            self.is_seeking = False
            self.current_elapsed = target
            self._sync_smooth_clock(target, running=(not self.is_paused and not self.is_buffering))
            self.send_mpv_cmd(["seek", target, "absolute"])
            return
        self.is_seeking = False
        target = max(0.0, float(val))
        self.current_elapsed = target
        self._last_rendered_sec = int(target)
        self.elapsed_label.setText(format_time(target))
        self._sync_smooth_clock(target, running=(not self.is_paused and not self.is_buffering))
        self.send_mpv_cmd(["seek", target, "absolute"])

    def _ensure_dock_visibility_guard(self):
        if getattr(self, "_dock_guard_installed", False):
            return
        self._dock_guard_installed = True
        self._dock_parent = self.player_dock.parentWidget()
        self._dock_layout = self._dock_parent.layout() if self._dock_parent is not None else None
        orig_set_visible = self.player_dock.setVisible
        orig_show = self.player_dock.show
        self._orig_dock_set_visible = orig_set_visible
        def _guarded_set_visible(visible: bool):
            if visible and getattr(self, "_hide_dock_when_stopped", False):
                return
            orig_set_visible(visible)
        def _guarded_show():
            if getattr(self, "_hide_dock_when_stopped", False):
                return
            orig_show()
        self.player_dock.setVisible = _guarded_set_visible
        self.player_dock.show = _guarded_show

    def _set_dock_paused_hidden(self, hidden: bool):
        self._ensure_dock_visibility_guard()
        parent = getattr(self, "_dock_parent", None) or self.player_dock.parentWidget()
        layout = getattr(self, "_dock_layout", None) or (parent.layout() if parent is not None else None)
        if hidden:
            self._hide_dock_when_stopped = True
            self._dock_visible = False
            self._orig_dock_set_visible(False)
            if layout is not None:
                layout.removeWidget(self.player_dock)
            self.player_dock.setParent(None)
            if layout is not None:
                layout.invalidate()
                layout.activate()
            if parent is not None:
                parent.update()
                parent.repaint()
            self.update()
            self.repaint()
        else:
            self._hide_dock_when_stopped = False
            if self.player_dock.parentWidget() is None and layout is not None:
                layout.addWidget(self.player_dock)
            self.player_dock.setFixedHeight(
                self._dock_subtitle_height if self.subtitle_enabled else self._dock_base_height
            )
            self._dock_visible = True
            self._orig_dock_set_visible(True)
            if layout is not None:
                layout.invalidate()
                layout.activate()
            self.update()

    def toggle_pause(self):
        if not self.current_video_id:
            return
        new_paused = not self.desired_paused
        self.desired_paused = new_paused
        self.is_paused = new_paused
        self._sync_smooth_clock(
            self._get_smooth_elapsed(),
            running=(not new_paused and not self.is_buffering),
        )
        self.pause_btn.set_icon_kind("play" if new_paused else "pause")
        self.status_label.setText(
            "Paused" if new_paused else ("Buffering audio..." if self.is_buffering else "Playing (Audio-Only)")
        )
        req_id = self.send_mpv_cmd(["set_property", "pause", new_paused])
        if req_id is not None:
            self._pending_pause_req_id = req_id

    def set_volume(self, val: int):
        self.volume = max(0, min(100, int(val)))
        self.send_mpv_cmd(["set_property", "volume", self.volume])

    def nudge_volume(self, delta: int):
        new_vol = max(0, min(100, self.volume + delta))
        self.vol_slider.set_value(new_vol)
        self.set_volume(new_vol)

    def _classify_ytdl_error(self, raw_text: str, allow_cookie_retry: bool = False) -> tuple[str, bool]:
        low = (raw_text or "").lower()
        if any(k in low for k in ("members-only", "join this channel", "members only", "subscriber_only")):
            return ("Members-only video - channel membership required", not allow_cookie_retry)
        if any(k in low for k in ("sign in to confirm your age", "age-restricted", "not a bot")):
            return ("Sign-in / bot check required - refresh YouTube cookies", not allow_cookie_retry)
        if any(k in low for k in ("private video", "granted access")):
            return ("Private video - access restricted", True)
        if any(k in low for k in ("not made this video available in your country", "geo-restricted", "blocked it in your country")):
            return ("Region-blocked video - unavailable in your country", True)
        if any(k in low for k in ("premieres in", "live event will begin")):
            return ("Upcoming premiere/live stream - not started yet", True)
        if any(k in low for k in ("video unavailable", "has been removed", "account associated with this video", "copyright claim")):
            return ("Video unavailable or removed on YouTube", True)
        if "http error 403" in low or "403 forbidden" in low:
            return ("YouTube 403 Forbidden - click Update yt-dlp or refresh cookies", False)
        if "requested format is not available" in low:
            return ("No playable audio format available", False)
        return ("", False)

    def _freeze_all_audio(self):
        with self._mpv_lock:
            self.stop_requested = True
            self.skip_requested = False
            self.session_id = getattr(self, "session_id", 0) + 1
        proc = getattr(self, "mpv_proc", None) or getattr(self, "current_proc", None)
        if proc is not None:
            try:
                self._terminate_proc_tree(proc)
            except Exception:
                pass
        for flag in ("is_playing", "playing"):
            if hasattr(self, flag):
                try:
                    setattr(self, flag, False)
                except Exception:
                    pass
        for btn_name in ("play_pause_btn", "btn_play_pause", "play_btn"):
            btn = getattr(self, btn_name, None)
            if btn is not None and hasattr(btn, "setText"):
                try:
                    btn.setText("Play")
                except Exception:
                    pass

    def _set_background_fog(self, enabled: bool):
        overlay = getattr(self, "_restriction_overlay", None)
        targets = []
        if hasattr(self, "centralWidget") and callable(self.centralWidget):
            cw = self.centralWidget()
            if cw is not None:
                targets.append(cw)
        for child in self.findChildren(QWidget):
            if child.parent() is self and child is not overlay and child not in targets:
                targets.append(child)
        for w in targets:
            try:
                if enabled:
                    blur = QGraphicsBlurEffect(w)
                    blur.setBlurRadius(10)
                    w.setGraphicsEffect(blur)
                else:
                    w.setGraphicsEffect(None)
            except Exception:
                pass

    def _dismiss_restriction_popup(self):
        overlay = getattr(self, "_restriction_overlay", None)
        if overlay is not None:
            try:
                self.removeEventFilter(overlay)
            except Exception:
                pass
            overlay.hide()
            overlay.deleteLater()
            self._restriction_overlay = None
        self._set_background_fog(False)

    def _trigger_popup_change_account(self):
        self._dismiss_restriction_popup()
        for m_name in ("open_builtin_signin", "_start_signin_flow", "_open_signin_dialog", "open_signin"):
            if m_name and hasattr(self, m_name):
                getattr(self, m_name)()
                return
        for btn_name in ("signin_btn", "btn_signin", "account_btn"):
            btn = getattr(self, btn_name, None)
            if btn is not None and hasattr(btn, "click"):
                btn.click()
                return

    def _show_restriction_popup(self, error_reason: str, track_title: str = ""):
        self._dismiss_restriction_popup()
        self._set_background_fog(True)

        low = (error_reason or "").lower()
        if "members-only" in low or "membership" in low:
            badge = "MEMBERS-ONLY CONTENT"
            headline = "Channel Membership Required"
            detail = "This video is restricted to active channel members. Playback has been temporarily frozen."
        elif "private" in low:
            badge = "PRIVATE VIDEO"
            headline = "Access Restricted by Creator"
            detail = "This video is marked private. Playback has been temporarily frozen."
        elif any(k in low for k in ("bot", "sign-in", "sign in", "age", "cookie")):
            badge = "VERIFICATION REQUIRED"
            headline = "Account Verification Needed"
            detail = "YouTube requested a sign-in or bot verification check. Playback has been temporarily frozen."
        else:
            badge = "PLAYBACK BLOCKED"
            headline = "Video Unavailable"
            detail = "YouTube blocked playback for this track. Playback has been temporarily frozen."

        align_center = getattr(Qt, "AlignCenter", None) or Qt.AlignmentFlag.AlignCenter
        hand_cursor = getattr(Qt, "PointingHandCursor", None) or Qt.CursorShape.PointingHandCursor
        resize_evt = getattr(QEvent, "Resize", None) or QEvent.Type.Resize
        styled_bg = getattr(Qt, "WA_StyledBackground", None) or Qt.WidgetAttribute.WA_StyledBackground
        _qt_gui = sys.modules.get("PySide6.QtGui") or sys.modules.get("PyQt6.QtGui") or sys.modules.get("PyQt5.QtGui")

        class _FogOverlay(QWidget):
            def __init__(self, parent):
                super().__init__(parent)
                self.setAttribute(styled_bg, True)
                self.setGeometry(parent.rect())
                self.setStyleSheet("background-color: rgba(8, 8, 10, 145);")

            def paintEvent(self, event):
                if _qt_gui is not None:
                    painter = _qt_gui.QPainter(self)
                    painter.fillRect(self.rect(), _qt_gui.QColor(8, 8, 10, 145))
                    painter.end()
                super().paintEvent(event)

            def mousePressEvent(self, event):
                event.accept()

            def eventFilter(self, obj, event):
                if obj is self.parent() and event.type() == resize_evt:
                    self.setGeometry(self.parent().rect())
                return False

        overlay = _FogOverlay(self)
        self._restriction_overlay = overlay
        self.installEventFilter(overlay)

        outer = QVBoxLayout(overlay)
        outer.setAlignment(align_center)
        outer.setContentsMargins(32, 32, 32, 32)

        card = QFrame(overlay)
        card.setFixedWidth(440)
        card.setStyleSheet(
            "QFrame {"
            "  background-color: #1d1d1f;"
            "  border: 1px solid #333336;"
            "  border-radius: 28px;"
            "}"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 26, 28, 26)
        card_layout.setSpacing(12)

        lbl_badge = QLabel(badge, card)
        lbl_badge.setStyleSheet(
            "color: #2997ff; font-size: 11px; font-weight: 600; "
            "letter-spacing: 0.8px; border: none; background: transparent;"
        )
        card_layout.addWidget(lbl_badge)

        lbl_title = QLabel(headline, card)
        lbl_title.setWordWrap(True)
        lbl_title.setStyleSheet(
            "color: #f5f5f7; font-size: 21px; font-weight: 600; "
            "border: none; background: transparent;"
        )
        card_layout.addWidget(lbl_title)

        if track_title:
            lbl_track = QLabel(track_title, card)
            lbl_track.setWordWrap(True)
            lbl_track.setStyleSheet(
                "color: #f5f5f7; font-size: 13px; font-weight: 500; "
                "padding: 8px 12px; background-color: #0e0e0e; "
                "border: 1px solid #282828; border-radius: 12px;"
            )
            card_layout.addWidget(lbl_track)

        lbl_desc = QLabel(detail, card)
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet(
            "color: #86868b; font-size: 14px; line-height: 1.35; "
            "border: none; background: transparent;"
        )
        card_layout.addWidget(lbl_desc)

        card_layout.addSpacing(8)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        btn_account = QPushButton("Change Account", card)
        btn_account.setCursor(hand_cursor)
        btn_account.setStyleSheet(
            "QPushButton {"
            "  background-color: #0071e3; color: #ffffff; border: none;"
            "  border-radius: 18px; padding: 10px 20px; font-size: 13px; font-weight: 600;"
            "}"
            "QPushButton:hover { background-color: #0077ed; }"
        )
        btn_account.clicked.connect(self._trigger_popup_change_account)
        btn_row.addWidget(btn_account)

        btn_close = QPushButton("Close", card)
        btn_close.setCursor(hand_cursor)
        btn_close.setStyleSheet(
            "QPushButton {"
            "  background-color: transparent; color: #f5f5f7; border: 1px solid #6e6e73;"
            "  border-radius: 18px; padding: 10px 20px; font-size: 13px; font-weight: 500;"
            "}"
            "QPushButton:hover { background-color: rgba(255, 255, 255, 0.08); }"
        )
        btn_close.clicked.connect(self._dismiss_restriction_popup)
        btn_row.addWidget(btn_close)

        card_layout.addLayout(btn_row)
        outer.addWidget(card)
        overlay.show()
        overlay.raise_()

    def _terminate_proc_tree(self, proc: subprocess.Popen | None):
        if not proc or proc.poll() is not None:
            return
        try:
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=3,
                )
            else:
                proc.terminate()
                proc.wait(timeout=1.0)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


    def _cleanup_orphan_mpv(self):
        if os.name == "nt":
            try:
                subprocess.run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='mpv.exe'\" | Where-Object { $_.CommandLine -like '*youtube_audio_v3_mpv_*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }",
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    timeout=3,
                )
            except Exception:
                pass

    def kill_mpv(self, cleanup_orphans: bool = False, expected_session: int | None = None):
        with self._mpv_lock:
            if expected_session is not None and expected_session != self.session_id:
                return
            ipc = self.mpv_ipc
            proc = self.mpv_proc
            self.mpv_ipc = None
            self.mpv_proc = None
        try:
            self._stop_active_relay()
        except Exception:
            pass
        if ipc:
            try:
                ipc.send_command(["quit"])
                ipc.close()
            except Exception:
                pass
        self._terminate_proc_tree(proc)
        if cleanup_orphans:
            self._cleanup_orphan_mpv()

    def _sleep_interruptible(self, seconds: float, my_session: int) -> bool:
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if self.stop_requested or self.skip_requested or my_session != self.session_id:
                return False
            self._interrupt_event.wait(timeout=min(0.15, max(0.01, deadline - time.monotonic())))
        return not self.stop_requested and not self.skip_requested and my_session == self.session_id

    def stop_playback(self):
        with self._mpv_lock:
            self.session_id += 1
            stopped_session = self.session_id
            self.stop_requested = True
        self._clear_subtitles(animate=False)
        self._interrupt_event.set()
        self._sync_smooth_clock(0.0, running=False)
        self._clock_resolution_pending = False
        self.current_video_id = None
        self.current_is_live = False
        self.live_start_timestamp = None
        self._live_at_edge = True
        self._live_dvr_min = 0.0
        self._live_dvr_max = 0.0
        self._live_edge_lag = 0.0
        self._live_has_seekable_range = False
        self._live_has_mpv_duration = False
        self._live_behind_sec = 0.0
        self._live_jump_guard_until = 0.0
        self._set_live_indicator_state(False, True)
        self.is_paused = False
        self.desired_paused = False
        self.pause_btn.set_icon_kind("play")
        self.seek_slider.set_seek_enabled(False)
        self.seek_slider.set_value(0)
        self.elapsed_label.setText("0:00")
        self.status_label.setText("Stopped")
        self._highlight_active_result(None)
        self._animate_theme_to(_build_idle_theme())
        self._set_dock_paused_hidden(True)
        threading.Thread(
            target=lambda s=stopped_session: self.kill_mpv(
                cleanup_orphans=False,
                expected_session=s,
            ),
            daemon=True,
        ).start()

    def prev_track(self):
        if len(self.play_history) >= 2:
            self.play_history.pop()
            prev_item = self.play_history.pop()
            self.prev_track_override = prev_item
            self.skip_requested = True
            self._interrupt_event.set()
            session = self.session_id
            threading.Thread(
                target=lambda s=session: self.kill_mpv(
                    cleanup_orphans=False,
                    expected_session=s,
                ),
                daemon=True,
            ).start()
        elif self.current_video_id:
            self.send_mpv_cmd(["seek", 0, "absolute"])

    def skip_track(self):
        if not self.current_video_id:
            return
        self.skip_requested = True
        self._interrupt_event.set()
        session = self.session_id
        threading.Thread(
            target=lambda s=session: self.kill_mpv(
                cleanup_orphans=False,
                expected_session=s,
            ),
            daemon=True,
        ).start()

    def toggle_repeat(self):
        self.repeat_enabled = not self.repeat_enabled
        self.repeat_btn.set_active_toggle(self.repeat_enabled)
        self.send_mpv_cmd(["set_property", "loop-file", "inf" if self.repeat_enabled else "no"])

    # ---------------- Core Audio Playback & Queue Resolution ----------------
    def play_target(self, target: str, prefilled_track: dict | None = None, preserve_mix: bool = False):
        frozen_elapsed = self._get_smooth_elapsed()
        self._clock_resolution_pending = True
        self._sync_smooth_clock(frozen_elapsed, running=False)
        self.current_elapsed = frozen_elapsed
        if not self.current_is_live:
            self.elapsed_label.setText(format_time(int(frozen_elapsed)))
            self.seek_slider.set_value(frozen_elapsed)
        self._hide_dock_when_stopped = False
        self._clear_subtitles()
        self._show_player_dock()
        with self._mpv_lock:
            self.session_id += 1
            my_session = self.session_id
            self.stop_requested = False
            self.skip_requested = False
        self.is_paused = False
        self.desired_paused = False
        self.prev_track_override = None
        self._interrupt_event.set()

        vid, list_id, is_mix, path, index_val = extract_video_and_mix_id(target)
        resolve_as_mix = bool(path and "/playlist" in path.lower() and list_id)

        if not preserve_mix:
            self.played_ids.clear()
            self.mix_queue = []
            self.mix_continuation = None
            self.automix_info = None
            if is_mix and list_id:
                self.is_mix_mode = True
                self.mix_playlist_id = list_id
                self.mix_title = None
                self.mix_index = index_val
                self.mix_params = None
            else:
                self.is_mix_mode = False
                self.mix_playlist_id = None
                self.mix_title = None
                self.mix_index = None
                self.mix_params = None

        self.tab_queue_btn.setText("Mix Queue" if self.is_mix_mode else "Up Next")
        if self.is_mix_mode:
            self.show_mix_queue_view()
        self.status_label.setText("Preparing stream...")

        def launch_thread():
            self.kill_mpv(cleanup_orphans=False, expected_session=my_session)
            if my_session != self.session_id or self.stop_requested:
                return
            self._playback_loop(
                initial_target=target,
                my_session=my_session,
                initial_prefilled=prefilled_track,
                initial_start_radio=(is_mix and not resolve_as_mix),
                initial_resolve_as_mix=resolve_as_mix,
            )

        threading.Thread(target=launch_thread, daemon=True).start()

    def _resolve_metadata(self, url_or_id: str) -> dict:
        is_playlist_only = "/playlist?" in url_or_id.lower()
        ck_snap = _create_cookie_snapshot()
        try:
            opts = {
                "quiet": True,
                "no_warnings": True,
                "noplaylist": not is_playlist_only,
                "playlistend": 1,
                "skip_download": True,
            }
            if ck_snap:
                opts["cookiefile"] = ck_snap

            target = url_or_id
            if not is_direct_url(target):
                target = f"https://www.youtube.com/watch?v={target}"

            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(target, download=False)
                if "entries" in info:
                    entries = [e for e in (info.get("entries") or []) if e]
                    info = entries[0]
                return {
                    "is_live": bool(info.get("is_live") or info.get("live_status") == "is_live"),
                    "live_start_ts": info.get("release_timestamp") or info.get("timestamp"),
                    "id": info["id"],
                    "title": info.get("title", "Unknown Title"),
                    "channel": info.get("channel") or info.get("uploader") or "YouTube",
                    "duration": info.get("duration") or 0,
                    "url": f"https://www.youtube.com/watch?v={info['id']}",
                }
        finally:
            _remove_temp_file(ck_snap)

    def _clear_subtitles(self, animate: bool = True):
        with self._subtitle_lock:
            self._subtitle_track_token = uuid.uuid4().hex
            self._subtitle_request_token += 1
            self.subtitle_tracks = []
            self.selected_subtitle_track = None
            self.subtitle_cues = []
            self._subtitle_cue_starts = []
            self.subtitle_enabled = False
            self._subtitle_error_text = ""
        self._refit_subtitle_layout()
        self._subtitle_timer.stop()
        self._set_subtitle_display_text("", immediate=True)
        self.subtitle_label.setToolTip("Current subtitle")
        self.subtitle_btn.setVisible(False)
        self.subtitle_btn.set_active_toggle(False)
        self.subtitle_settings_btn.setVisible(False)
        self._animate_subtitle_dock(False, immediate=not animate)

    def _reset_subtitles_for_track(self, session_id: int, video_id: str, track_token: str):
        if session_id != self.session_id:
            return
        with self._subtitle_lock:
            if track_token != self._subtitle_track_token:
                return
            self._subtitle_request_token += 1
            self.subtitle_tracks = []
            self.selected_subtitle_track = None
            self.subtitle_cues = []
            self._subtitle_cue_starts = []
            self.subtitle_enabled = False
            self._subtitle_error_text = ""
        self._refit_subtitle_layout()
        self._subtitle_timer.stop()
        self._set_subtitle_display_text("", immediate=True)
        self.subtitle_label.setToolTip("Current subtitle")
        self.subtitle_btn.setVisible(False)
        self.subtitle_btn.set_active_toggle(False)
        self.subtitle_settings_btn.setVisible(False)
        self._animate_subtitle_dock(False, immediate=True)
        threading.Thread(
            target=self._discover_subtitles_worker,
            args=(video_id, session_id, track_token),
            daemon=True,
        ).start()

    def _discover_subtitles_worker(self, video_id: str, session_id: int, track_token: str):
        cookie_snapshot = _create_cookie_snapshot()
        try:
            options = {
                "quiet": True,
                "no_warnings": True,
                "noplaylist": True,
                "skip_download": True,
                "listsubtitles": True,
                "socket_timeout": 12,
                "extractor_retries": 1,
            }
            if cookie_snapshot:
                options["cookiefile"] = cookie_snapshot
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(
                    f"https://www.youtube.com/watch?v={video_id}",
                    download=False,
                )
            tracks = _subtitle_tracks_from_info(info if isinstance(info, dict) else {})
            self._run_on_ui(
                lambda catalog=tracks: self._apply_subtitle_catalog(
                    catalog,
                    session_id,
                    track_token,
                )
            )
        except Exception as exc:
            print(f"[Subtitle discovery warning]: {str(exc)[:180]}")
        finally:
            _remove_temp_file(cookie_snapshot)

    def _apply_subtitle_catalog(
        self,
        tracks: list[dict[str, str]],
        session_id: int,
        track_token: str,
    ):
        if session_id != self.session_id:
            return
        with self._subtitle_lock:
            if track_token != self._subtitle_track_token:
                return
            self.subtitle_tracks = list(tracks)
            preferred = self.subtitle_preferred_language
            selected = next(
                (track for track in tracks if track["language_code"] == preferred),
                None,
            )
            if selected is None:
                selected = next((track for track in tracks if track["kind"] == "uploaded"), None)
            if selected is None and tracks:
                selected = tracks[0]
            self.selected_subtitle_track = selected
        self.subtitle_btn.setVisible(bool(tracks))
        self.subtitle_btn.setToolTip(
            "Show subtitles" if tracks else "No subtitles available for this video"
        )

    def toggle_subtitles(self):
        with self._subtitle_lock:
            if not self.subtitle_tracks:
                return
            self.subtitle_enabled = not self.subtitle_enabled
            enabled = self.subtitle_enabled
            self._subtitle_request_token += 1
            self.subtitle_cues = []
            self._subtitle_cue_starts = []
            self._subtitle_error_text = ""
            selected = self.selected_subtitle_track
        self._refit_subtitle_layout()
        self.subtitle_btn.set_active_toggle(enabled)
        self.subtitle_btn.setToolTip("Hide subtitles" if enabled else "Show subtitles")
        self.subtitle_settings_btn.setVisible(enabled)
        self._set_subtitle_display_text("", immediate=True)
        if enabled:
            self.subtitle_row_widget.setVisible(True)
            self._subtitle_timer.start()
            self._animate_subtitle_dock(True)
            if selected:
                self._start_subtitle_download(selected)
        else:
            self._subtitle_timer.stop()
            self._animate_subtitle_dock(False)

    def open_subtitle_settings(self):
        with self._subtitle_lock:
            tracks = list(self.subtitle_tracks)
            selected = self.selected_subtitle_track
        if not self.subtitle_enabled or not tracks:
            return
        previous_popup = getattr(self, "_subtitle_language_popup", None)
        if previous_popup is not None:
            previous_popup.close()
            previous_popup.deleteLater()

        popup = QFrame(
            self,
            Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint,
        )
        popup.setObjectName("SubtitleLanguagePopup")
        popup.setStyleSheet(
            "QFrame#SubtitleLanguagePopup { background-color: #0e0e0e; "
            "border: 1px solid #333336; border-radius: 10px; }"
            "QLabel#SubtitleLanguageHeading { color: #f5f5f7; "
            "font-size: 13px; font-weight: 600; padding: 6px 8px; }"
            "QCheckBox#SubtitleScrollToggle { color: #f5f5f7; font-size: 12px; "
            "spacing: 8px; padding: 2px 8px; }"
            "QCheckBox#SubtitleScrollToggle::indicator { width: 16px; height: 16px; "
            "background: #1d1d1f; border: 1px solid #6e6e73; border-radius: 4px; }"
            "QCheckBox#SubtitleScrollToggle::indicator:checked { "
            "background: #333336; border-color: #86868b; }"
            "QListWidget#SubtitleLanguageList { background: #1d1d1f; color: #f5f5f7; "
            "border: none; outline: none; }"
            "QListWidget#SubtitleLanguageList::item { min-height: 30px; padding: 3px 10px; "
            "border-radius: 6px; }"
            "QListWidget#SubtitleLanguageList::item:hover { background-color: #333336; }"
            "QListWidget#SubtitleLanguageList::item:selected { "
            "background-color: #333336; color: #f5f5f7; }"
            "QScrollBar:vertical { background: transparent; width: 9px; margin: 3px; }"
            "QScrollBar::handle:vertical { background: #6e6e73; "
            "min-height: 28px; border-radius: 4px; }"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
        )
        layout = QVBoxLayout(popup)
        layout.setContentsMargins(10, 8, 8, 8)
        layout.setSpacing(4)

        heading = QLabel("Subtitle settings", popup)
        heading.setObjectName("SubtitleLanguageHeading")
        layout.addWidget(heading)

        scroll_toggle = TickCheckBox("Scroll subtitles vertically", popup)
        scroll_toggle.setObjectName("SubtitleScrollToggle")
        scroll_toggle.setChecked(self.subtitle_scrolling_enabled)
        scroll_toggle.toggled.connect(self.set_subtitle_scrolling_enabled)
        layout.addWidget(scroll_toggle)

        language_list = QListWidget(popup)
        language_list.setObjectName("SubtitleLanguageList")
        language_list.setUniformItemSizes(True)
        language_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        language_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        language_list.setFixedHeight(min(380, max(72, len(tracks) * 36)))
        language_list.setFixedWidth(420)
        for index, track in enumerate(tracks):
            item = QListWidgetItem(track["label"])
            item.setData(Qt.ItemDataRole.UserRole, index)
            item.setToolTip(track["label"])
            language_list.addItem(item)
            if selected and selected["url"] == track["url"]:
                language_list.setCurrentItem(item)
        layout.addWidget(language_list)

        def choose_language(item: QListWidgetItem):
            track_index = item.data(Qt.ItemDataRole.UserRole)
            popup.close()
            popup.deleteLater()
            self._subtitle_language_popup = None
            self._select_subtitle_track(tracks[int(track_index)])

        language_list.itemClicked.connect(choose_language)
        popup.setFixedSize(440, language_list.height() + 74)
        self._subtitle_language_popup = popup

        button_top_left = self.subtitle_settings_btn.mapToGlobal(QPoint(0, 0))
        screen = self.subtitle_settings_btn.screen().availableGeometry()
        x = min(
            max(button_top_left.x(), screen.left()),
            screen.right() - popup.width() + 1,
        )
        y = button_top_left.y() + self.subtitle_settings_btn.height()
        if y + popup.height() > screen.bottom() + 1:
            y = button_top_left.y() - popup.height()
        popup.move(x, y)
        popup.show()

    def _select_subtitle_track(self, track: dict[str, str]):
        with self._subtitle_lock:
            if not self.subtitle_enabled:
                return
            self.selected_subtitle_track = track
            self.subtitle_preferred_language = track["language_code"]
            self._subtitle_request_token += 1
            self.subtitle_cues = []
            self._subtitle_cue_starts = []
            self._subtitle_error_text = ""
        self._refit_subtitle_layout()
        self._set_subtitle_display_text("", immediate=True)
        self._start_subtitle_download(track)

    def _start_subtitle_download(self, track: dict[str, str]):
        with self._subtitle_lock:
            if not self.subtitle_enabled or track not in self.subtitle_tracks:
                return
            self._subtitle_request_token += 1
            request_token = self._subtitle_request_token
            track_token = self._subtitle_track_token
            session_id = self.session_id
            is_live = self.current_is_live
        threading.Thread(
            target=self._subtitle_download_worker,
            args=(track, session_id, track_token, request_token, is_live),
            daemon=True,
        ).start()

    def _subtitle_request_is_current(
        self,
        session_id: int,
        track_token: str,
        request_token: int,
    ) -> bool:
        with self._subtitle_lock:
            return (
                session_id == self.session_id
                and track_token == self._subtitle_track_token
                and request_token == self._subtitle_request_token
                and self.subtitle_enabled
            )

    def _subtitle_download_worker(
        self,
        track: dict[str, str],
        session_id: int,
        track_token: str,
        request_token: int,
        is_live: bool,
    ):
        cookie_snapshot = _create_cookie_snapshot()
        try:
            options = {
                "quiet": True,
                "no_warnings": True,
                "skip_download": True,
                "socket_timeout": 12,
            }
            if cookie_snapshot:
                options["cookiefile"] = cookie_snapshot
            with yt_dlp.YoutubeDL(options) as ydl:
                while self._subtitle_request_is_current(
                    session_id,
                    track_token,
                    request_token,
                ):
                    response = ydl.urlopen(track["url"])
                    try:
                        text = response.read().decode("utf-8-sig", errors="replace")
                    finally:
                        response.close()
                    cues = _parse_webvtt(text)
                    self._run_on_ui(
                        lambda parsed=cues: self._apply_subtitle_cues(
                            parsed,
                            session_id,
                            track_token,
                            request_token,
                        )
                    )
                    if not is_live:
                        break
                    for _ in range(10):
                        if not self._subtitle_request_is_current(
                            session_id,
                            track_token,
                            request_token,
                        ):
                            return
                        time.sleep(0.5)
        except Exception as exc:
            error_text = str(exc)
            if "429" in error_text:
                message = "YouTube is slowing down caption requests. Please wait a bit and try again."
            else:
                message = "Couldn't load captions for this language. Try another language or try again later."
            self._run_on_ui(
                lambda text=message: self._set_subtitle_error(
                    text,
                    session_id,
                    track_token,
                    request_token,
                )
            )
            print(f"[Subtitle fetch warning for {track['language_code']}]: {error_text[:180]}")
        finally:
            _remove_temp_file(cookie_snapshot)

    def _set_subtitle_error(
        self,
        message: str,
        session_id: int,
        track_token: str,
        request_token: int,
    ):
        with self._subtitle_lock:
            if (
                session_id != self.session_id
                or track_token != self._subtitle_track_token
                or request_token != self._subtitle_request_token
                or not self.subtitle_enabled
            ):
                return
            self._subtitle_error_text = message
        self._update_subtitle_caption()

    def _refit_subtitle_layout(self):
        if not hasattr(self, "subtitle_label"):
            return
        width = self.subtitle_label.contentsRect().width()
        if width <= 0:
            return
        cues = self.subtitle_cues
        texts = [cue[2] for cue in cues if cue[2]]
        font_size = self._subtitle_base_font_size
        font = QFont(self._subtitle_base_font)
        font_metrics = QFontMetrics(font)
        longest_width = max(
            (font_metrics.horizontalAdvance(text) for text in texts),
            default=0,
        )
        while font_size > self._subtitle_min_font_size and longest_width + 8 > width:
            font_size -= 1
            font = QFont(self._subtitle_base_font)
            font.setPixelSize(font_size)
            font_metrics = QFontMetrics(font)
            longest_width = max(
                (font_metrics.horizontalAdvance(text) for text in texts),
                default=0,
            )

        self.subtitle_label.setFont(font)
        self.subtitle_label.setWordWrap(False)
        self.subtitle_label._update_scroll_state(reset=True)
        self.subtitle_label.setMinimumHeight(28)
        self.subtitle_label.setMaximumHeight(40)
        self._dock_subtitle_height = self._dock_subtitle_base_height
        dock_animation = self._subtitle_dock_anim
        animation_target = (
            round(float(dock_animation.endValue()))
            if dock_animation is not None
            else None
        )
        if (
            self.subtitle_enabled
            and self.subtitle_row_widget.isVisible()
            and self.player_dock.height() != self._dock_subtitle_height
            and animation_target != self._dock_subtitle_height
        ):
            self._animate_subtitle_dock(True)

    def _apply_subtitle_cues(
        self,
        cues: list[tuple[float, float, str]],
        session_id: int,
        track_token: str,
        request_token: int,
    ):
        with self._subtitle_lock:
            if (
                session_id != self.session_id
                or track_token != self._subtitle_track_token
                or request_token != self._subtitle_request_token
                or not self.subtitle_enabled
            ):
                return
            self.subtitle_cues = cues
            self._subtitle_cue_starts = [cue[0] for cue in cues]
            self._subtitle_error_text = "" if cues else "No caption text came back for this language."
        self._refit_subtitle_layout()
        self._update_subtitle_caption()

    def _set_subtitle_display_text(self, text: str, immediate: bool = False):
        if text == self.subtitle_label.text():
            return
        if not text and self._subtitle_exit_animating and not immediate:
            return
        if self._subtitle_text_anim is not None:
            old_animation = self._subtitle_text_anim
            self._subtitle_text_anim = None
            old_animation.stop()
            old_animation.deleteLater()
        self._subtitle_exit_animating = False
        if not text and self.subtitle_scrolling_enabled and not immediate:
            start_opacity = self._subtitle_opacity_effect.opacity()
            start_offset = self.subtitle_label.entry_offset()
            self._subtitle_exit_animating = True
            animation = QVariantAnimation(self)
            animation.setDuration(140)
            animation.setStartValue(0.0)
            animation.setEndValue(1.0)
            animation.setEasingCurve(QEasingCurve.Type.OutCubic)

            def animate_disappearance(value):
                progress = float(value)
                self._subtitle_opacity_effect.setOpacity(start_opacity * (1.0 - progress))
                self.subtitle_label.set_entry_offset(
                    start_offset + (-14.0 - start_offset) * progress
                )

            def finish_disappearance():
                if self._subtitle_text_anim is not animation:
                    return
                self.subtitle_label.setText("")
                self.subtitle_label.set_entry_offset(0.0)
                self._subtitle_opacity_effect.setOpacity(1.0)
                self._subtitle_exit_animating = False
                self._subtitle_text_anim = None
                animation.deleteLater()

            animation.valueChanged.connect(animate_disappearance)
            animation.finished.connect(finish_disappearance)
            self._subtitle_text_anim = animation
            animation.start()
            return
        self.subtitle_label.setText(text)
        if not text or not self.subtitle_scrolling_enabled:
            self.subtitle_label.set_entry_offset(0.0)
            self._subtitle_opacity_effect.setOpacity(1.0)
            return
        self._subtitle_opacity_effect.setOpacity(0.25)
        self.subtitle_label.set_entry_offset(14.0)
        animation = QVariantAnimation(self)
        animation.setDuration(140)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        def animate_caption(value):
            progress = float(value)
            self._subtitle_opacity_effect.setOpacity(0.25 + 0.75 * progress)
            self.subtitle_label.set_entry_offset(14.0 * (1.0 - progress))

        def finish_caption():
            if self._subtitle_text_anim is not animation:
                return
            self._subtitle_opacity_effect.setOpacity(1.0)
            self.subtitle_label.set_entry_offset(0.0)
            self._subtitle_text_anim = None
            animation.deleteLater()

        animation.valueChanged.connect(animate_caption)
        animation.finished.connect(finish_caption)
        self._subtitle_text_anim = animation
        animation.start()

    def set_subtitle_scrolling_enabled(self, enabled: bool):
        self.subtitle_scrolling_enabled = bool(enabled)
        self.subtitle_label.set_entry_offset(0.0)
        if self._subtitle_text_anim is not None:
            old_animation = self._subtitle_text_anim
            self._subtitle_text_anim = None
            old_animation.stop()
            old_animation.deleteLater()
        self._subtitle_exit_animating = False
        self._subtitle_opacity_effect.setOpacity(1.0)

    def _update_subtitle_caption(self):
        with self._subtitle_lock:
            if not self.subtitle_enabled:
                text = ""
            elif self._subtitle_error_text:
                text = self._subtitle_error_text
            elif not self.subtitle_cues:
                text = ""
            else:
                cues = self.subtitle_cues
                starts = self._subtitle_cue_starts
                position = self._get_smooth_elapsed()
                index = bisect_right(starts, position) - 1
                text = ""
                if index >= 0 and cues[index][0] <= position < cues[index][1]:
                    text = cues[index][2]
        if text != self.subtitle_label.text():
            self._set_subtitle_display_text(text)
            self.subtitle_label.setToolTip(text or "Current subtitle")

    def _animate_subtitle_dock(self, expanded: bool, immediate: bool = False):
        if not hasattr(self, "player_dock"):
            return
        if self._subtitle_dock_anim is not None:
            self._subtitle_dock_anim.stop()
            self._subtitle_dock_anim = None
        target = self._dock_subtitle_height if expanded else self._dock_base_height
        if expanded:
            self.subtitle_row_widget.setVisible(True)
        if immediate:
            self.player_dock.setFixedHeight(target)
            if not expanded:
                self.subtitle_row_widget.setVisible(False)
            return
        start = self.player_dock.height() or self._dock_base_height
        if start == target:
            if not expanded:
                self.subtitle_row_widget.setVisible(False)
            return
        animation = QVariantAnimation(self)
        animation.setDuration(240)
        animation.setStartValue(float(start))
        animation.setEndValue(float(target))
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.valueChanged.connect(
            lambda value: self.player_dock.setFixedHeight(int(round(float(value))))
        )
        animation.finished.connect(
            lambda: (
                self.subtitle_row_widget.setVisible(False)
                if not expanded and not self.subtitle_enabled
                else None
            )
        )
        self._subtitle_dock_anim = animation
        animation.start()

    def _resolve_direct_audio_stream(self, video_id: str, use_cookies: bool = True) -> dict | None:
        ck_snap = _create_cookie_snapshot() if use_cookies else None
        try:
            opts = {
                "quiet": True,
                "no_warnings": True,
                "noplaylist": True,
                "skip_download": True,
                "format": "bestaudio/best",
                "retries": 3,
                "extractor_retries": 3,
            }
            if ck_snap:
                opts["cookiefile"] = ck_snap
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(
                    f"https://www.youtube.com/watch?v={video_id}",
                    download=False,
                )
            if not isinstance(info, dict):
                return None
            stream_url = info.get("url")
            headers = info.get("http_headers") or {}
            if not stream_url and info.get("requested_formats"):
                for fmt in info["requested_formats"]:
                    if fmt and fmt.get("url"):
                        stream_url = fmt["url"]
                        headers = fmt.get("http_headers") or headers
                        break
            if isinstance(stream_url, str) and stream_url.startswith(("http://", "https://")):
                return {
                    "is_live": bool(info.get("is_live") or info.get("live_status") == "is_live"),
                    "live_start_ts": info.get("release_timestamp") or info.get("timestamp"),
                    "url": stream_url,
                    "http_headers": headers if isinstance(headers, dict) else {},
                    "duration": int(info.get("duration") or 0),
                }
        except Exception as e:
            print(f"[Direct stream resolve warning]: {e}")
        finally:
            _remove_temp_file(ck_snap)
        return None


    def _mark_watched_async(self, video_id: str, mix_playlist_id: str | None = None):
        if not os.path.exists(COOKIES_FILE):
            return

        def worker():
            ck_snap = _create_cookie_snapshot()
            if not ck_snap:
                return
            try:
                opts = {
                    "quiet": True,
                    "no_warnings": True,
                    "skip_download": True,
                "ignore_no_formats_error": True,
                    "mark_watched": True,
                    "cookiefile": ck_snap,
                }
                watch_url = f"https://www.youtube.com/watch?v={video_id}"
                if mix_playlist_id:
                    watch_url += f"&list={mix_playlist_id}"
                with yt_dlp.YoutubeDL(opts) as ydl:
                    ydl.extract_info(watch_url, download=False)
            except Exception as e:
                print(f"[History sync warning]: {e}")
            finally:
                _remove_temp_file(ck_snap)

        threading.Thread(target=worker, daemon=True).start()

    def _merge_mix_result(self, res: dict, my_session: int, anchor_video_id: str | None = None):
        if my_session != self.session_id:
            return
        if res.get("playlist_id"):
            self.mix_playlist_id = res["playlist_id"]
        if res.get("mix_title"):
            self.mix_title = res["mix_title"]
        if res.get("continuation"):
            self.mix_continuation = res["continuation"]
        if res.get("automix"):
            self.automix_info = res["automix"]

        mix_items = res.get("mix_items") or res.get("rec_items") or []
        if not mix_items:
            return

        anchor_pos = -1
        if anchor_video_id:
            for idx_m, m_item in enumerate(mix_items):
                if m_item.get("id") == anchor_video_id:
                    anchor_pos = idx_m
                    break

        cur_q_idx = -1
        if anchor_video_id and self.mix_queue:
            for idx_q, q_item in enumerate(self.mix_queue):
                if q_item.get("id") == anchor_video_id:
                    cur_q_idx = idx_q
                    break

        if cur_q_idx >= 0:
            kept_prefix = self.mix_queue[: cur_q_idx + 1]
            kept_ids = {x["id"] for x in kept_prefix if x.get("id")}
            fresh_tail = mix_items[anchor_pos + 1 :] if anchor_pos >= 0 else mix_items
            filtered_tail = []
            for item in fresh_tail:
                vid = item.get("id")
                if vid and vid not in kept_ids:
                    filtered_tail.append(item)
                    kept_ids.add(vid)
            self.mix_queue = kept_prefix + filtered_tail
        else:
            existing_ids = {x["id"] for x in self.mix_queue if x.get("id")}
            for item in mix_items:
                if item.get("id") and item["id"] not in existing_ids:
                    self.mix_queue.append(item)
                    existing_ids.add(item["id"])
            if anchor_pos > 0:
                for prev_item in self.mix_queue[:anchor_pos]:
                    if prev_item.get("id"):
                        self.played_ids.add(prev_item["id"])

        def update_ui():
            if my_session != self.session_id:
                return
            tab_prefix = "Mix Queue" if self.is_mix_mode else "Up Next"
            self.tab_queue_btn.setText(f"{tab_prefix} ({len(self.mix_queue)})")
            if self.list_mode == "queue":
                self.show_mix_queue_view()

        self._run_on_ui(update_ui)

    def _sync_mix_queue_async(self, current_vid: str, my_session: int, start_radio: bool = False):
        def worker():
            if my_session != self.session_id:
                return

            if not self.is_mix_mode:
                res = fetch_youtube_autoplay(current_vid)
                if my_session != self.session_id:
                    return
                recs = [r for r in (res.get("rec_items") or []) if r.get("id") and r["id"] not in self.played_ids]
                if recs:
                    self.mix_queue = recs

                    def update_autoplay_ui():
                        if my_session != self.session_id:
                            return
                        self.tab_queue_btn.setText(f"Up Next ({len(self.mix_queue)})")
                        if self.list_mode == "queue":
                            self.show_mix_queue_view()

                    self._run_on_ui(update_autoplay_ui)
                return

            res = fetch_youtube_mix(
                current_video_id=current_vid,
                mix_playlist_id=self.mix_playlist_id,
                mix_index=self.mix_index,
                start_radio=start_radio,
                mix_params=self.mix_params,
            )
            if not res.get("mix_items") and self.mix_continuation:
                res = fetch_youtube_mix(
                    current_video_id=current_vid,
                    mix_playlist_id=self.mix_playlist_id,
                    continuation=self.mix_continuation,
                )
            self._merge_mix_result(res, my_session, anchor_video_id=current_vid)

        threading.Thread(target=worker, daemon=True).start()

    def _pick_next_from_queue_or_fetch(self, current_vid: str, my_session: int) -> dict | None:
        def pick_from_list(candidates: list[dict], start_after_vid: str | None = None) -> dict | None:
            start_idx = 0
            if start_after_vid:
                for i, c in enumerate(candidates):
                    if c.get("id") == start_after_vid:
                        start_idx = i + 1
                        break
            for item in candidates[start_idx:]:
                if item.get("id") and item["id"] not in self.played_ids:
                    return item
            for item in candidates[:start_idx]:
                if item.get("id") and item["id"] not in self.played_ids:
                    return item
            return None

        if not self.is_mix_mode:
            if self.mix_queue:
                chosen = pick_from_list(self.mix_queue, start_after_vid=current_vid)
                if chosen:
                    return chosen
            res = fetch_youtube_autoplay(current_vid)
            recs = res.get("rec_items") or []
            if recs:
                self.mix_queue = recs
            return pick_from_list(recs)

        if self.mix_queue:
            chosen = pick_from_list(self.mix_queue, start_after_vid=current_vid)
            if chosen:
                if chosen.get("mix_index"):
                    self.mix_index = chosen["mix_index"]
                if chosen.get("mix_params"):
                    self.mix_params = chosen["mix_params"]
                return chosen

        if self.mix_continuation:
            res = fetch_youtube_mix(
                current_video_id=current_vid,
                mix_playlist_id=self.mix_playlist_id,
                continuation=self.mix_continuation,
            )
            if res.get("continuation") == self.mix_continuation:
                self.mix_continuation = None
            self._merge_mix_result(res, my_session)
            chosen = pick_from_list(res.get("mix_items") or [])
            if chosen:
                if chosen.get("mix_index"):
                    self.mix_index = chosen["mix_index"]
                if chosen.get("mix_params"):
                    self.mix_params = chosen["mix_params"]
                return chosen

        seed_plist = (self.automix_info or {}).get("playlist_id") or self.mix_playlist_id or f"RD{current_vid}"
        seed_params = (self.automix_info or {}).get("params") or self.mix_params or "wAEB"
        self.automix_info = None
        res = fetch_youtube_mix(
            current_video_id=current_vid,
            mix_playlist_id=seed_plist,
            start_radio=True,
            mix_params=seed_params,
        )
        self._merge_mix_result(res, my_session)
        pool = (res.get("mix_items") or []) or (res.get("rec_items") or [])
        chosen = pick_from_list(pool)
        if chosen:
            if chosen.get("mix_index"):
                self.mix_index = chosen["mix_index"]
            if chosen.get("mix_params"):
                self.mix_params = chosen["mix_params"]
        return chosen

    def _build_mpv_command(
        self,
        video_id: str,
        track_pipe: str,
        resume_pos: float,
        ytdl_wrapper: str | None,
        cookie_snapshot: str | None,
        direct_stream: dict | None = None,
    ) -> list[str]:
        mpv_cmd = [
            _find_mpv_executable(),
            "--no-video",
            "--no-terminal",
            "--msg-level=all=error,ytdl_hook=warn",
            "--cache=yes",
            "--cache-on-disk=no",
            "--demuxer-max-bytes=32MiB",
            "--demuxer-max-back-bytes=16MiB",
            "--demuxer-readahead-secs=60",
            "--audio-buffer=0.2",
            "--audio-fallback-to-null=yes",
            "--network-timeout=20",
            "--stream-lavf-o=reconnect=1,reconnect_streamed=1,reconnect_on_network_error=1,reconnect_delay_max=5",
            f"--volume={self.volume}",
            f"--loop-file={'inf' if self.repeat_enabled else 'no'}",
            f"--input-ipc-server={track_pipe}",
        ]
        if resume_pos > 2.0:
            mpv_cmd.append(f"--start=+{resume_pos:.2f}")

        if direct_stream and direct_stream.get("url"):
            mpv_cmd.append("--ytdl=no")
            headers = direct_stream.get("http_headers") or {}
            ua = headers.get("User-Agent") or USER_AGENT
            mpv_cmd.append(f"--user-agent={ua}")
            referer = headers.get("Referer")
            if referer:
                mpv_cmd.append(f"--referrer={referer}")
            extra_headers = []
            for hk, hv in headers.items():
                if hk.lower() in ("user-agent", "referer"):
                    continue
                if isinstance(hv, str) and "," not in hv and "\r" not in hv and "\n" not in hv:
                    extra_headers.append(f"{hk}: {hv}")
            if extra_headers:
                mpv_cmd.append(f"--http-header-fields={','.join(extra_headers)}")
            mpv_cmd.append(direct_stream["url"])
        else:
            mpv_cmd.append("--ytdl=yes")
            mpv_cmd.append("--ytdl-format=bestaudio/best")
            raw_opts = "no-playlist=,retries=5,fragment-retries=5,extractor-retries=3"
            if ytdl_wrapper and os.path.exists(ytdl_wrapper):
                mpv_cmd.append(f"--ytdl-raw-options={raw_opts}")
                mpv_cmd.append(f"--script-opts=ytdl_hook-ytdl_path={ytdl_wrapper.replace(chr(92), '/')}")
            else:
                if cookie_snapshot and "," not in cookie_snapshot:
                    raw_opts += f",cookies={cookie_snapshot.replace(chr(92), '/')}"
                mpv_cmd.append(f"--ytdl-raw-options={raw_opts}")
            mpv_cmd.append(f"https://www.youtube.com/watch?v={video_id}")
        return mpv_cmd


    def _write_mpv_error_log(
        self,
        video_id: str,
        attempt: int,
        rc: int | None,
        end_file_reason: str | None,
        end_file_error: str | None,
        stalled_out: bool,
        stderr_lines: list[str],
    ) -> str:
        log_dir = DATA_DIR if "DATA_DIR" in globals() else APP_DIR
        try:
            with open(os.path.join(log_dir, "mpv_last_error.log"), "w", encoding="utf-8") as lf:
                lf.write(
                    f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] video={video_id} "
                    f"attempt={attempt} rc={rc} end_reason={end_file_reason} "
                    f"file_error={end_file_error} stalled={stalled_out}" + chr(10)
                )
                if stderr_lines:
                    lf.write(chr(10).join(stderr_lines) + chr(10))
        except Exception:
            pass

        err_hits = [ln for ln in stderr_lines if "ERROR:" in ln]
        if err_hits:
            return err_hits[-1][:95]
        if end_file_error:
            return f"mpv stream error: {end_file_error}"[:95]
        if stalled_out:
            return "Audio stream stalled"
        if stderr_lines:
            return stderr_lines[-1][:95]
        return f"mpv exited (code {rc})"

    def _playback_loop(
        self,
        initial_target: str,
        my_session: int,
        initial_prefilled: dict | None = None,
        initial_start_radio: bool = False,
        initial_resolve_as_mix: bool = False,
    ):
        next_target: str | None = initial_target
        prefilled: dict | None = initial_prefilled
        start_radio = initial_start_radio
        resolve_as_mix = initial_resolve_as_mix
        consecutive_track_failures = 0

        while next_target and not self.stop_requested and my_session == self.session_id:
            self._interrupt_event.clear()
            just_synced_mix = False
            try:
                if resolve_as_mix and self.mix_playlist_id:
                    resolve_as_mix = False
                    seed_vid, _, _, _, url_idx = extract_video_and_mix_id(next_target)
                    if not seed_vid:
                        seed_vid = _seed_vid_from_rd_playlist(self.mix_playlist_id)
                    if seed_vid:
                        next_target = f"https://www.youtube.com/watch?v={seed_vid}"
                        def _bg_fetch_mix(sv=seed_vid, pid=self.mix_playlist_id, idx=(self.mix_index or url_idx), mp=self.mix_params, sess=my_session):
                            try:
                                r = fetch_youtube_mix(current_video_id=sv, mix_playlist_id=pid, mix_index=idx, start_radio=True, mix_params=mp)
                                items = (r.get("mix_items") or r.get("rec_items") or []) if isinstance(r, dict) else []
                                if not items and sv and pid != f"RD{sv}":
                                    r = fetch_youtube_mix(current_video_id=sv, mix_playlist_id=f"RD{sv}", mix_index=0, start_radio=True, mix_params=None)
                                    items = (r.get("mix_items") or r.get("rec_items") or []) if isinstance(r, dict) else []
                                if not items and sv:
                                    ap = fetch_youtube_autoplay(sv)
                                    items = (ap.get("rec_items") or []) if isinstance(ap, dict) else []
                                    r = {"mix_items": items, "rec_items": items, "mix_title": self.mix_title or "YouTube Mix", "playlist_id": pid}
                                elif isinstance(r, dict) and not r.get("mix_items") and items:
                                    r["mix_items"] = items
                                if sess == self.session_id and items:
                                    def _apply_mix_ui(res_obj=r):
                                        if sess != self.session_id:
                                            return
                                        self._merge_mix_result(res_obj, sess, anchor_video_id=sv)
                                        if not self.mix_queue:
                                            self.mix_queue = list(res_obj.get("mix_items") or [])
                                        self.tab_queue_btn.setText(f"Mix Queue ({len(self.mix_queue)})")
                                        if self.list_mode == "queue":
                                            self.show_mix_queue_view()
                                    self._run_on_ui(_apply_mix_ui)
                            except Exception as _mix_err:
                                print(f"[Mix queue background error]: {_mix_err}")
                        threading.Thread(target=_bg_fetch_mix, daemon=True).start()
                        just_synced_mix = False
                    else:
                        self._run_on_ui(lambda s=my_session: self.status_label.setText("Loading YouTube Mix tracks...") if s == self.session_id else None)
                        res = fetch_youtube_mix(current_video_id=None, mix_playlist_id=self.mix_playlist_id, mix_index=self.mix_index or url_idx, start_radio=False, mix_params=self.mix_params)
                        self._merge_mix_result(res, my_session, anchor_video_id=None)
                        just_synced_mix = bool(self.mix_queue)
                        if self.mix_queue and self.mix_queue[0].get("id"):
                            next_target = f"https://www.youtube.com/watch?v={self.mix_queue[0]['id']}"
                    if self.mix_queue:
                        matched = next((q for q in self.mix_queue if q.get("id") == seed_vid), None) if seed_vid else None
                        track = matched or self.mix_queue[0]
                        start_radio = False
                    else:
                        track = self._resolve_metadata(next_target)
                elif prefilled and prefilled.get("id"):
                    track = prefilled
                    prefilled = None
                else:
                    prefilled = None
                    self._run_on_ui(
                        lambda s=my_session: (
                            self.status_label.setText("Resolving track info...")
                            if s == self.session_id
                            else None
                        )
                    )
                    track = self._resolve_metadata(next_target)
            except Exception as e:
                clean_err = re.sub(chr(27) + r"\[[0-9;]*m", "", str(e))[:65]
                self._run_on_ui(
                    lambda err=clean_err, s=my_session: (
                        self.status_label.setText(f"Error: {err}")
                        if s == self.session_id
                        else None
                    )
                )
                break

            if not track or self.stop_requested or my_session != self.session_id:
                break

            if self.is_mix_mode and not self.mix_playlist_id:
                self.mix_playlist_id = f"RD{track['id']}"

            self.current_video_id = track["id"]
            is_live_track = bool(track.get("is_live"))
            live_start_ts = track.get("live_start_ts")
            if is_live_track and live_start_ts is None:
                _det_live, _det_ts = _fetch_live_stream_details(track["id"])
                is_live_track = is_live_track or _det_live
                live_start_ts = _det_ts
            self.current_is_live = is_live_track
            self.live_start_timestamp = float(live_start_ts) if live_start_ts else None
            self._live_at_edge = True
            self._live_dvr_min = 0.0
            self._live_dvr_max = 0.0
            self._live_edge_lag = 0.0
            self._live_has_seekable_range = False
            self._live_has_mpv_duration = False
            self._live_behind_sec = 0.0
            self._live_jump_guard_until = 0.0
            self.current_duration = 0 if is_live_track else int(track.get("duration") or 0)
            self.current_elapsed = 0.0
            self._last_rendered_sec = -1
            self._sync_smooth_clock(0.0, running=False)
            self._clock_resolution_pending = False
            self.played_ids.add(track["id"])
            if not self.play_history or self.play_history[-1].get("id") != track["id"]:
                self.play_history = (self.play_history + [track])[-100:]

            subtitle_track_token = uuid.uuid4().hex
            with self._mpv_lock:
                if my_session != self.session_id:
                    break
                with self._subtitle_lock:
                    self._subtitle_track_token = subtitle_track_token
                    self._subtitle_request_token += 1

            dur_str = format_time(self.current_duration) if self.current_duration else "Audio"
            mode_tag = (
                (self.mix_title or f"YouTube Mix ({self.mix_playlist_id})")
                if self.is_mix_mode
                else "Up Next Autoplay"
            )

            def update_now_playing(t=track, d=dur_str, m=mode_tag, s=my_session, st=subtitle_track_token):
                if s != self.session_id:
                    return
                self._reset_subtitles_for_track(s, t["id"], st)
                self._set_dock_paused_hidden(False)
                self.pause_btn.set_icon_kind("play" if self.desired_paused else "pause")
                self.title_label.setText(t["title"])
                self.meta_label.setText(f"{t['channel']}  \u00b7  {m}")
                self.open_yt_btn.setEnabled(True)
                self.elapsed_label.setText("0:00")
                self.duration_label.setText(d)
                if self.current_is_live:
                    self._set_live_indicator_state(True, True)
                else:
                    self._set_live_indicator_state(False, True)
                    if self.current_duration > 0:
                        self.seek_slider.set_range(0, self.current_duration)
                        self.seek_slider.set_seek_enabled(True)
                        self.seek_slider.set_value(0)
                    else:
                        self.seek_slider.set_seek_enabled(False)
                        self.seek_slider.set_value(0)
                self.status_label.setText(
                    "Paused" if self.desired_paused else "Starting YouTube audio-only stream..."
                )
                self._highlight_active_result(t["id"])

            self._run_on_ui(update_now_playing)
            self._load_thumbnail_async(track["id"], my_session)

            if not just_synced_mix:
                self._sync_mix_queue_async(track["id"], my_session, start_radio=start_radio)
            start_radio = False

            ytdl_wrapper = _ensure_static_ytdl_wrapper()
            listened = 0.0
            marked = False
            resume_pos = 0.0
            prev_premature_eof_pos: float | None = None
            track_succeeded = False
            was_skipped = False
            last_err_msg = ""
            max_attempts = MAX_TRACK_RETRIES + 1

            for attempt in range(1, max_attempts + 1):
                if self.stop_requested or my_session != self.session_id:
                    break
                if self.skip_requested:
                    was_skipped = True
                    self.skip_requested = False
                    break

                use_cookies = attempt in (1, 2)
                use_direct_fallback = attempt in (2, 3)
                direct_stream = None
                cookie_snapshot = None

                if use_direct_fallback:
                    self._run_on_ui(
                        lambda a=attempt, s=my_session: (
                            self.status_label.setText(
                                f"Resolving fresh audio stream (retry {a - 1}/{MAX_TRACK_RETRIES})..."
                            )
                            if s == self.session_id
                            else None
                        )
                    )
                    direct_stream = self._resolve_direct_audio_stream(track["id"], use_cookies=use_cookies)
                    if direct_stream:
                        ds_live = bool(direct_stream.get("is_live"))
                        ds_ts = direct_stream.get("live_start_ts")
                        if ds_live or self.current_is_live:
                            self.current_is_live = True
                            if ds_ts:
                                self.live_start_timestamp = float(ds_ts)
                            elif self.live_start_timestamp is None:
                                _, fetched_ts = _fetch_live_stream_details(track["id"])
                                if fetched_ts:
                                    self.live_start_timestamp = float(fetched_ts)
                            self._run_on_ui(
                                lambda s=my_session: self._set_live_indicator_state(True) if s == self.session_id else None
                            )
                    if direct_stream and direct_stream.get("duration") and not self.current_duration and not self.current_is_live:
                        self.current_duration = int(direct_stream["duration"])
                        self._run_on_ui(
                            lambda d=self.current_duration, s=my_session: (
                                (
                                    self.duration_label.setText(format_time(d)),
                                    self.seek_slider.set_range(0, d),
                                    self.seek_slider.set_seek_enabled(True),
                                )
                                if s == self.session_id
                                else None
                            )
                        )

                if not direct_stream and use_cookies:
                    cookie_snapshot = _create_cookie_snapshot()

                if self.stop_requested or my_session != self.session_id:
                    _remove_temp_file(cookie_snapshot)
                    break

                track_pipe = fr"\\.\pipe\youtube_audio_v3_mpv_{os.getpid()}_{my_session}_{attempt}_{uuid.uuid4().hex[:6]}"
                self.current_mpv_pipe = track_pipe

                mpv_cmd = self._build_mpv_command(
                    video_id=track["id"],
                    track_pipe=track_pipe,
                    resume_pos=resume_pos,
                    ytdl_wrapper=ytdl_wrapper,
                    cookie_snapshot=cookie_snapshot,
                    direct_stream=direct_stream,
                )

                proc_env = os.environ.copy()
                if cookie_snapshot:
                    proc_env["YTAUDIO_COOKIES"] = cookie_snapshot
                else:
                    proc_env.pop("YTAUDIO_COOKIES", None)

                creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                stderr_buf: deque[str] = deque(maxlen=250)
                stderr_thread = None
                proc = None

                try:
                    proc = subprocess.Popen(
                        mpv_cmd,
                        cwd=APP_DIR,
                        env=proc_env,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.PIPE,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        creationflags=creation_flags,
                    )
                except FileNotFoundError:
                    _remove_temp_file(cookie_snapshot)
                    last_err_msg = "mpv.exe not found in PATH"
                    break
                except Exception as e:
                    _remove_temp_file(cookie_snapshot)
                    last_err_msg = str(e)[:95]
                    if attempt < max_attempts:
                        if not self._sleep_interruptible(1.5, my_session):
                            if self.skip_requested:
                                was_skipped = True
                                self.skip_requested = False
                            break
                        continue
                    break

                def _drain_stderr(pipe_obj=proc.stderr, target_buf=stderr_buf):
                    if not pipe_obj:
                        return
                    try:
                        for raw_line in pipe_obj:
                            cleaned = raw_line.strip()
                            if cleaned:
                                target_buf.append(cleaned)
                    except Exception:
                        pass
                    finally:
                        try:
                            pipe_obj.close()
                        except Exception:
                            pass

                stderr_thread = threading.Thread(target=_drain_stderr, daemon=True)
                stderr_thread.start()

                if self.stop_requested or my_session != self.session_id:
                    self._terminate_proc_tree(proc)
                    _remove_temp_file(cookie_snapshot)
                    break

                with self._mpv_lock:
                    if my_session == self.session_id and not self.stop_requested:
                        _assign_proc_to_kill_job(proc)
                        self.mpv_proc = proc
                        proc_is_current = True
                    else:
                        proc_is_current = False
                if not proc_is_current:
                    self._terminate_proc_tree(proc)
                    _remove_temp_file(cookie_snapshot)
                    break

                self.is_buffering = False
                self._pending_pause_req_id = None

                audio_started = False
                last_valid_pos = resume_pos
                end_file_reason: str | None = None
                end_file_error: str | None = None
                stalled_out = False
                stall_elapsed = 0.0
                last_listen_tick = time.monotonic()

                def on_mpv_event(msg: dict, s=my_session):
                    nonlocal audio_started, last_valid_pos, end_file_reason, end_file_error
                    if s != self.session_id or self.stop_requested:
                        return

                    if "request_id" in msg and msg["request_id"] == self._pending_pause_req_id:
                        self._pending_pause_req_id = None
                        return

                    ev = msg.get("event")
                    if ev == "_ipc_connected":
                        self.send_mpv_cmd(
                            ["set_property", "loop-file", "inf" if self.repeat_enabled else "no"]
                        )
                        if self.desired_paused:
                            req_id = self.send_mpv_cmd(["set_property", "pause", True])
                            if req_id is not None:
                                self._pending_pause_req_id = req_id
                        return

                    if ev == "end-file":
                        end_file_reason = msg.get("reason")
                        end_file_error = msg.get("file_error")
                        return

                    if ev != "property-change":
                        return

                    name = msg.get("name")
                    val = msg.get("data")

                    if name in ("seekable-ranges", "demuxer-cache-state") and self.current_is_live:
                        raw_ranges = val if name == "seekable-ranges" else (val.get("seekable-ranges") if isinstance(val, dict) else None)
                        if isinstance(raw_ranges, list):
                            valid_ranges = [
                                (float(r["start"]), float(r["end"]))
                                for r in raw_ranges
                                if isinstance(r, dict)
                                and isinstance(r.get("start"), (int, float))
                                and isinstance(r.get("end"), (int, float))
                                and float(r["end"]) > float(r["start"])
                            ]
                            if valid_ranges:
                                r_min = min(a for a, _ in valid_ranges)
                                r_max = max(b for _, b in valid_ranges)
                                self._live_has_seekable_range = True
                                self._update_live_seek_bounds(r_min, r_max)
                                dvr_min = self._live_dvr_min
                                s_max = self._get_live_slider_max()
                                can_scrub = (self._live_dvr_max - dvr_min) >= 5.0

                                def _apply_live_ranges(dmin=dvr_min, smax=s_max, scrub=can_scrub):
                                    if s != self.session_id:
                                        return
                                    self.seek_slider.set_seek_enabled(scrub)
                                    self.seek_slider.set_range(dmin, smax)
                                    if self._live_at_edge and not self.is_seeking:
                                        self.seek_slider.set_value(smax)

                                self._run_on_ui(_apply_live_ranges)

                    elif name == "time-pos" and isinstance(val, (int, float)):
                        if self.current_is_live:
                            pos_f = float(val)
                            if pos_f > self._live_dvr_max:
                                self._live_dvr_max = pos_f
                            in_guard = time.time() < self._live_jump_guard_until
                            seeking = self.is_seeking
                            if self._live_at_edge and not seeking and not in_guard and self._live_dvr_max >= pos_f:
                                raw_lag = self._live_dvr_max - pos_f
                                if raw_lag <= 30.0:
                                    self._live_edge_lag = raw_lag
                            dvr_min = self._live_dvr_min
                            s_max = self._get_live_slider_max()
                            can_scrub = (self._live_dvr_max - dvr_min) >= 5.0
                            if not in_guard and not seeking and s_max > dvr_min:
                                behind = max(0.0, s_max - pos_f)
                                if not self._live_at_edge:
                                    if behind <= 4.0:
                                        self._live_at_edge = True
                                        self._live_behind_sec = 0.0
                                    else:
                                        self._live_behind_sec = behind
                            at_edge = self._live_at_edge
                            behind_sec = self._live_behind_sec

                            def _apply_live_pos(
                                dmin=dvr_min,
                                smax=s_max,
                                pf=pos_f,
                                edge=at_edge,
                                bsec=behind_sec,
                                guard=in_guard,
                                sk=seeking,
                                scrub=can_scrub,
                            ):
                                if s != self.session_id:
                                    return
                                self.seek_slider.set_seek_enabled(scrub)
                                self.seek_slider.set_range(dmin, smax)
                                if not guard and not sk:
                                    if edge:
                                        self.elapsed_label.setVisible(False)
                                        self.seek_slider.set_value(smax)
                                        if hasattr(self, "live_indicator"):
                                            self.live_indicator.set_live_state(True, True)
                                    else:
                                        self.elapsed_label.setVisible(True)
                                        self.elapsed_label.setText(f"-{format_time(int(bsec))}")
                                        self.seek_slider.set_value(max(dmin, min(smax, pf)))
                                        if hasattr(self, "live_indicator"):
                                            self.live_indicator.set_live_state(True, False)

                            self._run_on_ui(_apply_live_pos)
                        real_pos = float(val)
                        if real_pos >= 0:
                            last_valid_pos = real_pos
                        if not audio_started and real_pos > 0:
                            audio_started = True
                            if not self.is_paused:
                                self._run_on_ui(
                                    lambda: (
                                        self.status_label.setText("Playing (Audio-Only)")
                                        if s == self.session_id
                                        else None
                                    )
                                )
                        if abs(real_pos - self._get_smooth_elapsed()) > 0.6 or not self._clock_running:
                            self._sync_smooth_clock(
                                real_pos,
                                running=(audio_started and not self.is_paused and not self.is_buffering),
                            )

                    elif name == "duration" and isinstance(val, (int, float)) and val > 0:
                        if self.current_is_live:
                            self._live_has_mpv_duration = True
                            self._update_live_seek_bounds(None, float(val))
                            dvr_min = self._live_dvr_min
                            s_max = self._get_live_slider_max()
                            can_scrub = (self._live_dvr_max - dvr_min) >= 5.0

                            def _apply_live_dur(dmin=dvr_min, smax=s_max, scrub=can_scrub):
                                if s != self.session_id:
                                    return
                                self.seek_slider.set_range(dmin, smax)
                                self.seek_slider.set_seek_enabled(scrub)
                                if self._live_at_edge and not self.is_seeking:
                                    self.seek_slider.set_value(smax)

                            self._run_on_ui(_apply_live_dur)
                            return
                        d_int = int(val)
                        if d_int != self.current_duration:
                            self.current_duration = d_int
                            self._run_on_ui(
                                lambda d=d_int: (
                                    (
                                        self.duration_label.setText(format_time(d)),
                                        self.seek_slider.set_range(0, d),
                                        self.seek_slider.set_seek_enabled(True),
                                    )
                                    if s == self.session_id
                                    else None
                                )
                            )

                    elif name == "pause" and isinstance(val, bool):
                        if self._pending_pause_req_id is None and val != self.is_paused:
                            self.is_paused = val
                            self.desired_paused = val
                            self._sync_smooth_clock(
                                self._get_smooth_elapsed(),
                                running=(audio_started and not val and not self.is_buffering),
                            )
                            self._run_on_ui(
                                lambda p=val: (
                                    (
                                        self.pause_btn.set_icon_kind("play" if p else "pause"),
                                        self.status_label.setText(
                                            "Paused"
                                            if p
                                            else ("Buffering audio..." if self.is_buffering else "Playing (Audio-Only)")
                                        ),
                                    )
                                    if s == self.session_id
                                    else None
                                )
                            )

                    elif name == "core-idle" and isinstance(val, bool):
                        self.is_buffering = val and not self.is_paused and audio_started
                        self._sync_smooth_clock(
                            self._get_smooth_elapsed(),
                            running=(audio_started and not self.is_paused and not val),
                        )
                        if audio_started and not self.is_paused:
                            status_txt = "Buffering audio..." if val else "Playing (Audio-Only)"
                            self._run_on_ui(
                                lambda txt=status_txt: (
                                    self.status_label.setText(txt) if s == self.session_id else None
                                )
                            )

                ipc = MpvIpcClient(track_pipe, on_mpv_event)
                with self._mpv_lock:
                    if (
                        my_session == self.session_id
                        and not self.stop_requested
                        and self.mpv_proc is proc
                    ):
                        self.mpv_ipc = ipc
                        ipc.start()
                        ipc_is_current = True
                    else:
                        ipc_is_current = False
                if not ipc_is_current:
                    ipc.close()
                    self._terminate_proc_tree(proc)
                    _remove_temp_file(cookie_snapshot)
                    break

                try:
                    while proc.poll() is None:
                        if self.stop_requested or my_session != self.session_id:
                            break
                        time.sleep(0.25)
                        now_mono = time.monotonic()
                        dt = now_mono - last_listen_tick
                        last_listen_tick = now_mono

                        if audio_started and not self.is_paused and not self.is_buffering:
                            stall_elapsed = 0.0
                            listened += dt
                            if not marked and listened >= WATCH_MARK_SECONDS:
                                marked = True
                                self._mark_watched_async(
                                    track["id"], self.mix_playlist_id if self.is_mix_mode else None
                                )
                        elif not self.is_paused:
                            stall_elapsed += dt
                            if stall_elapsed >= STALL_TIMEOUT_SECONDS:
                                stalled_out = True
                                self._terminate_proc_tree(proc)
                                break
                        else:
                            stall_elapsed = 0.0
                finally:
                    ipc.close()
                    with self._mpv_lock:
                        if self.mpv_ipc is ipc:
                            self.mpv_ipc = None
                        if self.mpv_proc is proc:
                            self.mpv_proc = None
                    if stderr_thread:
                        stderr_thread.join(timeout=0.5)
                    _remove_temp_file(cookie_snapshot)

                if self.stop_requested or my_session != self.session_id:
                    break

                if self.skip_requested:
                    was_skipped = True
                    self.skip_requested = False
                    break

                rc = proc.poll()
                premature_eof = (
                    audio_started
                    and self.current_duration >= 25
                    and 3.0 < last_valid_pos < (self.current_duration - 12.0)
                )
                if (
                    premature_eof
                    and rc == 0
                    and end_file_reason == "eof"
                    and prev_premature_eof_pos is not None
                    and abs(last_valid_pos - prev_premature_eof_pos) < 4.0
                ):
                    premature_eof = False

                spontaneous_exit = (
                    stalled_out
                    or (rc is not None and rc != 0)
                    or (end_file_reason == "error")
                    or premature_eof
                    or (self.repeat_enabled and end_file_reason != "stop")
                )

                if not spontaneous_exit:
                    track_succeeded = True
                    consecutive_track_failures = 0
                    break

                last_err_msg = self._write_mpv_error_log(
                    video_id=track["id"],
                    attempt=attempt,
                    rc=rc,
                    end_file_reason=end_file_reason,
                    end_file_error=end_file_error,
                    stalled_out=stalled_out,
                    stderr_lines=list(stderr_buf),
                )

                if premature_eof and rc == 0 and end_file_reason == "eof":
                    prev_premature_eof_pos = last_valid_pos

                if audio_started and last_valid_pos > 3.0:
                    resume_pos = max(0.0, last_valid_pos - 2.0)

                if attempt < max_attempts:
                    retry_num = attempt
                    delay_sec = min(4.0, 1.2 * attempt)
                    if resume_pos > 2.0:
                        retry_msg = (
                            f"Stream interrupted - resuming at {format_time(resume_pos)} "
                            f"(retry {retry_num}/{MAX_TRACK_RETRIES})..."
                        )
                    else:
                        retry_msg = f"mpv interrupted - retrying ({retry_num}/{MAX_TRACK_RETRIES})..."
                    self._run_on_ui(
                        lambda m=retry_msg, s=my_session: (
                            self.status_label.setText(m) if s == self.session_id else None
                        )
                    )
                    if not self._sleep_interruptible(delay_sec, my_session):
                        if self.skip_requested:
                            was_skipped = True
                            self.skip_requested = False
                        break
                    continue

                track_succeeded = False
                consecutive_track_failures += 1
                break

            if self.stop_requested or my_session != self.session_id:
                break

            if not track_succeeded and not was_skipped:
                has_queue_context = bool(self.is_mix_mode or self.mix_queue)
                if has_queue_context and consecutive_track_failures < MAX_CONSECUTIVE_TRACK_FAILURES:
                    skip_msg = f"Track error ({last_err_msg[:45]}) - skipping to next..."
                    self._run_on_ui(
                        lambda m=skip_msg, s=my_session: (
                            self.status_label.setText(m) if s == self.session_id else None
                        )
                    )
                    if not self._sleep_interruptible(1.2, my_session):
                        if self.stop_requested or my_session != self.session_id:
                            break
                        self.skip_requested = False
                else:
                    msg = last_err_msg or "mpv exited unexpectedly"
                    self._run_on_ui(
                        lambda m=msg, s=my_session: (
                            self.status_label.setText(f"Error: {m}")
                            if s == self.session_id
                            else None
                        )
                    )
                    break

            if self.prev_track_override:
                next_cand = self.prev_track_override
                self.prev_track_override = None
            else:
                self._run_on_ui(
                    lambda s=my_session: (
                        self.status_label.setText(
                            "Loading next YouTube Mix track..."
                            if self.is_mix_mode
                            else "Loading Up Next track..."
                        )
                        if s == self.session_id
                        else None
                    )
                )
                next_cand = self._pick_next_from_queue_or_fetch(track["id"], my_session)

            if not next_cand or my_session != self.session_id:
                if my_session == self.session_id:
                    self._run_on_ui(lambda: self.status_label.setText("No next candidate found"))
                break

            prefilled = next_cand
            next_target = next_cand["url"]

    # ---------------- Utilities & Persistent System Tray ----------------
    def update_ytdlp(self):
        self.update_btn.setEnabled(False)
        self.update_btn.setText("Updating...")
        self._show_player_dock()
        self.status_label.setText("Checking for audio extractor updates...")

        def worker():
            import zipfile

            ok = False
            msg = "Extractor update failed"
            tmp_whl = None
            staging_dir = None
            try:
                meta_resp = requests.get("https://pypi.org/pypi/yt-dlp/json", timeout=12)
                meta_resp.raise_for_status()
                meta = meta_resp.json()
                latest_ver = str((meta.get("info") or {}).get("version") or "").strip()
                cur_ver = str(getattr(getattr(yt_dlp, "version", None), "__version__", "") or "").strip()
                if latest_ver and cur_ver == latest_ver:
                    ok = True
                    msg = f"Audio extractor is up to date ({latest_ver})"
                else:
                    whl_url = None
                    for file_info in meta.get("urls") or []:
                        if file_info.get("packagetype") == "bdist_wheel" and str(file_info.get("url", "")).endswith(".whl"):
                            whl_url = file_info["url"]
                            break
                    if not whl_url:
                        raise RuntimeError("No wheel available")
                    tmp_whl = os.path.join(DATA_DIR, f".ytdlp_{uuid.uuid4().hex[:8]}.whl")
                    with requests.get(whl_url, stream=True, timeout=30) as dl:
                        dl.raise_for_status()
                        with open(tmp_whl, "wb") as wf:
                            for chunk in dl.iter_content(chunk_size=65536):
                                if chunk:
                                    wf.write(chunk)
                    staging_dir = os.path.join(
                        os.path.dirname(YTDLP_OVERRIDE_DIR),
                        f".ytdlp_stage_{uuid.uuid4().hex[:8]}",
                    )
                    os.makedirs(staging_dir, exist_ok=True)
                    with zipfile.ZipFile(tmp_whl, "r") as zf:
                        for member in zf.namelist():
                            if member.startswith("yt_dlp/") and not member.endswith("/"):
                                zf.extract(member, staging_dir)
                    if not os.path.isdir(os.path.join(staging_dir, "yt_dlp")):
                        raise RuntimeError("Invalid extractor package")
                    old_dir = YTDLP_OVERRIDE_DIR + "_old"
                    if os.path.exists(old_dir):
                        shutil.rmtree(old_dir, ignore_errors=True)
                    if os.path.exists(YTDLP_OVERRIDE_DIR):
                        os.replace(YTDLP_OVERRIDE_DIR, old_dir)
                    os.replace(staging_dir, YTDLP_OVERRIDE_DIR)
                    if os.path.exists(old_dir):
                        shutil.rmtree(old_dir, ignore_errors=True)
                    ok = True
                    msg = f"Updated to {latest_ver or 'latest'} — restart app to apply"
            except Exception as exc:
                msg = f"Update failed: {str(exc)[:55]}"
            finally:
                _remove_temp_file(tmp_whl)
                if staging_dir and os.path.isdir(staging_dir):
                    shutil.rmtree(staging_dir, ignore_errors=True)

            def done():
                self.update_btn.setEnabled(True)
                self.update_btn.setText("Update yt-dlp")
                self._show_player_dock()
                self.status_label.setText(msg)

            self._run_on_ui(done)

        threading.Thread(target=worker, daemon=True).start()

    def _create_tray_icon(self):
        if os.path.exists(APP_ICON_FILE):
            try:
                return Image.open(APP_ICON_FILE).convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
            except Exception:
                pass
        img = Image.new("RGBA", (64, 64), color=(0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((4, 4, 60, 60), radius=14, fill=(25, 28, 29, 255))
        draw.rounded_rectangle((12, 16, 52, 48), radius=8, fill=(139, 168, 142, 255))
        draw.polygon([(27, 24), (27, 40), (41, 32)], fill=(25, 28, 29, 255))
        return img

    def _ensure_tray_icon(self):
        if self.tray_icon is not None:
            return
        try:
            menu = pystray.Menu(
                pystray.MenuItem(
                    "Show / Hide Player",
                    lambda: self._run_on_ui(self.toggle_window_visibility),
                    default=True,
                ),
                pystray.MenuItem("Pause / Resume", lambda: self._run_on_ui(self.toggle_pause)),
                pystray.MenuItem("Previous Song", lambda: self._run_on_ui(self.prev_track)),
                pystray.MenuItem("Next Song", lambda: self._run_on_ui(self.skip_track)),
                pystray.MenuItem("Toggle Repeat", lambda: self._run_on_ui(self.toggle_repeat)),
                pystray.MenuItem("Stop Playback", lambda: self._run_on_ui(self.stop_playback)),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quit YouTube Audio", lambda: self._run_on_ui(self.quit_app)),
            )
            icon = pystray.Icon("youtube_audio", self._create_tray_icon(), APP_NAME, menu)
            self.tray_icon = icon
            icon.run_detached()
        except Exception as e:
            self.tray_icon = None
            print(f"[Tray icon warning]: {e}")

    def toggle_window_visibility(self):
        if self.isHidden() or self.isMinimized():
            self.bring_to_front()
        else:
            self.hide_to_tray()

    def hide_to_tray(self):
        self._ensure_tray_icon()
        self.hide()

    def show_from_tray(self):
        self.bring_to_front()

    def _cleanup_on_exit(self):
        try:
            self.kill_mpv(cleanup_orphans=False)
        except Exception:
            pass
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
            self.tray_icon = None

    def quit_app(self):
        if self._quitting:
            return
        self._quitting = True
        with self._mpv_lock:
            self.session_id += 1
        self.stop_requested = True
        self._interrupt_event.set()
        try:
            self.hide()
        except Exception:
            pass
        tray = self.tray_icon
        self.tray_icon = None

        try:
            self._dispose_signin_browser()
        except Exception:
            pass

        def _bg_shutdown():
            try:
                self.kill_mpv(cleanup_orphans=True)
            except Exception:
                pass
            if tray:
                try:
                    tray.stop()
                except Exception:
                    pass
            try:
                keyboard.unhook_all()
            except Exception:
                pass
            os._exit(0)

        threading.Thread(target=_bg_shutdown, daemon=True).start()
        threading.Timer(1.5, lambda: os._exit(0)).start()
        QApplication.quit()



def _resolve_mpv_cmd_with_python_ytdlp(cmd_list, video_id="", cookie_path=None):
    if isinstance(cmd_list, (list, tuple)) and (
        '--ytdl=no' in cmd_list
        or any('127.0.0.1' in str(a) or 'localhost' in str(a) for a in cmd_list)
    ):
        return list(cmd_list)
    if not isinstance(cmd_list, (list, tuple)):
        return cmd_list
    new_cmd = list(cmd_list)
    url_idx = -1
    orig_url = ""
    for i, arg in enumerate(new_cmd):
        s = str(arg)
        if s.startswith(("http://", "https://", "ytdl://")):
            if "googlevideo.com" in s:
                return new_cmd
            url_idx = i
            orig_url = s
            break
    if url_idx < 0:
        return new_cmd

    target_url = (
        f"https://www.youtube.com/watch?v={video_id}"
        if video_id
        else orig_url.replace("ytdl://", "https://", 1)
    )

    try:
        import os
        import yt_dlp
    except Exception:
        return new_cmd

    base_opts = {
        "format": "bestaudio[acodec!=none][vcodec=none]/bestaudio[acodec!=none]/bestaudio/best",
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    attempts = []
    if cookie_path and os.path.isfile(str(cookie_path)):
        with_cookies = dict(base_opts)
        with_cookies["cookiefile"] = str(cookie_path)
        attempts.append(with_cookies)
    attempts.append(dict(base_opts))
    alt_opts = dict(base_opts)
    alt_opts["extractor_args"] = {
        "youtube": {"player_client": ["android_vr", "ios", "tv", "web"]}
    }
    attempts.append(alt_opts)

    info = None
    last_exc = None
    for opts in attempts:
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                extracted = ydl.extract_info(target_url, download=False)
            if isinstance(extracted, dict):
                if "entries" in extracted and extracted["entries"]:
                    extracted = next((e for e in extracted["entries"] if e), None)
                if isinstance(extracted, dict) and (
                    extracted.get("url") or extracted.get("requested_formats") or extracted.get("formats")
                ):
                    info = extracted
                    break
        except Exception as exc:
            last_exc = exc
            continue

    if not info:
        try:
            err_file = os.path.join(DATA_DIR, "ytdlp_resolve_error.log")
            with open(err_file, "w", encoding="utf-8") as fh:
                fh.write(f"video={video_id} url={target_url} error={last_exc!r}\n")
        except Exception:
            pass
        return new_cmd

    stream_url = info.get("url")
    headers = dict(info.get("http_headers") or {})
    if not stream_url:
        req_fmts = info.get("requested_formats") or []
        if req_fmts and isinstance(req_fmts[-1], dict):
            stream_url = req_fmts[-1].get("url")
            headers.update(req_fmts[-1].get("http_headers") or {})
    if not stream_url:
        fmts = [
            f for f in (info.get("formats") or [])
            if isinstance(f, dict) and f.get("url") and f.get("acodec") not in (None, "none")
        ]
        audio_only = [f for f in fmts if f.get("vcodec") in (None, "none")]
        chosen = (audio_only or fmts)[-1] if (audio_only or fmts) else None
        if chosen:
            stream_url = chosen.get("url")
            headers.update(chosen.get("http_headers") or {})

    if not stream_url:
        return new_cmd

    cleaned = []
    for i, arg in enumerate(new_cmd):
        if i == url_idx:
            cleaned.append(stream_url)
            continue
        s = str(arg)
        if s == "--ytdl" or s.startswith("--ytdl-") or s.startswith("--script-opts=ytdl_hook"):
            continue
        cleaned.append(arg)

    ua = headers.get("User-Agent")
    if ua and not any(str(a).startswith("--user-agent=") for a in cleaned):
        cleaned.append(f"--user-agent={ua}")

    extra_headers = []
    for hk in ("Referer", "Origin"):
        hv = headers.get(hk)
        if hv:
            extra_headers.append(f"{hk}: {hv}")
    if extra_headers and not any(str(a).startswith("--http-header-fields=") for a in cleaned):
        cleaned.append("--http-header-fields=" + ",".join(extra_headers))

    return cleaned

def main():
    try:
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
    except Exception:
        pass
    fmt = QSurfaceFormat()
    fmt.setSwapBehavior(QSurfaceFormat.SwapBehavior.DoubleBuffer)
    QSurfaceFormat.setDefaultFormat(fmt)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setQuitOnLastWindowClosed(False)

    is_preflight = "--preflight" in sys.argv
    window = YouTubeAudioWindow(preflight=is_preflight)
    atexit.register(window._cleanup_on_exit)

    if not is_preflight:
        window.show()

    def _handle_sigint(_sig, _frame):
        try:
            window._run_on_ui(window.quit_app)
        except Exception:
            os._exit(0)

    signal.signal(signal.SIGINT, _handle_sigint)
    sig_timer = QTimer()
    sig_timer.setInterval(250)
    sig_timer.timeout.connect(lambda: None)
    sig_timer.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
