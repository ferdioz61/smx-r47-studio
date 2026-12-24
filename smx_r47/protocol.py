"""Rampage SMX-R47 X-JAMMER (30fa:1040, Instant A725) HID protokolü ve güvenlik kilidi."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

VENDOR_ID = 0x30FA
PRODUCT_ID = 0x1040
REPORT_ID = 0x07
REPORT_SIZE = 8
USAGE_PAGE = 0xFF01

# Korunmalı EEPROM bölgesi (Magic header, PID 0x1040, VID 0x30FA)
SAFE_EEPROM_WRITE_MIN = 0x0008
SAFE_EEPROM_WRITE_MAX = 0x0100  # exclusive

# Donanım makro alanı (3 slot × max 40 byte = 120 byte güvenli bölge)
ADDR_MACROS = 0x0080
MAX_MACRO_SLOTS = 3
MACRO_SLOT_SIZE = 40
MAX_MACRO_BYTES = MAX_MACRO_SLOTS * MACRO_SLOT_SIZE  # 120 byte (0x0080..0x00F7)

# İzin verilen Report ID 0x07 komut aileleri (whitelist)
ALLOWED_OPCODES = frozenset({0x11, 0x13, 0x14, 0x18, 0x20})
ALLOWED_EEPROM_SUBOPCODES = frozenset({0x00, 0x03, 0x05, 0x09, 0x10})

# Resmi sürücü (.rdata 0x18cb48) + fabrika 5-bit indeksli DPI değerleri (0..18)
DPI_VALUES: List[int] = [
    200, 400, 600, 800, 1000, 1200, 1200, 1600,
    1600, 2000, 2400, 2400, 2400, 3200, 4000, 4800,
    5600, 6400, 7200,
]

# Resmi sürücü (.rdata 0x18bd18) LED modları
LED_MODES: List[Tuple[int, str]] = [
    (0, "DPI Nefes Alma (Breathing)"),
    (1, "Döngülü Nefes (Cycle Breath)"),
    (2, "Sabit Renk (Constantly)"),
    (3, "Akan Su (Flow Water)"),
    (4, "Tekli Akış (Single Water)"),
    (5, "Kuyruklu Yıldız (Comet Tail)"),
    (6, "Neon"),
    (7, "Ambilight"),
    (8, "Titreşim (Flicker)"),
    (9, "Star Trek"),
    (10, "Su Dalgası (Water)"),
    (11, "Büyüleyici (Enraptured)"),
    (12, "Tuş Tepkili (Button Response)"),
    (13, "Kapalı / Sessiz (Off)"),
    (14, "Tek Renk Nefes (Single Breath)"),
]

# 4-bit RGB hızlı renk paleti (16 hazır renk)
QUICK_PALETTE_RGB4: List[Tuple[str, Tuple[int, int, int]]] = [
    ("Kırmızı", (15, 0, 0)),
    ("Turuncu", (15, 6, 0)),
    ("Sarı", (15, 15, 0)),
    ("Limon", (9, 15, 0)),
    ("Yeşil", (0, 15, 0)),
    ("Nane", (0, 15, 8)),
    ("Camgöbeği", (0, 15, 15)),
    ("Buz Mavi", (0, 8, 15)),
    ("Mavi", (0, 0, 15)),
    ("Lacivert", (3, 0, 12)),
    ("Mor", (9, 0, 15)),
    ("Macenta", (15, 0, 15)),
    ("Pembe", (15, 4, 9)),
    ("Beyaz", (15, 15, 15)),
    ("Gümüş", (9, 9, 9)),
    ("Kapalı", (0, 0, 0)),
]

# Resmi sürücü (skin_main_en.ini [FUN_STRING]) tuş eylem kodları
BUTTON_ACTIONS: List[Tuple[int, str]] = [
    (0x00, "Devre Dışı"),
    (0x21, "Sol Tık"),
    (0x22, "Orta Tık"),
    (0x23, "Sağ Tık"),
    (0x24, "Geri (Backward)"),
    (0x25, "İleri (Forward)"),
    (0x06, "DPI Döngü"),
    (0x0E, "Ateş Tuşu (Fire)"),
    (0x0F, "LED Döngü"),
    (0x10, "DPI+"),
    (0x11, "DPI-"),
    (0x0D, "Çift Tık"),
    (0x0C, "Masaüstünü Göster"),
    (0x17, "Tarayıcı"),
    (0x18, "Medya Oynatıcı"),
    (0x19, "E-Posta"),
    (0x1A, "Ses+"),
    (0x1B, "Ses-"),
    (0x1C, "Önceki Parça"),
    (0x1D, "Sonraki Parça"),
    (0x1E, "Sessize Al"),
    (0x1F, "Oynat / Duraklat"),
    (0x20, "Hesap Makinesi / Varsayılan"),
    (0x26, "Makro Slot 1"),
    (0x27, "Makro Slot 2"),
    (0x28, "Makro Slot 3"),
]

BUTTON_NAMES: List[str] = [
    "1. Sol Tık",
    "2. Orta Tık (Tekerlek)",
    "3. Sağ Tık",
    "4. Yan Geri",
    "5. Yan İleri",
    "6. DPI Döngü",
    "7. Ek / Ateş Tuşu",
]

# Basit makro tuş adı → HID usage kodu (1 byte)
KEY_TO_HID: dict[str, int] = {
    "Sol Tık": 0xF1, "Orta Tık": 0xF2, "Sağ Tık": 0xF3,
    "A": 0x04, "B": 0x05, "C": 0x06, "D": 0x07, "E": 0x08, "F": 0x09,
    "G": 0x0A, "H": 0x0B, "I": 0x0C, "J": 0x0D, "K": 0x0E, "L": 0x0F,
    "M": 0x10, "N": 0x11, "O": 0x12, "P": 0x13, "Q": 0x14, "R": 0x15,
    "S": 0x16, "T": 0x17, "U": 0x18, "V": 0x19, "W": 0x1A, "X": 0x1B,
    "Y": 0x1C, "Z": 0x1D,
    "1": 0x1E, "2": 0x1F, "3": 0x20, "4": 0x21, "5": 0x22,
    "6": 0x23, "7": 0x24, "8": 0x25, "9": 0x26, "0": 0x27,
    "Enter": 0x28, "Escape": 0x29, "Backspace": 0x2A, "Tab": 0x2B,
    "Space": 0x2C, "F1": 0x3A, "F2": 0x3B, "F3": 0x3C, "F4": 0x3D,
    "F5": 0x3E, "F6": 0x3F, "F7": 0x40, "F8": 0x41, "F9": 0x42,
    "F10": 0x43, "F11": 0x44, "F12": 0x45,
    "Right": 0x4F, "Left": 0x50, "Down": 0x51, "Up": 0x52,
    "Ctrl": 0xE0, "Shift": 0xE1, "Alt": 0xE2, "Meta": 0xE3,
}
HID_TO_KEY: dict[int, str] = {v: k for k, v in KEY_TO_HID.items()}

ACTION_TO_CODE = {"press": 0x00, "down": 0x01, "up": 0x02}
CODE_TO_ACTION = {v: k for k, v in ACTION_TO_CODE.items()}

# EEPROM kritik adresleri (salt-okunur dump ve statik analizle doğrulandı)
ADDR_BUTTONS = 0x0008
ADDR_DPI = 0x0010
ADDR_LED = 0x0018
ADDR_DPI_COLORS = 0x0020
ADDR_USER_COLORS = 0x0028
ADDR_ADVANCED = 0x0030
ADDR_LED_EXTRA = 0x0038


class SafetyViolationError(ValueError):
    """Doğrulanmamış veya tehlikeli bir HID paketi engellendiğinde fırlatılır."""


def validate_packet(packet: bytes | bytearray) -> bytes:
    """Tüm giden HID Feature Report paketlerini katı whitelist'ten geçirir."""
    raw = bytes(packet)
    if len(raw) != REPORT_SIZE:
        raise SafetyViolationError(f"Geçersiz paket uzunluğu: {len(raw)} (beklenen {REPORT_SIZE})")
    if raw[0] != REPORT_ID:
        raise SafetyViolationError(f"İzinsiz Report ID: {raw[0]:#04x} (yalnızca {REPORT_ID:#04x})")
    opcode = raw[1]
    if opcode not in ALLOWED_OPCODES:
        raise SafetyViolationError(f"Whitelist dışı opcode engellendi: {opcode:#04x}")

    if opcode == 0x18:
        sub = raw[2]
        if sub not in ALLOWED_EEPROM_SUBOPCODES:
            raise SafetyViolationError(f"Whitelist dışı EEPROM alt komutu engellendi: {sub:#04x}")
        addr = raw[4] | (raw[5] << 8)
        if sub in (0x03, 0x09):
            if addr < SAFE_EEPROM_WRITE_MIN or addr >= SAFE_EEPROM_WRITE_MAX:
                raise SafetyViolationError(
                    f"Korumalı EEPROM adresine yazma engellendi: {addr:#06x} "
                    f"(izinli aralık: {SAFE_EEPROM_WRITE_MIN:#06x}..{SAFE_EEPROM_WRITE_MAX-1:#06x})"
                )
        elif sub == 0x05:
            if addr >= 0x0200:
                raise SafetyViolationError(f"Aralık dışı EEPROM okuma engellendi: {addr:#06x}")
    elif opcode == 0x11:
        if raw[2] not in (0x00, 0x02):
            raise SafetyViolationError(f"Geçersiz LED önizleme alt komutu: {raw[2]:#04x}")

    return raw


