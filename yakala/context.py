"""What was on screen when the hotkey was pressed: title, app, browser URL, screenshot."""
import ctypes
import ctypes.wintypes as wt
import re
import subprocess
from pathlib import Path

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

CREATE_NO_WINDOW = 0x08000000
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def enable_dpi_awareness() -> None:
    """Keep screenshot coordinates and UI crisp on scaled displays."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        user32.SetProcessDPIAware()


def foreground_window() -> dict:
    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return {"hwnd": int(hwnd or 0), "title": buf.value, "app": process_name(hwnd)}


def process_name(hwnd) -> str:
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not handle:
        return ""
    try:
        size = wt.DWORD(1024)
        buf = ctypes.create_unicode_buffer(size.value)
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return Path(buf.value).name.lower()
        return ""
    finally:
        kernel32.CloseHandle(handle)


def screenshot(hwnd: int, target: Path) -> bool:
    try:
        from PIL import ImageGrab
    except ImportError:
        return False
    rect = wt.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return False
    box = (rect.left, rect.top, rect.right, rect.bottom)
    if box[2] - box[0] < 50 or box[3] - box[1] < 50:
        return False
    ImageGrab.grab(bbox=box, all_screens=True).save(target)
    return True


# The address bar is the first Edit control in Chromium and Firefox windows.
_UIA_SCRIPT = r"""
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$A = [System.Windows.Automation.AutomationElement]
$el = $A::FromHandle([IntPtr]{hwnd})
$cond = New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)
$box = $el.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
if ($box) {{ $box.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern).Current.Value }}
"""


def start_browser_url(hwnd: int) -> subprocess.Popen:
    """Read the address bar in the background; collect it with browser_url_result."""
    return subprocess.Popen(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", _UIA_SCRIPT.format(hwnd=hwnd)],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=CREATE_NO_WINDOW,
    )


def browser_url_result(proc: subprocess.Popen) -> str:
    return normalize_url(proc.stdout.read().decode("utf-8", "replace"))


def normalize_url(value: str) -> str:
    """Chrome may hide the 'https://' prefix; anything that is not a URL becomes ''."""
    value = value.strip()
    if not value or " " in value:
        return ""
    if re.match(r"^[a-z][a-z0-9+.-]*://", value, re.I):
        return value
    if re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", value, re.I):
        return "https://" + value
    return ""
