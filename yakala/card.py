"""Write a capture as a Markdown card with JSON-quoted (YAML-compatible) front matter."""
import hashlib
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

from . import config

_TR_ASCII = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def slug(text: str) -> str:
    name = re.sub(r"[^a-z0-9]+", "-", text.translate(_TR_ASCII).lower()).strip("-")
    return name[:40].rstrip("-") or "capture"


def _unique(path: Path) -> Path:
    n, candidate = 2, path
    while candidate.exists():
        candidate = path.with_name(f"{path.stem}-{n}{path.suffix}")
        n += 1
    return candidate


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def clipboard_is_new(text: str) -> bool:
    """Don't offer the same clipboard text that went into the previous card."""
    if not text.strip():
        return False
    try:
        return config.LAST_CLIPBOARD.read_text(encoding="utf-8").strip() != _digest(text)
    except FileNotFoundError:
        return True


def save(*, source: str, note: str, tag: str, text: str, title: str, app: str,
         screenshot: Path | None) -> Path:
    config.ensure_dirs()
    now = datetime.now()
    path = _unique(config.INBOX / f"{now:%Y-%m-%d_%H%M}_{slug(note or tag or title or source)}.md")

    shot_name = ""
    if screenshot and screenshot.exists():
        target = path.with_suffix(".png")
        shutil.move(str(screenshot), target)
        shot_name = target.name

    fields = {
        "date": now.isoformat(timespec="seconds"),
        "source": source,
        "note": note,
        "tag": tag,
        "window": title,
        "app": app,
        "screenshot": shot_name,
    }
    front = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fields.items())
    body = f"---\n{front}\n---\n"
    if text.strip():
        body += f"\n## Text\n\n{text.strip()}\n"
        config.LAST_CLIPBOARD.write_text(_digest(text), encoding="utf-8")
    path.write_text(body, encoding="utf-8")
    return path


def inbox_count() -> int:
    return len(list(config.INBOX.glob("*.md"))) if config.INBOX.exists() else 0
