"""The small capture card that opens after the hotkey."""
import ctypes
import json
import re
import sys
import tkinter as tk
from pathlib import Path
from urllib.parse import urlparse

from . import card, context
from . import theme as t
from .config import BROWSERS, Config, log
from .i18n import strings

URL_PATTERN = re.compile(r"^https?://\S+$")
WIDTH = 540
APP_NAMES = {"chrome.exe": "Chrome", "msedge.exe": "Edge", "brave.exe": "Brave",
             "firefox.exe": "Firefox", "opera.exe": "Opera", "vivaldi.exe": "Vivaldi",
             "discord.exe": "Discord", "explorer.exe": "Explorer",
             "windowsterminal.exe": "Terminal"}


def app_label(process: str, s: dict) -> str:
    return APP_NAMES.get(process, Path(process).stem.capitalize() if process else s["desktop"])


def domain(url: str) -> str:
    host = urlparse(url).netloc
    return host[4:] if host.startswith("www.") else host


class CaptureWindow:
    def __init__(self, info: dict, cfg: Config):
        self.info = info
        self.cfg = cfg
        self.s = strings(cfg.language)
        self.shot = Path(info["screenshot"]) if info.get("screenshot") else None
        self.attach_shot = cfg.screenshot_default
        self.tag = ""
        self.url_proc = None

        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("Yakala")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.0)
        self.root.configure(bg=t.BORDER)
        self.px = t.Scale(self.root)

        self._build()
        self._fill_from_clipboard()
        if info.get("app") in BROWSERS and info.get("hwnd"):
            self._read_browser_url()
        self.root.bind("<Return>", lambda _e: self.save())
        self.root.bind("<Escape>", lambda _e: self.cancel())
        self._show()

    # ---------- layout ----------

    def _build(self) -> None:
        px = self.px
        self.body = tk.Frame(self.root, bg=t.BG, padx=px(18), pady=px(14))
        self.body.pack(padx=1, pady=1, fill="both")
        self._header()
        self._source_field()
        self._note_field()
        self._tags()
        self._text_field()
        self._footer()

    def _header(self) -> None:
        px = self.px
        bar = tk.Frame(self.body, bg=t.BG)
        bar.pack(fill="x")
        tk.Label(bar, text="●", fg=t.ACCENT, bg=t.BG, font=(t.FONT, 10)).pack(side="left")
        tk.Label(bar, text=" Yakala", fg=t.TEXT, bg=t.BG,
                 font=(t.FONT_DISPLAY, 12, "bold")).pack(side="left")
        close = tk.Label(bar, text="✕", fg=t.MUTED, bg=t.BG, cursor="hand2",
                         font=(t.FONT, 11), padx=px(4))
        close.pack(side="right")
        close.bind("<Button-1>", lambda _e: self.cancel())
        self.badge = tk.Label(bar, text=app_label(self.info.get("app", ""), self.s),
                              fg=t.MUTED, bg=t.SURFACE_HI, font=(t.FONT, 9),
                              padx=px(8), pady=px(2))
        self.badge.pack(side="right", padx=px(8))
        for part in (bar, *bar.winfo_children()):
            if part is not close:
                part.bind("<ButtonPress-1>", self._drag_start)
                part.bind("<B1-Motion>", self._drag)

        title = self.info.get("title") or self.s["untitled"]
        tk.Label(self.body, text=title, fg=t.MUTED, bg=t.BG, anchor="w", font=(t.FONT, 9),
                 wraplength=px(WIDTH - 40), justify="left").pack(fill="x", pady=(px(6), px(10)))

    def _source_field(self) -> None:
        outer, inner, opts = t.input_box(self.body, font=(t.FONT_MONO, 9))
        outer.pack(fill="x")
        self.source = t.HintEntry(inner, self.s["source_hint"], width=1, **opts)
        self.source.pack(fill="x", ipady=self.px(5), padx=self.px(8))
        t.focus_ring(outer, self.source)

    def _note_field(self) -> None:
        outer, inner, opts = t.input_box(self.body, font=(t.FONT, 12))
        outer.pack(fill="x", pady=(self.px(8), 0))
        self.note = t.HintEntry(inner, self.s["note_hint"], width=1, **opts)
        self.note.pack(fill="x", ipady=self.px(8), padx=self.px(10))
        t.focus_ring(outer, self.note)

    def _tags(self) -> None:
        self.tag_row = tk.Frame(self.body, bg=t.BG)
        if not self.cfg.tags:
            return
        self.tag_row.pack(fill="x", pady=(self.px(10), 0))
        self.chips = [t.Chip(self.tag_row, name, self._toggle_tag, self.px) for name in self.cfg.tags]
        for chip in self.chips:
            chip.pack(side="left", padx=(0, self.px(6)))

    def _text_field(self) -> None:
        self.text_box, inner, opts = t.input_box(self.body, font=(t.FONT, 9))
        self.text = tk.Text(inner, height=4, wrap="word", width=1,
                            padx=self.px(10), pady=self.px(8), **opts)
        self.text.pack(fill="both")
        t.focus_ring(self.text_box, self.text)
        self.text_link = tk.Label(self.body, text=self.s["add_text"], fg=t.MUTED, bg=t.BG,
                                  cursor="hand2", font=(t.FONT, 9), anchor="w")
        self.text_link.pack(fill="x", pady=(self.px(8), 0))
        self.text_link.bind("<Button-1>", lambda _e: self._open_text(focus=True))

    def _footer(self) -> None:
        px = self.px
        tk.Frame(self.body, bg=t.BORDER, height=1).pack(fill="x", pady=(px(12), px(10)))
        bar = tk.Frame(self.body, bg=t.BG)
        bar.pack(fill="x")
        self.shot_toggle = tk.Label(bar, fg=t.MUTED, bg=t.BG, font=(t.FONT, 9), cursor="hand2")
        if self.shot and self.shot.exists():
            self.shot_toggle.pack(side="left")
            self.shot_toggle.bind("<Button-1>", lambda _e: self._toggle_shot())
        self._paint_shot_toggle()
        t.Button(bar, self.s["save"], self.save, px, primary=True).pack(side="right")
        t.Button(bar, self.s["cancel"], self.cancel, px).pack(side="right", padx=px(8))

    # ---------- behaviour ----------

    def _toggle_tag(self, chosen: t.Chip) -> None:
        self.tag = "" if self.tag == chosen.text else chosen.text
        for chip in self.chips:
            chip.selected(chip.text == self.tag)

    def _toggle_shot(self) -> None:
        self.attach_shot = not self.attach_shot
        self._paint_shot_toggle()

    def _paint_shot_toggle(self) -> None:
        mark, color = ("■", t.ACCENT) if self.attach_shot else ("□", t.MUTED)
        self.shot_toggle.config(text=f"{mark}  {self.s['screenshot']}", fg=color)

    def _open_text(self, focus: bool = False) -> None:
        if not self.text_box.winfo_ismapped():
            self.text_link.pack_forget()
            self.text_box.pack(fill="x", pady=(self.px(10), 0), after=self.tag_row)
            self._fit()
        if focus:
            self.text.focus_set()

    def _set_source(self, url: str) -> None:
        self.source.set(url)
        host = domain(url)
        app = app_label(self.info.get("app", ""), self.s)
        self.badge.config(text=f"{app} · {host}" if host else app)

    def _fill_from_clipboard(self) -> None:
        if not self.info.get("clipboard_fresh"):
            return
        try:
            clip = self.root.clipboard_get()
        except tk.TclError:
            return
        if URL_PATTERN.match(clip.strip()):
            self._set_source(clip.strip())
        elif card.clipboard_is_new(clip):
            self.text.insert("1.0", clip[:20000])
            self._open_text()

    def _read_browser_url(self) -> None:
        self.url_proc = context.start_browser_url(self.info["hwnd"])
        self.root.after(100, self._poll_browser_url)

    def _poll_browser_url(self) -> None:
        if self.url_proc.poll() is None:
            self.root.after(100, self._poll_browser_url)
            return
        url = context.browser_url_result(self.url_proc)
        if url:  # the address bar wins over a link on the clipboard
            self._set_source(url)

    def _drag_start(self, event) -> None:
        self._offset = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def _drag(self, event) -> None:
        self.root.geometry(f"+{event.x_root - self._offset[0]}+{event.y_root - self._offset[1]}")

    def _fit(self) -> None:
        """Fixed width, height follows the content."""
        if self.root.winfo_viewable():
            self.root.update_idletasks()
            self.root.geometry(f"{self.px(WIDTH)}x{self.root.winfo_reqheight()}")

    def _show(self) -> None:
        self.root.update_idletasks()
        w, h = self.px(WIDTH), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 3
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.deiconify()
        t.round_corners(self.root)
        self.root.lift()
        ctypes.windll.user32.SetForegroundWindow(int(self.root.wm_frame(), 16))
        self.root.focus_force()
        self.note.focus_set()
        self._fade(0.0, 1.0)

    def _fade(self, alpha: float, target: float, then=None) -> None:
        step = 0.2 if target > alpha else -0.2
        alpha = max(0.0, min(1.0, alpha + step))
        self.root.attributes("-alpha", alpha)
        if (step > 0 and alpha < target) or (step < 0 and alpha > target):
            self.root.after(16, self._fade, alpha, target, then)
        elif then:
            then()

    def _confirm(self) -> None:
        for part in self.body.winfo_children():
            part.destroy()
        tk.Label(self.body, text=self.s["saved"], fg=t.ACCENT, bg=t.BG,
                 font=(t.FONT_DISPLAY, 13, "bold")).pack(pady=(self.px(4), 0))
        tk.Label(self.body, text=self.s["waiting"].format(n=card.inbox_count()), fg=t.MUTED,
                 bg=t.BG, font=(t.FONT, 9)).pack(pady=(self.px(2), self.px(4)))
        self._fit()
        self.root.after(900, lambda: self._fade(1.0, 0.0, self._close))

    def save(self) -> None:
        if self.url_proc and self.url_proc.poll() is None:
            self.url_proc.wait(timeout=5)
            self._poll_browser_url()
        text = self.text.get("1.0", "end").strip()
        if not (self.source.get().strip() or text or self.note.get().strip() or self.tag):
            self.cancel()
            return
        path = card.save(
            source=self.source.get().strip(),
            note=self.note.get().strip(),
            tag=self.tag,
            text=text,
            title=self.info.get("title", ""),
            app=self.info.get("app", ""),
            screenshot=self.shot if self.attach_shot else None,
        )
        log(f"saved {path.name}")
        self.root.unbind("<Return>")
        self._confirm()

    def cancel(self) -> None:
        self._fade(1.0, 0.0, self._close)

    def _close(self) -> None:
        if self.shot and self.shot.exists():
            self.shot.unlink()
        if self.url_proc and self.url_proc.poll() is None:
            self.url_proc.kill()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def open_from_file(info_file: Path, cfg: Config) -> None:
    info = json.loads(info_file.read_text(encoding="utf-8"))
    info_file.unlink(missing_ok=True)
    context.enable_dpi_awareness()
    CaptureWindow(info, cfg).run()


if __name__ == "__main__":
    from .config import load_config
    open_from_file(Path(sys.argv[1]), load_config())
