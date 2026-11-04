"""User-facing strings (Turkish / English)."""

DEFAULT_TAGS = {
    "tr": ["Fikir", "Okunacak", "İzlenecek", "İş", "Araştır"],
    "en": ["Idea", "Read later", "Watch later", "Work", "Research"],
}

STRINGS = {
    "tr": {
        "untitled": "Başlıksız pencere",
        "desktop": "Masaüstü",
        "source_hint": "Bağlantı yok — istersen yapıştır",
        "note_hint": "Neden kaydediyorsun?",
        "add_text": "+ metin ekle",
        "screenshot": "Ekran görüntüsü ekle",
        "cancel": "İptal",
        "save": "Kaydet  ↵",
        "saved": "✓  Kaydedildi",
        "waiting": "Kutuda {n} yakalama bekliyor",
        "st_listener": "Dinleyici",
        "st_running": "çalışıyor (pid {pid})",
        "st_stopped": "ÇALIŞMIYOR",
        "st_startup": "Açılışta",
        "st_hotkey": "Kısayol",
        "st_inbox": "Bekleyen",
        "st_cards": "{n} kart",
        "st_last_log": "Son log",
        "yes": "evet",
        "no": "hayır",
        "removed": "Yakala kaldırıldı. Kartların duruyor: {path}",
        "skill_installed": "Skill kuruldu: {path}",
    },
    "en": {
        "untitled": "Untitled window",
        "desktop": "Desktop",
        "source_hint": "No link — paste one if you like",
        "note_hint": "Why are you saving this?",
        "add_text": "+ add text",
        "screenshot": "Attach screenshot",
        "cancel": "Cancel",
        "save": "Save  ↵",
        "saved": "✓  Saved",
        "waiting": "{n} captures waiting in the inbox",
        "st_listener": "Listener",
        "st_running": "running (pid {pid})",
        "st_stopped": "NOT RUNNING",
        "st_startup": "On startup",
        "st_hotkey": "Hotkey",
        "st_inbox": "Inbox",
        "st_cards": "{n} cards",
        "st_last_log": "Last log",
        "yes": "yes",
        "no": "no",
        "removed": "Yakala removed. Your cards are kept in: {path}",
        "skill_installed": "Skill installed: {path}",
    },
}


def strings(language: str) -> dict:
    return STRINGS.get(language, STRINGS["en"])
