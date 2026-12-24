# Rampage SMX-R47 X-JAMMER (`30fa:1040`) HID Protokol Belgeleri

Bu belge, resmi Segment/Rampage SMX-R47 Windows sürücüsünün (`SMX-R47 X-JAMMER.exe` → InstallShield `ISSetupStream` v3 → `X-JAMMER GAMING MOUE.msi` → `Data1.cab` → `gaming_mouse_3.0.exe`) statik analizi ve bağlı donanım üzerinden yapılan **salt-okunur** EEPROM doğrulamasıyla oluşturulmuştur.

## 1. Cihaz Kimliği ve HID Arayüzü

| Özellik | Değer |
|---|---|
| Üretici / Çip | Wuxi Instant Microelectronics (A725 / Low-Speed 125 Hz) |
| USB VID:PID | `0x30FA : 0x1040` |
| Ürün Dizgesi | `SMX-R47 Gaming mouse` (`FREENtAN`) |
| Kontrol Arayüzü | Interface 1 (`/dev/hidraw1`), Usage Page `0xFF01`, Usage `0x0001` |
| Rapor Türü | HID Feature Report, **Report ID `0x07`**, **8 byte** |

## 2. Güvenli Protokol Komutları (Whitelist)

Tüm paketler **tam 8 byte** uzunluğundadır ve `byte[0] == 0x07` ile başlar.

### 2.1 EEPROM Taşıma Katmanı (`0x07 0x18`)

| Alt Opcode (`byte[2]`) | İşlev | Paket Düzeni |
|---|---|---|
| `0x05` | Read Byte (Salt-okunur) | `[0x07, 0x18, 0x05, idx, addr_lo, addr_hi, 0x00, len-1]` → `Sleep(2ms)` → `GET_FEATURE` → `resp[1]` |
| `0x03` | Stage Byte (RAM tampon) | `[0x07, 0x18, 0x03, idx, addr_lo, addr_hi, value, len-1]` |
| `0x09` | Commit Block (EEPROM yaz) | `[0x07, 0x18, 0x09, 0x00, addr_lo, addr_hi, 0x00, len-1]` |
| `0x10` | Reload / Apply | `[0x07, 0x18, 0x10, 0x00, 0x00, 0x00, 0x00, 0x00]` |
| `0x00` | End Session | `[0x07, 0x18, 0x00, 0x00, addr_lo, addr_hi, 0x00, 0x00]` |

> **KRİTİK GÜVENLİK KİLİDİ:**
> `0x0000..0x0007` aralığı cihazın sihirli başlığını (`5A 03 A5`), PID (`1040`) ve VID (`30FA`) değerlerini içerir.
> `smx_r47/protocol.py` içindeki `validate_packet()` fonksiyonu `addr < 0x0008` veya `addr >= 0x0100` adreslerine yönelik tüm `0x03` / `0x09` yazma paketlerini koşulsuz olarak `ValueError` ile reddeder.

### 2.2 Doğrudan Kontrol Komutları

- **`0x07 0x14` (DPI LED Rengi Güncelleme — `0x430381`):**
  ```
  [0x07, 0x14, ((dpi_level & 0x07) << 5) | (G & 0x0F), ((R & 0x0F) << 4) | (B & 0x0F), 0x00, 0x00, 0x00, 0x00]
  ```
- **`0x07 0x13` (Doğrudan LED Mod/Parlaklık/Hız/Yön — `0x42cd90` / `0x4368c0`):**
  ```
  byte[0] = 0x07
  byte[1] = 0x13
  byte[2] = (led_flag << 7) | (mode & 0x7F)
  byte[3] = ((symmetry & 0x01) << 7) | ((direction & 0x01) << 4) | ((speed & 0x07))
  byte[4] = ((color_flags) << 4) | (brightness & 0x0F)
  byte[5] = extra & 0x07
  byte[6] = (macro_hi & 0x03)
  byte[7] = (macro_lo & 0xFF)
  ```
- **`0x07 0x11` (LED Önizleme):** `[0x07, 0x11, 0x00 | 0x02, 0, 0, 0, 0, 0]`
- **`0x07 0x20` (Wake / Ping):** `[0x07, 0x20, 0, 0, 0, 0, 0, 0]`

## 3. Gerçek Cihazdan Doğrulanan EEPROM Haritası (`factory_backup.bin`)

```
0x0000: 5a 03 a5 40 10 fa 30 10   <-- KORUMALI: Magic (5A..A5), PID (0x1040), VID (0x30FA)
0x0008: 21 22 23 24 25 06 20 20   <-- Tuş atamaları (K1..K8)
0x0010: 35 00 00 20 0a 68 cd f2   <-- DPI enable mask (0x13), bayrak (0x14), 6x4-bit DPI nibble (0x15..0x17)
0x0018: 11 3f 06 00 a0 7f 01 00   <-- LED modu, 6-bit maske (0x19), cycle/speed (0x1A), 7-renk maskesi (0x1D=0x7F)
0x0020: f0 ff 0f 00 f0 ff 0f 00   <-- DPI ve kullanıcı 4-bit RGB renk blokları
0x0028: ff ff 0f 00 ff 70 70 50   <-- Ek renk/aydınlatma blokları
0x0030: 3f 00 ff 00 00 00 00 00   <-- Gelişmiş performans / tepki ayarları
0x0038..0x007F                    <-- Ek tuş/makro tanımlayıcı ve profil tabloları
0x0080..0x00FF                    <-- Makro slotları ve zamanlama verisi
```

## 4. Resmi Sürücüden Çıkarılan Sabitler

- **DPI Değer Listesi (`.rdata` `0x18cb48`):** `200, 400, 600, 800, 1000, 1200, 1600, 2000, 2400, 3200, 4000, 4800` (ve donanım 16-seviyeli nibble ölçeği).
- **LED Modları (`.rdata` `0x18bd18`):** Breathing, Cycle breath, Constantly, Flow water, Single water, Comet tail, Neon, Ambilight, Flicker, Star Trek, Water, Enraptured, Button response, Mute, Single Breath.
- **Tuş Eylemleri (`skin_main_en.ini`):** Sol/Orta/Sağ Tık, Geri, İleri, DPI Döngü, DPI+, DPI-, Çift Tık, Ateş (Fire), LED Döngü, Multimedya, Kısayollar, Makro.
- **RGB Derinliği:** 4-bit kanal başına (`0..15`).
