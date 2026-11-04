import json
import os
import tempfile
import unittest
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="yakala_test_")
os.environ["YAKALA_HOME"] = _TMP

from yakala import card, config, hotkey  # noqa: E402
from yakala.context import normalize_url  # noqa: E402
from yakala.window import domain  # noqa: E402


def front_matter(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").split("---\n")[1].strip().splitlines()
    return {k: json.loads(v) for k, v in (line.split(": ", 1) for line in lines)}


class HotkeyTests(unittest.TestCase):
    def test_default(self):
        mods, key = hotkey.parse("ctrl+alt+b")
        self.assertEqual(mods & 0xF, 0x3)
        self.assertEqual(key, ord("B"))

    def test_function_key_and_case(self):
        self.assertEqual(hotkey.parse("Shift + F5")[1], 0x74)

    def test_invalid(self):
        for bad in ("b", "ctrl+", "hyper+b", "ctrl+ğ", "ctrl+f30"):
            with self.assertRaises(ValueError, msg=bad):
                hotkey.parse(bad)


class UrlTests(unittest.TestCase):
    def test_adds_scheme(self):
        self.assertEqual(normalize_url("youtube.com/watch?v=x"), "https://youtube.com/watch?v=x")

    def test_keeps_full_url(self):
        self.assertEqual(normalize_url(" https://example.com/a \n"), "https://example.com/a")

    def test_rejects_search_text(self):
        self.assertEqual(normalize_url("how to cook rice"), "")
        self.assertEqual(normalize_url(""), "")

    def test_domain(self):
        self.assertEqual(domain("https://www.example.com/x"), "example.com")


class CardTests(unittest.TestCase):
    def test_slug_turkish(self):
        self.assertEqual(card.slug("Çığır açan İş fikri!"), "cigir-acan-is-fikri")
        self.assertEqual(card.slug("???"), "capture")

    def test_save_and_clipboard_memory(self):
        shot = Path(_TMP) / "shot.png"
        shot.write_bytes(b"png")
        path = card.save(source="https://example.com", note="Okunacak makale", tag="Fikir",
                         text="seçili metin ğüş", title="Örnek", app="chrome.exe", screenshot=shot)
        meta = front_matter(path)
        self.assertEqual(meta["note"], "Okunacak makale")
        self.assertEqual(meta["tag"], "Fikir")
        self.assertEqual(meta["screenshot"], path.with_suffix(".png").name)
        self.assertTrue(path.with_suffix(".png").exists())
        self.assertFalse(shot.exists())
        self.assertIn("seçili metin ğüş", path.read_text(encoding="utf-8"))
        self.assertFalse(card.clipboard_is_new("seçili metin ğüş"))
        self.assertTrue(card.clipboard_is_new("başka metin"))

    def test_unique_names(self):
        a = card.save(source="", note="aynı", tag="", text="", title="", app="", screenshot=None)
        b = card.save(source="", note="aynı", tag="", text="", title="", app="", screenshot=None)
        self.assertNotEqual(a, b)


class ConfigTests(unittest.TestCase):
    def test_default_tags_follow_language(self):
        self.assertEqual(config.Config(language="en").tags[0], "Idea")
        self.assertEqual(config.Config(language="xx").language, "en")

    def test_user_config_is_not_overwritten(self):
        config.CONFIG_FILE.unlink(missing_ok=True)
        self.assertTrue(config.write_default_config("en"))
        self.assertFalse(config.write_default_config("tr"))
        self.assertEqual(config.load_config().language, "en")


if __name__ == "__main__":
    unittest.main()
