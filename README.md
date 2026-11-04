# Yakala

**[Türkçe](#türkçe) · [English](#english)**

Gördüğün şeyi tek tuşla yakala, sonra yapay zekâ ajanına işlet.
Capture whatever is on your screen with one hotkey, and let an AI agent process it later.

<p align="center"><img src="docs/screenshot-tr.png" width="540" alt="Yakala capture window"></p>

---

## Türkçe

Bir videoyu, makaleyi, iş ilanını ya da bir mesajı görüyorsun ama şu an onunla uğraşacak vaktin yok.
**Ctrl+Alt+B**'ye basıyorsun, küçük bir kart açılıyor, "neden kaydediyorsun?" sorusuna iki kelime yazıp Enter'a basıyorsun.
Hepsi bir kutuda birikiyor. Sonra Claude Code'a (ya da başka bir ajana) **"yakalananları işle"** diyorsun:
videonun altyazısını, sayfanın metnini okuyor, senin notuna göre özünü çıkarıp notlarına ekliyor.

### Ne yakalar?

- **Tarayıcı adresi:** Chrome, Edge, Brave, Opera, Vivaldi ve Firefox'ta açık sayfanın adresini kendisi okur (UI Automation).
- **Pano:** Son 2 dakikada kopyaladığın bağlantı ya da metin karta girer. Daha eski kopyalar girmez.
- **Pencere:** Başlık ve uygulama adı.
- **Ekran görüntüsü:** İstersen, kısayola bastığın andaki pencere (varsayılan kapalı).
- **Etiket:** Tek tıkla seçilen çipler (Fikir, Okunacak, İzlenecek, İş, Araştır). `config.json`'dan değiştirilir.

Kartlar `Belgeler\Yakala\inbox\` içinde düz Markdown dosyası olarak durur. Hiçbir şey internete gönderilmez.

### Kurulum

Gerekenler: Windows 10/11, Python 3.10+.

```powershell
git clone https://github.com/yusufcakcr/yakala.git
cd yakala
python -m pip install -r requirements.txt   # Pillow, yalnız ekran görüntüsü için
python -m yakala install                    # açılışa ekler ve dinleyiciyi başlatır
python -m yakala install-skill              # Claude Code skill'ini kurar (isteğe bağlı)
```

İngilizce arayüz için `python -m yakala install --lang en`.

### Kullanım

| Komut | Ne yapar |
|---|---|
| `python -m yakala status` | Dinleyici çalışıyor mu, kaç kart bekliyor |
| `python -m yakala restart` | `config.json`'ı değiştirdikten sonra yeniden başlatır |
| `python -m yakala uninstall` | Açılıştan çıkarır, dinleyiciyi durdurur (kartlar silinmez) |

Pencerede: **Enter** kaydeder, **Esc** kapatır, üst şeritten tutup sürükleyebilirsin.

### Ayarlar

`Belgeler\Yakala\config.json`:

```json
{
  "language": "tr",
  "hotkey": "ctrl+alt+b",
  "tags": ["Fikir", "Okunacak", "İzlenecek", "İş", "Araştır"],
  "clipboard_fresh_seconds": 120,
  "screenshot_default": false
}
```

- `hotkey`: `ctrl`, `alt`, `shift`, `win` ile bir harf, rakam, `space` ya da `f1`–`f24`. Örnek: `win+shift+s`.
- `tags`: istediğin kadar etiket. Boş liste verirsen çipler gizlenir.
- Veri klasörünü değiştirmek için `YAKALA_HOME` ortam değişkenini kullan.

### Kart biçimi

```markdown
---
date: "2026-11-04T19:14:05"
source: "https://example.com/second-brain"
note: "Notları tek yerde toplama yöntemi, denenecek"
tag: "Okunacak"
window: "İkinci beyin nasıl kurulur? — Örnek Blog - Google Chrome"
app: "chrome.exe"
screenshot: ""
---
```

### Ajanla işleme

`skills/yakala-process/SKILL.md`, Claude Code için hazır bir skill. Kartları okur. YouTube'da `yt-dlp` ile altyazıyı alır, diğer bağlantılarda sayfanın metnini alır.
Bir hafıza ya da not sistemin varsa özü oraya, yoksa `processed\DIGEST.md` dosyasına yazar. İşlenen kartı `processed\` klasörüne taşır.
Skill düz metin olduğu için başka ajanlarda da (Codex, Cursor vb.) talimat olarak kullanabilirsin.

---

## English

<p align="center"><img src="docs/screenshot-en.png" width="540" alt="Yakala capture window (English)"></p>

You see a video, an article, a job post or a message, and you have no time for it right now.
Press **Ctrl+Alt+B**. A small card opens, you write two words about *why* you are saving it, and you press Enter.
Everything piles up in one inbox. Later, tell Claude Code (or another agent) **"process my captures"**.
It reads the subtitles or the page, pulls out what matters for your note, and files it into your notes.

### What it captures

- **Browser URL:** the address of the open page in Chrome, Edge, Brave, Opera, Vivaldi and Firefox, read via UI Automation.
- **Clipboard:** a link or text you copied in the last 2 minutes. Older copies are ignored.
- **Window:** the title and the app name.
- **Screenshot:** optionally, the window as it was when you pressed the hotkey (off by default).
- **Tag:** one-click chips (Idea, Read later, Watch later, Work, Research), configurable.

Cards are plain Markdown files in `Documents\Yakala\inbox\`. Nothing is sent anywhere.

### Install

Requirements: Windows 10/11, Python 3.10+.

```powershell
git clone https://github.com/yusufcakcr/yakala.git
cd yakala
python -m pip install -r requirements.txt   # Pillow, only needed for screenshots
python -m yakala install --lang en          # adds to startup and starts the listener
python -m yakala install-skill              # installs the Claude Code skill (optional)
```

### Usage

| Command | What it does |
|---|---|
| `python -m yakala status` | Is the listener running, how many cards are waiting |
| `python -m yakala restart` | Restart after editing `config.json` |
| `python -m yakala uninstall` | Remove from startup and stop the listener (cards are kept) |

In the window: **Enter** saves, **Esc** closes, drag it by the header.

### Settings

`Documents\Yakala\config.json`: `language` (`tr`/`en`), `hotkey` (e.g. `ctrl+alt+b`, `win+shift+s`, `alt+f5`), `tags` (an empty list hides the chips),
`clipboard_fresh_seconds` and `screenshot_default`. Set `YAKALA_HOME` to move the data folder.

### Processing with an agent

`skills/yakala-process/SKILL.md` is a ready-made Claude Code skill. It reads each card. For YouTube it gets the subtitles with `yt-dlp`; for other links it fetches the page.
It files the takeaway into your memory or notes system, or into `processed\DIGEST.md` if you have none, and moves the card to `processed\`.
The skill is plain text, so other agents (Codex, Cursor, …) can use it as instructions too.

### Tests

```powershell
python -m unittest discover -s tests
```

### Credits

The idea comes from the *Yakala* feature of [avenoxbeyin](https://github.com/avenoxai/avenoxbeyin) by Avenox (MIT).
This is a separate, standalone implementation that does not need the rest of that system.

## License

MIT