def clamp4(val: int) -> int:
    return max(0, min(15, int(val)))


def rgb4_to_hw4(rgb4: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """Instant A725 active-low 4-bit PWM dönüşümü (0=tam parlak, 15=kapalı)."""
    return (15 - clamp4(rgb4[0]), 15 - clamp4(rgb4[1]), 15 - clamp4(rgb4[2]))


def hw4_to_rgb4(hw4: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """Active-low 4-bit donanım değerini görünür RGB4 değerine çevirir."""
    return (15 - clamp4(hw4[0]), 15 - clamp4(hw4[1]), 15 - clamp4(hw4[2]))


def rgb8_to_rgb4(r: int, g: int, b: int) -> Tuple[int, int, int]:
    return (clamp4(round(r / 17)), clamp4(round(g / 17)), clamp4(round(b / 17)))


def rgb4_to_rgb8(r4: int, g4: int, b4: int) -> Tuple[int, int, int]:
    return (clamp4(r4) * 17, clamp4(g4) * 17, clamp4(b4) * 17)


def rgb4_to_hex(rgb4: Tuple[int, int, int]) -> str:
    r, g, b = rgb4_to_rgb8(*rgb4)
    return f"#{r:02x}{g:02x}{b:02x}"


def build_eeprom_read_packet(addr: int, idx: int, length: int) -> bytes:
    if not (1 <= length <= 8):
        raise ValueError("Okuma uzunluğu 1..8 aralığında olmalıdır")
    return validate_packet(bytes([
        REPORT_ID, 0x18, 0x05,
        idx & 0xFF,
        addr & 0xFF,
        (addr >> 8) & 0xFF,
        0x00,
        (length - 1) & 0xFF,
    ]))


def build_eeprom_stage_packet(addr: int, idx: int, value: int, length: int) -> bytes:
    if not (1 <= length <= 8):
        raise ValueError("Yazma uzunluğu 1..8 aralığında olmalıdır")
    return validate_packet(bytes([
        REPORT_ID, 0x18, 0x03,
        idx & 0xFF,
        addr & 0xFF,
        (addr >> 8) & 0xFF,
        value & 0xFF,
        (length - 1) & 0xFF,
    ]))


def build_eeprom_commit_packet(addr: int, length: int) -> bytes:
    return validate_packet(bytes([
        REPORT_ID, 0x18, 0x09,
        0x00,
        addr & 0xFF,
        (addr >> 8) & 0xFF,
        0x00,
        (length - 1) & 0xFF,
    ]))


def build_eeprom_end_packet(addr: int = 0) -> bytes:
    return validate_packet(bytes([
        REPORT_ID, 0x18, 0x00,
        0x00,
        addr & 0xFF,
        (addr >> 8) & 0xFF,
        0x00,
        0x00,
    ]))


def build_reload_packets() -> List[bytes]:
    return [
        validate_packet(bytes([REPORT_ID, 0x18, 0x10, 0x00, 0x00, 0x00, 0x00, 0x00])),
        build_eeprom_end_packet(0),
    ]


def build_dpi_color_packet(dpi_level: int, rgb4: Tuple[int, int, int]) -> bytes:
    """Doğrudan canlı RGB önizleme paketi (30fa:1040, terslenmemiş 4-bit RGB, zone 0..7)."""
    r, g, b = clamp4(rgb4[0]), clamp4(rgb4[1]), clamp4(rgb4[2])
    lvl = max(0, min(7, int(dpi_level)))
    return validate_packet(bytes([
        REPORT_ID,
        0x14,
        ((lvl & 0x07) << 5) | g,
        (r << 4) | b,
        0x00, 0x00, 0x00, 0x00,
    ]))


def build_led_preview_packet(
    mode: int,
    speed: int = 2,
    brightness: int = 4,
    direction: int = 0,
    symmetry: bool = False,
    cycle_mask: int = 0x7F,
) -> bytes:
    """Doğrudan canlı RAM LED efekt paketi (30fa:1040, sıfır EEPROM yazması)."""
    m = max(0, min(13, int(mode)))
    spd = max(0, min(5, int(speed)))
    brt = max(0, min(4, int(brightness)))
    is_single = m in (2, 4, 13)
    b3 = 0x87 if m == 13 else (0x80 | ((m & 0x07) << 4) | (spd & 0x07))
    return validate_packet(bytes([
        REPORT_ID,
        0x13,
        0x80 if is_single else 0xFF,
        b3 & 0xFF,
        0x1B,
        brt & 0x07,
        0x80 if m >= 8 else 0x00,
        0x02,
    ]))


def build_led_control_packet(enable_preview: bool) -> bytes:
    return validate_packet(bytes([REPORT_ID, 0x11, 0x02 if enable_preview else 0x00, 0, 0, 0, 0, 0]))


def build_wake_packet() -> bytes:
    return validate_packet(bytes([REPORT_ID, 0x20, 0, 0, 0, 0, 0, 0]))


@dataclass
class MacroStep:
    key: str
    delay_ms: int = 20
    action: str = "press"  # "down", "up", "press"


@dataclass
class MacroDef:
    name: str
    repeat_mode: str = "once"  # "once", "hold", "toggle", "count"
    repeat_count: int = 1
    steps: List[MacroStep] = field(default_factory=list)


def macro_byte_size(macros: List[MacroDef]) -> int:
    """Kodlanacak toplam makro byte sayısı (başlık + adım başına 2 byte)."""
    total = 0
    for m in macros[:MAX_MACRO_SLOTS]:
        total += 2 + len(m.steps) * 2
    return total


def encode_macro_blocks(macros: List[MacroDef]) -> List[Tuple[int, bytes]]:
    """En fazla 3 makro slotunu 0x0080..0x00F7 (120 byte) içine 8-byte bloklar olarak kodlar."""
    used = macro_byte_size(macros)
    if used > MAX_MACRO_BYTES:
        raise ValueError(f"Makro boyutu donanım sınırını aşıyor: {used} / {MAX_MACRO_BYTES} byte")

    buf = bytearray(MAX_MACRO_BYTES)
    repeat_map = {"once": 0, "hold": 1, "toggle": 2, "count": 3}
    for slot_idx, m in enumerate(macros[:MAX_MACRO_SLOTS]):
        base = slot_idx * MACRO_SLOT_SIZE
        max_steps = (MACRO_SLOT_SIZE - 2) // 2
        steps = m.steps[:max_steps]
        rep_code = repeat_map.get(m.repeat_mode, 0) & 0x03
        buf[base] = (rep_code << 6) | (len(steps) & 0x3F)
        buf[base + 1] = max(1, min(255, int(m.repeat_count))) if rep_code == 3 else 0x00
        for s_idx, st in enumerate(steps):
            off = base + 2 + s_idx * 2
            code = KEY_TO_HID.get(st.key, 0x2C) & 0xFF
            act = ACTION_TO_CODE.get(st.action, 0) & 0x03
            delay_units = max(1, min(63, int(round(st.delay_ms / 10))))
            buf[off] = code
            buf[off + 1] = (act << 6) | delay_units

    blocks: List[Tuple[int, bytes]] = []
    for off in range(0, MAX_MACRO_BYTES, 8):
        blocks.append((ADDR_MACROS + off, bytes(buf[off:off + 8])))
    return blocks


def decode_macros_from_eeprom(dump: bytes) -> List[MacroDef]:
    """0x0080..0x00F7 aralığından makro slotlarını çözer."""
    if len(dump) < ADDR_MACROS + MAX_MACRO_BYTES:
        return []
    rep_rev = {0: "once", 1: "hold", 2: "toggle", 3: "count"}
    macros: List[MacroDef] = []
    for slot_idx in range(MAX_MACRO_SLOTS):
        base = ADDR_MACROS + slot_idx * MACRO_SLOT_SIZE
        hdr = dump[base]
        count = hdr & 0x3F
        if count == 0 or count > (MACRO_SLOT_SIZE - 2) // 2:
            continue
        rep_mode = rep_rev.get((hdr >> 6) & 0x03, "once")
        rep_count = max(1, dump[base + 1]) if rep_mode == "count" else 1
        steps: List[MacroStep] = []
        for s_idx in range(count):
            off = base + 2 + s_idx * 2
            code = dump[off]
            meta = dump[off + 1]
            act = CODE_TO_ACTION.get((meta >> 6) & 0x03, "press")
            delay_ms = max(10, (meta & 0x3F) * 10)
            key_name = HID_TO_KEY.get(code, f"0x{code:02X}")
            steps.append(MacroStep(key=key_name, delay_ms=delay_ms, action=act))
        macros.append(MacroDef(name=f"Makro Slot {slot_idx + 1}", repeat_mode=rep_mode, repeat_count=rep_count, steps=steps))
    return macros


@dataclass
class DpiStage:
    enabled: bool = True
    index: int = 6  # 0..18 5-bit index into DPI_VALUES
    color: Tuple[int, int, int] = (15, 0, 15)  # 4-bit RGB
    rgb8: Optional[Tuple[int, int, int]] = None  # Tam 8-bit RGB (kayıpsız round-trip için)

    @property
    def dpi(self) -> int:
        idx = max(0, min(len(DPI_VALUES) - 1, int(self.index)))
        return DPI_VALUES[idx]


@dataclass
class MouseProfile:
    name: str = "Varsayılan"
    led_mode: int = 2  # Sabit (fabrika 0xA0 -> 2)
    led_brightness: int = 11  # 0..15 (fabrika 0x0B)
    led_speed: int = 0  # 0..7 (fabrika 0)
    led_direction: int = 0  # 0..3
    led_symmetry: bool = False
    led_cycle_mask: int = 0x7F  # 7 user color enable bits
    user_colors: List[Tuple[int, int, int]] = field(
        default_factory=lambda: [
            (0, 0, 15),
            (15, 7, 3),
            (0, 7, 0),
            (15, 0, 11),
            (0, 15, 15),
            (15, 0, 0),
            (15, 7, 15),  # fabrika 0x3E=0xF7, 0x3F low=0xF
        ]
    )
    active_dpi_level: int = 1
    dpi_stages: List[DpiStage] = field(
        default_factory=lambda: [
            DpiStage(True, 6, (15, 0, 15)),   # 1200
            DpiStage(True, 8, (15, 0, 15)),   # 1600
            DpiStage(True, 12, (15, 0, 15)),  # 2400
            DpiStage(True, 13, (15, 0, 15)),  # 3200
            DpiStage(True, 15, (15, 15, 0)),  # 4800
            DpiStage(True, 18, (15, 0, 15)),  # 7200
        ]
    )
    fire_delay_ms: int = 48  # 0x06 * 8 = 48 ms (fabrika ~50 ms)
    buttons: List[int] = field(
        default_factory=lambda: [0x21, 0x22, 0x23, 0x24, 0x25, 0x06, 0x20]
    )
    macros: List[MacroDef] = field(default_factory=list)
    write_macros: bool = False
    # Fabrika byte korumaları (round-trip için JSON uyumlu List[int])
    _raw_led_hi: int = 0x10
    _raw_led_b3: int = 0x00
    _raw_led_b6: int = 0x01
    _raw_led_mode_hi: int = 0x0A
    _raw_30_tail: List[int] = field(default_factory=lambda: [0xFF, 0x00, 0x00, 0x00, 0x00, 0x00])
    _raw_38_head: List[int] = field(default_factory=lambda: [0xDE, 0x3C])
    _raw_38_mid: List[int] = field(default_factory=lambda: [0x00, 0x00, 0x00])
    _raw_3f_hi: int = 0x00

    def encode_eeprom_blocks(self, include_macros: bool = False) -> List[Tuple[int, bytes]]:
        """Profili doğrulanmış EEPROM bloklarına (addr, 8-byte data) dönüştürür."""
        btns = list(self.buttons[:7]) + [0x20] * max(0, 7 - len(self.buttons))
        blk_buttons = bytes(btns[:7] + [0x20])

        en_mask = 0
        for i, st in enumerate(self.dpi_stages[:6]):
            if st.enabled:
                en_mask |= (1 << i)
        idx = [max(0, min(31, int(st.index))) for st in self.dpi_stages[:6]]
        while len(idx) < 6:
            idx.append(6)

        hi_bits = 0
        for i, val in enumerate(idx):
            if val & 0x10:
                hi_bits |= (1 << i)

        blk_dpi = bytes([
            0x35, 0x00, 0x00,
            hi_bits & 0x3F,
            0x0A,
            ((idx[0] & 0x0F) << 4) | (idx[1] & 0x0F),
            ((idx[2] & 0x0F) << 4) | (idx[3] & 0x0F),
            ((idx[4] & 0x0F) << 4) | (idx[5] & 0x0F),
        ])

        fire_ticks = max(1, min(255, int(round(self.fire_delay_ms / 8))))
        spd = max(0, min(5, int(self.led_speed)))
        t30 = list(self._raw_30_tail) if len(self._raw_30_tail) == 6 else [0xFF, 0x00, 0x00, 0x00, 0x00, 0x00]
        b33 = t30[1]
        if self.led_mode == 13:
            led_c = 0x80 | (((self._raw_led_mode_hi & 0x07) << 4)) | 0x07
        elif self.led_mode == 12:
            led_c = 0x80 | 0x10 | 0x08 | spd
            b33 = b33 & 0x7F
        else:
            m = max(0, min(11, int(self.led_mode)))
            led_c = 0x80 | ((m & 0x07) << 4) | spd
            b33 = (b33 & 0x7F) | (0x80 if (m & 0x08) else 0x00)
        t30[1] = b33

        blk_led = bytes([
            (self._raw_led_hi & 0xF8) | (self.active_dpi_level & 0x07),
            en_mask & 0x3F,
            fire_ticks & 0xFF,
            self._raw_led_b3 & 0xFF,
            led_c & 0xFF,
            self.led_cycle_mask & 0x7F,
            self._raw_led_b6 & 0xFF,
            0x00,
        ])

        # 0x0020..0x0031 (18 byte): 6 DPI kademesi için doğrudan 8-bit ters RGB (255 - R, 255 - G, 255 - B)
        c18 = bytearray()
        for i in range(6):
            st = self.dpi_stages[i] if i < len(self.dpi_stages) else DpiStage()
            if st.rgb8 is not None and len(st.rgb8) == 3:
                r8, g8, b8 = (max(0, min(255, int(c))) for c in st.rgb8)
            else:
                r8, g8, b8 = rgb4_to_rgb8(*st.color)
            c18.extend([255 - r8, 255 - g8, 255 - b8])
        blk_col0 = bytes(c18[0:8])
        blk_col1 = bytes(c18[8:16])
        blk_30 = bytes(c18[16:18]) + bytes(t30)

        u6 = rgb4_to_hw4(self.user_colors[6] if len(self.user_colors) > 6 else (0, 8, 0))
        h38 = self._raw_38_head if len(self._raw_38_head) == 2 else [0xDE, 0x3C]
        m38 = self._raw_38_mid if len(self._raw_38_mid) == 3 else [0x00, 0x00, 0x00]
        b3a = ((1 if self.led_symmetry else 0) << 6) | ((self.led_direction & 0x03) << 4) | (clamp4(self.led_brightness))
        b3e = (u6[0] << 4) | u6[1]
        b3f = (self._raw_3f_hi & 0xF0) | u6[2]
        blk_38 = bytes([h38[0], h38[1], b3a, m38[0], m38[1], m38[2], b3e, b3f])

        blocks = [
            (ADDR_BUTTONS, blk_buttons),
            (ADDR_DPI, blk_dpi),
            (ADDR_LED, blk_led),
            (ADDR_DPI_COLORS, blk_col0),
            (ADDR_USER_COLORS, blk_col1),
            (ADDR_ADVANCED, blk_30),
            (ADDR_LED_EXTRA, blk_38),
        ]
        if include_macros or self.write_macros:
            blocks.extend(encode_macro_blocks(self.macros))
        return blocks

    @classmethod
    def decode_from_eeprom(cls, dump: bytes, name: str = "Cihazdan Okunan") -> "MouseProfile":
        """Gerçek 64+ byte EEPROM dump'ından profil okur."""
        if len(dump) < 0x40:
            raise ValueError(f"EEPROM dökümü çok kısa: {len(dump)} byte")
        prof = cls(name=name)
        prof.buttons = list(dump[ADDR_BUTTONS:ADDR_BUTTONS + 7])

        dpi_blk = dump[ADDR_DPI:ADDR_DPI + 8]
        hi_bits = dpi_blk[3] & 0x3F
        nibbles = [
            (dpi_blk[5] >> 4) & 0x0F, dpi_blk[5] & 0x0F,
            (dpi_blk[6] >> 4) & 0x0F, dpi_blk[6] & 0x0F,
            (dpi_blk[7] >> 4) & 0x0F, dpi_blk[7] & 0x0F,
        ]

        led_blk = dump[ADDR_LED:ADDR_LED + 8]
        prof._raw_led_hi = led_blk[0] & 0xF8
        prof.active_dpi_level = led_blk[0] & 0x07
        en_mask = led_blk[1] & 0x3F
        prof.fire_delay_ms = max(8, led_blk[2] * 8)
        prof._raw_led_b3 = led_blk[3]
        led_c = led_blk[4]
        b33 = dump[ADDR_ADVANCED + 3]
        prof._raw_led_mode_hi = (led_c >> 4) & 0x07
        if (led_c & 0x07) == 0x07:
            prof.led_mode = 13
            prof.led_speed = 2
        elif led_c & 0x08:
            prof.led_mode = 12
            prof.led_speed = min(5, led_c & 0x07)
        else:
            prof.led_mode = ((led_c >> 4) & 0x07) | (8 if (b33 & 0x80) else 0)
            prof.led_speed = min(5, led_c & 0x07)
        prof.led_cycle_mask = led_blk[5] & 0x7F
        prof._raw_led_b6 = led_blk[6]

        c18 = dump[ADDR_DPI_COLORS:ADDR_DPI_COLORS + 18]
        prof._raw_30_tail = list(dump[ADDR_ADVANCED + 2:ADDR_ADVANCED + 8])
        stages: List[DpiStage] = []
        for i in range(6):
            enabled = bool(en_mask & (1 << i))
            idx = (((hi_bits >> i) & 1) << 4) | nibbles[i]
            r8 = 255 - c18[i * 3]
            g8 = 255 - c18[i * 3 + 1]
            b8 = 255 - c18[i * 3 + 2]
            stages.append(DpiStage(enabled=enabled, index=idx, color=rgb8_to_rgb4(r8, g8, b8), rgb8=(r8, g8, b8)))
        prof.dpi_stages = stages

        b38 = dump[ADDR_LED_EXTRA:ADDR_LED_EXTRA + 8]
        prof._raw_38_head = [b38[0], b38[1]]
        prof._raw_38_mid = [b38[3], b38[4], b38[5]]
        prof.led_symmetry = bool(b38[2] & 0x40)
        prof.led_direction = (b38[2] >> 4) & 0x03
        prof.led_brightness = b38[2] & 0x0F
        prof._raw_3f_hi = b38[7] & 0xF0
        u6 = hw4_to_rgb4(((b38[6] >> 4) & 0x0F, b38[6] & 0x0F, b38[7] & 0x0F))
        prof.user_colors[6] = u6

        if len(dump) >= ADDR_MACROS + MAX_MACRO_BYTES:
            prof.macros = decode_macros_from_eeprom(dump)
        return prof

    def build_preview_packets(self, color_override: Tuple[int, int, int] | None = None) -> List[bytes]:
        """EEPROM'a yazmadan canlı RAM önizleme paketlerini üretir (30fa:1040, reload dahil)."""
        target_mode = 2 if color_override is not None else min(13, int(self.led_mode))
        col = color_override
        if col is None and target_mode in (0, 2, 4):
            col = self.dpi_stages[min(self.active_dpi_level, len(self.dpi_stages) - 1)].color

        pkts: List[bytes] = []
        if col is not None:
            for zone in range(8):
                pkts.append(build_dpi_color_packet(zone, col))
        pkts.append(
            build_led_preview_packet(
                mode=target_mode,
                speed=self.led_speed,
                brightness=min(4, self.led_brightness),
            )
        )
        if col is not None:
            for zone in range(8):
                pkts.append(build_dpi_color_packet(zone, col))
        pkts.extend(build_reload_packets())
        return pkts
