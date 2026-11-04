"""Parse hotkey text like 'ctrl+alt+b' into Win32 RegisterHotKey arguments."""

MODIFIERS = {"ctrl": 0x2, "control": 0x2, "alt": 0x1, "shift": 0x4, "win": 0x8}
MOD_NOREPEAT = 0x4000
NAMED_KEYS = {"space": 0x20}


def _virtual_key(name: str) -> int:
    if len(name) == 1 and (name.isascii() and name.isalnum()):
        return ord(name.upper())
    if name in NAMED_KEYS:
        return NAMED_KEYS[name]
    if name.startswith("f") and name[1:].isdigit() and 1 <= int(name[1:]) <= 24:
        return 0x70 + int(name[1:]) - 1
    raise ValueError(f"unsupported key: {name!r}")


def parse(text: str) -> tuple[int, int]:
    """Return (modifiers, virtual_key). At least one modifier is required."""
    parts = [p.strip().lower() for p in text.split("+") if p.strip()]
    if len(parts) < 2:
        raise ValueError("hotkey needs a modifier and a key, e.g. ctrl+alt+b")
    *mods, key = parts
    flags = 0
    for mod in mods:
        if mod not in MODIFIERS:
            raise ValueError(f"unknown modifier: {mod!r}")
        flags |= MODIFIERS[mod]
    return flags | MOD_NOREPEAT, _virtual_key(key)
