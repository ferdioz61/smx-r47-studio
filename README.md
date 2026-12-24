<p align="center">
  <img src="assets/smx-r47-studio.svg" width="96" alt="SMX-R47 Studio Logo" />
</p>

<h1 align="center">SMX-R47 Studio</h1>

<p align="center">
  Native Linux (Qt6 / PySide6) configuration utility &amp; CLI for the <strong>Rampage SMX-R47 X-JAMMER</strong> gaming mouse (<code>30fa:1040</code>, Instant A725).
  <br/>
  <em>Built for Rampage SMX-R47 X-JAMMER (<code>30fa:1040</code>); may also work with other Instant A725/A825 OEM mice sharing VID:PID <code>30fa:1040</code>.</em>
  <br/>
  <strong>English &amp; Turkish (TR/EN) UI</strong> · <strong>Safety-locked EEPROM access</strong> · <strong>KDE Plasma friendly</strong>
</p>

<p align="center">
  <img src="assets/screenshot.png" alt="SMX-R47 Studio Screenshot" width="820" />
</p>

---

## Status (Tested vs Experimental)

> **Disclaimer:** This project is an unofficial community tool (`v1.0.0-beta`). Use it at your own risk. Always keep a read-only EEPROM backup before writing changes.

| Feature | Status | Notes |
|---|---|---|
| Live RAM LED Preview (`0x07 0x13` / `0x07 0x14`) | ✅ Verified on real hardware | Tested on Rampage SMX-R47 (`30fa:1040`); zero EEPROM wear |
| Persistent RGB / LED EEPROM write | ✅ Verified on real hardware | Exact 8-bit inverted RGB (`0x0020..0x0031`) verified |
| Factory backup & restore (`0x0008..0x003F`) | ✅ Verified on real hardware | Restored and verified bit-for-bit |
| 6-stage 5-bit DPI & rapid-fire delay | 🧪 Unit-tested / beta | Matches official driver & factory dump round-trip |
| Button remapping (7 buttons + left-click guard) | 🧪 Unit-tested / beta | Hardware testing ongoing |
| Hardware Macros (`0x0080..0x00F7`, 120 B) | 🧪 Unit-tested / beta | Live recorder & capacity guard implemented |
| KDE Plasma pointer/scroll speed (`kwriteconfig6`) | 🧪 Implemented | Calls `kwriteconfig6` + `qdbus6` KWin reconfigure |
| TR / EN Multi-language UI | ✅ Verified | Switchable live from the top bar or via `--lang tr\|en` |

---

## Safety Architecture

Budget Instant Microelectronics mice (`30fa:*`) can be soft-bricked if unverified commands or header bytes are written to flash. SMX-R47 Studio enforces multiple hard safety layers:

- **Header Write Lock:** `0x0000..0x0007` (magic `5A 03 A5`, PID `1040`, VID `30FA`) can **never** be written — `SafetyViolationError` is raised unconditionally.
- **Strict Opcode Whitelist:** Only verified `Report ID 0x07` 8-byte feature reports (`0x11`, `0x13`, `0x14`, `0x18`, `0x20`) are allowed.
- **Dry-Run Mode:** Simulate every command and inspect the live HID packet log without touching the mouse.
- **Read-Only Backup & Restore:** One-click EEPROM dump (`.bin`) and `restore-factory` recovery command.

---

## Installation

### Requirements
- Linux with `/dev/hidraw*` support
- Python 3.10+
- `PySide6>=6.6` (e.g., `pip install -r requirements.txt` or `sudo pacman -S pyside6`)

### Quick Setup
```bash
git clone https://github.com/ferdioz61/smx-r47-studio.git
cd smx-r47-studio
pip install -r requirements.txt

# Installs desktop shortcut, hicolor icon, optional autostart, and Fish command (`smx-r47`)
./packaging/install.sh

# Optional: install standalone udev rule (requires sudo)
./packaging/install.sh --udev
```

---

## Usage

### GUI
```bash
python3 main.py                # Auto-detects system language (TR/EN)
python3 main.py --lang en      # Force English UI
python3 main.py --lang tr      # Force Turkish UI
python3 main.py --dry-run      # Start in safe simulation mode
```

### CLI
```bash
python3 main.py --cli status
python3 main.py --cli dump --size 128 --out backup.bin
python3 main.py --cli led --mode 2 --speed 2 --brightness 4
python3 main.py --cli --dry-run apply "Office"
python3 main.py --cli restore-factory --file backups/factory_backup.bin
```

If you installed the Fish function via `./packaging/install.sh`:
```fish
smx-r47          # Launches GUI
smx-r47 status   # CLI status
```

---

## Running Tests

```bash
python3 -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen python3 main.py --smoke-test --lang en
QT_QPA_PLATFORM=offscreen python3 main.py --smoke-test --lang tr
```

---

## Credits & Acknowledgments

- Live RAM lighting & `0x0020..0x0031` 8-bit inverted RGB protocol reference verified against **[`Nithin1777/aula-f75-linux-control`](https://github.com/Nithin1777/aula-f75-linux-control)** (`aula_f75/mouse_protocol.py`).
- Static protocol notes in [`docs/PROTOCOL.md`](docs/PROTOCOL.md).

---

## Türkçe Özet

**SMX-R47 Studio**, **Rampage SMX-R47 X-JAMMER** (`30fa:1040`, Instant A725) oyuncu faresi için Linux üzerinde geliştirilmiş resmi olmayan **PySide6 (Qt6)** kontrol uygulaması ve CLI aracıdır. Canlı LED önizleme ve kalıcı EEPROM renk yazımı gerçek cihazda doğrulanmıştır; DPI, tuş atama ve makro özellikleri beta aşamasındadır. Tüm yazma işlemleri `0x0000..0x0007` güvenlik kilidi ve whitelist koruması altındadır.

---

## License

Released under the [MIT License](LICENSE).
