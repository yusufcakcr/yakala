"""Dark theme and small widgets for the capture window."""
import ctypes
import tkinter as tk

BG = "#0d0f13"
SURFACE = "#151820"
SURFACE_HI = "#1c2029"
BORDER = "#262b36"
TEXT = "#e7eaf0"
MUTED = "#8a93a3"
ACCENT = "#7dd3fc"
ACCENT_DIM = "#0b2a3a"
ACCENT_HOVER = "#a5e3ff"

FONT = "Segoe UI Variable Text"
FONT_DISPLAY = "Segoe UI Variable Display"
FONT_MONO = "Cascadia Mono"


class Scale:
    """Scale pixel sizes on high-DPI displays."""

    def __init__(self, root: tk.Tk):
        self.ratio = root.winfo_fpixels("1i") / 96

    def __call__(self, value: int) -> int:
        return round(value * self.ratio)


def round_corners(root: tk.Tk) -> None:
    """Windows 11 rounded corners; silently ignored on older systems."""
    try:
        hwnd = int(root.wm_frame(), 16)
        pref = ctypes.c_int(2)  # DWMWCP_ROUND
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), 4)
    except (OSError, ValueError):
        pass


class HintEntry(tk.Entry):
    """Entry with a muted placeholder that disappears on the first typed character."""

    def __init__(self, parent, hint: str, **kw):
        super().__init__(parent, **kw)
        self.hint = hint
        self.color = kw.get("fg", TEXT)
        self._showing_hint = False
        self.bind("<KeyPress>", self._on_key)
        self.bind("<KeyRelease>", lambda _e: self._show_hint())
        self.bind("<FocusIn>", lambda _e: self._cursor_home(), add="+")
        self.bind("<<Paste>>", lambda _e: self._hide_hint())
        self._show_hint()

    def _on_key(self, event) -> None:
        if self._showing_hint and event.char and event.char.isprintable():
            self._hide_hint()

    def _cursor_home(self) -> None:
        if self._showing_hint:
            self.icursor(0)

    def _show_hint(self) -> None:
        if not self._showing_hint and not super().get():
            self._showing_hint = True
            self.config(fg=MUTED)
            self.insert(0, self.hint)
            self.icursor(0)

    def _hide_hint(self) -> None:
        if self._showing_hint:
            self.delete(0, "end")
            self.config(fg=self.color)
            self._showing_hint = False

    def get(self) -> str:
        return "" if self._showing_hint else super().get()

    def set(self, value: str) -> None:
        self._hide_hint()
        self.delete(0, "end")
        self.insert(0, value)
        self._show_hint()


class Chip(tk.Label):
    """Small selectable tag."""

    def __init__(self, parent, text: str, on_click, scale: Scale):
        super().__init__(parent, text=text, cursor="hand2", font=(FONT, 9),
                         padx=scale(10), pady=scale(3))
        self.text = text
        self.bind("<Button-1>", lambda _e: on_click(self))
        self.selected(False)

    def selected(self, state: bool) -> None:
        self.config(bg=ACCENT_DIM if state else SURFACE_HI, fg=ACCENT if state else MUTED)


class Button(tk.Label):
    """Flat button with hover color."""

    def __init__(self, parent, text: str, command, scale: Scale, primary: bool = False):
        self.normal = (ACCENT, BG) if primary else (SURFACE_HI, TEXT)
        self.hover = (ACCENT_HOVER, BG) if primary else (BORDER, TEXT)
        super().__init__(parent, text=text, cursor="hand2", padx=scale(14), pady=scale(6),
                         font=(FONT, 10, "bold" if primary else "normal"))
        self._paint(self.normal)
        self.bind("<Enter>", lambda _e: self._paint(self.hover))
        self.bind("<Leave>", lambda _e: self._paint(self.normal))
        self.bind("<Button-1>", lambda _e: command())

    def _paint(self, colors) -> None:
        self.config(bg=colors[0], fg=colors[1])


def input_box(parent, **kw) -> tuple[tk.Frame, tk.Frame, dict]:
    """1 px bordered box: (outer frame, inner surface for the widget, widget options)."""
    outer = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
    inner = tk.Frame(outer, bg=SURFACE)
    inner.pack(fill="both", expand=True)
    options = dict(bg=SURFACE, fg=TEXT, insertbackground=ACCENT, relief="flat", bd=0,
                   highlightthickness=0, selectbackground=ACCENT_DIM, selectforeground=TEXT, **kw)
    return outer, inner, options


def focus_ring(outer: tk.Frame, widget: tk.Widget) -> None:
    widget.bind("<FocusIn>", lambda _e: outer.config(bg=ACCENT), add="+")
    widget.bind("<FocusOut>", lambda _e: outer.config(bg=BORDER), add="+")
