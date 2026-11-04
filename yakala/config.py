"""Paths and user settings (config.json in the data folder)."""
import json
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .i18n import DEFAULT_TAGS

DATA_DIR = Path(os.environ.get("YAKALA_HOME") or Path.home() / "Documents" / "Yakala")
INBOX = DATA_DIR / "inbox"
PROCESSED = DATA_DIR / "processed"
CONFIG_FILE = DATA_DIR / "config.json"
LOG_FILE = DATA_DIR / ".yakala.log"
PID_FILE = DATA_DIR / ".listener.pid"
LAST_CLIPBOARD = DATA_DIR / ".last_clipboard"

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_DIR = PACKAGE_DIR.parent
PYTHONW = Path(sys.executable).with_name("pythonw.exe")

BROWSERS = {"chrome.exe", "msedge.exe", "brave.exe", "opera.exe", "vivaldi.exe", "firefox.exe"}


@dataclass
class Config:
    language: str = "tr"
    hotkey: str = "ctrl+alt+b"
    tags: list[str] = field(default_factory=list)
    clipboard_fresh_seconds: int = 120
    screenshot_default: bool = False

    def __post_init__(self):
        if self.language not in DEFAULT_TAGS:
            self.language = "en"
        if not self.tags:
            self.tags = list(DEFAULT_TAGS[self.language])


def load_config() -> Config:
    try:
        raw = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return Config()
    known = {k: v for k, v in raw.items() if k in Config.__dataclass_fields__}
    return Config(**known)


def write_default_config(language: str) -> bool:
    """Create config.json once; never overwrite the user's edits."""
    if CONFIG_FILE.exists():
        return False
    ensure_dirs()
    cfg = Config(language=language)
    CONFIG_FILE.write_text(json.dumps(cfg.__dict__, ensure_ascii=False, indent=2), encoding="utf-8")
    return True


def ensure_dirs() -> None:
    for folder in (INBOX, PROCESSED):
        folder.mkdir(parents=True, exist_ok=True)


def log(message: str) -> None:
    ensure_dirs()
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}\n")
