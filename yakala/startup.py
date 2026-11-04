"""Install / uninstall / status: a Startup-folder shortcut that runs the listener."""
import ctypes
import ctypes.wintypes as wt
import os
import shutil
import subprocess
import time
from pathlib import Path

from . import card
from .config import (INBOX, LOG_FILE, PID_FILE, PYTHONW, REPO_DIR, ensure_dirs, load_config,
                     write_default_config)
from .i18n import strings

kernel32 = ctypes.windll.kernel32
STILL_ACTIVE = 259
SHORTCUT = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup/Yakala.lnk"
SKILL_SOURCE = REPO_DIR / "skills" / "yakala-process"
SKILL_TARGET = Path.home() / ".claude" / "skills" / "yakala-process"


def running_pid() -> int | None:
    try:
        pid = int(PID_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return None
    handle = kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return None
    code = wt.DWORD()
    kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    kernel32.CloseHandle(handle)
    return pid if code.value == STILL_ACTIVE else None


def _create_shortcut() -> None:
    script = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK);"
        "$s.TargetPath=$env:TGT;$s.Arguments=$env:ARGS;$s.WorkingDirectory=$env:WD;"
        "$s.Description='Yakala';$s.Save()"
    )
    env = dict(os.environ, LNK=str(SHORTCUT), TGT=str(PYTHONW), ARGS="-m yakala listen",
               WD=str(REPO_DIR))
    subprocess.run(["powershell", "-NoProfile", "-Command", script], env=env, check=True)


def _start_listener() -> None:
    subprocess.Popen([str(PYTHONW), "-m", "yakala", "listen"], cwd=str(REPO_DIR))


def install(language: str) -> int:
    ensure_dirs()
    write_default_config(language)
    _create_shortcut()
    if not running_pid():
        _start_listener()
        time.sleep(1.5)
    return status()


def uninstall() -> int:
    SHORTCUT.unlink(missing_ok=True)
    pid = running_pid()
    if pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
        PID_FILE.unlink(missing_ok=True)
    print(strings(load_config().language)["removed"].format(path=INBOX))
    return 0


def restart() -> int:
    pid = running_pid()
    if pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
        PID_FILE.unlink(missing_ok=True)
        time.sleep(0.5)
    _start_listener()
    time.sleep(1.5)
    return status()


def status() -> int:
    cfg = load_config()
    s = strings(cfg.language)
    pid = running_pid()
    rows = [
        (s["st_listener"], s["st_running"].format(pid=pid) if pid else s["st_stopped"]),
        (s["st_hotkey"], cfg.hotkey),
        (s["st_startup"], s["yes"] if SHORTCUT.exists() else s["no"]),
        (s["st_inbox"], f"{s['st_cards'].format(n=card.inbox_count())}  ({INBOX})"),
    ]
    if not pid and LOG_FILE.exists():
        lines = LOG_FILE.read_text(encoding="utf-8").strip().splitlines()
        if lines:
            rows.append((s["st_last_log"], lines[-1]))
    width = max(len(label) for label, _ in rows)
    for label, value in rows:
        print(f"{label:<{width}} : {value}")
    return 0 if pid else 1


def install_skill() -> int:
    """Copy the Claude Code skill that processes the inbox."""
    SKILL_TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL_SOURCE, SKILL_TARGET, dirs_exist_ok=True)
    print(strings(load_config().language)["skill_installed"].format(path=SKILL_TARGET))
    return 0
