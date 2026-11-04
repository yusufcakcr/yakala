"""Background process: registers the global hotkey and opens the capture window."""
import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from . import context, hotkey
from .config import PID_FILE, PYTHONW, REPO_DIR, Config, ensure_dirs, log

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WM_HOTKEY = 0x0312
WM_TIMER = 0x0113
ERROR_ALREADY_EXISTS = 183
ASFW_ANY = -1
HOTKEY_ID = 1


class ClipboardWatch:
    """When did the clipboard last change? Old copies should not leak into new cards."""

    def __init__(self, fresh_seconds: int):
        self.fresh_seconds = fresh_seconds
        self.sequence = user32.GetClipboardSequenceNumber()
        self.changed_at = 0.0  # whatever is on the clipboard at startup counts as old

    def check(self) -> None:
        seq = user32.GetClipboardSequenceNumber()
        if seq != self.sequence:
            self.sequence, self.changed_at = seq, time.time()

    def is_fresh(self) -> bool:
        self.check()
        return time.time() - self.changed_at <= self.fresh_seconds


def _single_instance() -> bool:
    kernel32.CreateMutexW(None, False, "Local\\YakalaListener")
    return kernel32.GetLastError() != ERROR_ALREADY_EXISTS


def _capture(clipboard: ClipboardWatch) -> None:
    """Grab window info and a screenshot before our own window covers the screen."""
    info = context.foreground_window()
    info["clipboard_fresh"] = clipboard.is_fresh()
    tmp = Path(tempfile.gettempdir())
    stamp = time.strftime("%Y%m%d%H%M%S")
    shot = tmp / f"yakala_{stamp}.png"
    try:
        if info["hwnd"] and context.screenshot(info["hwnd"], shot):
            info["screenshot"] = str(shot)
    except Exception as err:  # the screenshot is optional; the card still opens
        log(f"screenshot failed: {err!r}")
    info_file = tmp / f"yakala_{stamp}.json"
    info_file.write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    user32.AllowSetForegroundWindow(ASFW_ANY)
    subprocess.Popen([str(PYTHONW), "-m", "yakala.window", str(info_file)], cwd=str(REPO_DIR))


def run(cfg: Config) -> int:
    ensure_dirs()
    if not _single_instance():
        log("listener already running, exiting")
        return 0
    context.enable_dpi_awareness()
    try:
        modifiers, key = hotkey.parse(cfg.hotkey)
    except ValueError as err:
        log(f"ERROR invalid hotkey {cfg.hotkey!r}: {err}")
        return 1
    if not user32.RegisterHotKey(None, HOTKEY_ID, modifiers, key):
        log(f"ERROR {cfg.hotkey} is already registered by another app")
        return 1
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    log(f"listener started pid={os.getpid()} hotkey={cfg.hotkey}")

    clipboard = ClipboardWatch(cfg.clipboard_fresh_seconds)
    user32.SetTimer(None, 0, 1000, None)
    msg = wt.MSG()
    try:
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_TIMER:
                clipboard.check()
            elif msg.message == WM_HOTKEY:
                try:
                    _capture(clipboard)
                except Exception as err:
                    log(f"ERROR capture: {err!r}")
    finally:
        user32.UnregisterHotKey(None, HOTKEY_ID)
        PID_FILE.unlink(missing_ok=True)
    return 0
