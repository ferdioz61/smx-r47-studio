"""SMX-R47 v2 protokol, güvenlik kilidi, makro ve profil birim testleri."""

from __future__ import annotations

import os
import tempfile
import unittest

from smx_r47.device import SmxR47Device
from smx_r47.profiles import ProfileStore
from smx_r47.protocol import (
    ADDR_BUTTONS,
    ADDR_DPI,
    ADDR_LED,
    ADDR_LED_EXTRA,
    MAX_MACRO_BYTES,
    MacroDef,
    MacroStep,
    MouseProfile,
    SafetyViolationError,
    build_dpi_color_packet,
    build_eeprom_commit_packet,
    build_eeprom_read_packet,
    build_eeprom_stage_packet,
    build_led_preview_packet,
    decode_macros_from_eeprom,
    encode_macro_blocks,
    validate_packet,
)


class TestSafetyAndProtocol(unittest.TestCase):
    def test_blocks_protected_header_write(self) -> None:
        with self.assertRaises(SafetyViolationError):
            build_eeprom_stage_packet(0x0000, 0, 0xFF, 8)
        with self.assertRaises(SafetyViolationError):
            build_eeprom_commit_packet(0x0004, 8)

    def test_blocks_unknown_opcode(self) -> None:
        with self.assertRaises(SafetyViolationError):
            validate_packet(bytes([0x07, 0x99, 0, 0, 0, 0, 0, 0]))

    def test_blocks_wrong_report_id(self) -> None:
        with self.assertRaises(SafetyViolationError):
            validate_packet(bytes([0x01, 0x18, 0x05, 0, 0x10, 0, 0, 7]))

    def test_blocks_wrong_length(self) -> None:
        with self.assertRaises(SafetyViolationError):
            validate_packet(bytes([0x07, 0x18, 0x05]))

    def test_blocks_out_of_range_write(self) -> None:
        with self.assertRaises(SafetyViolationError):
            build_eeprom_stage_packet(0x0100, 0, 0x00, 8)

    def test_allows_safe_read_and_write(self) -> None:
        r = build_eeprom_read_packet(0x0018, 2, 8)
        self.assertEqual(r, bytes([0x07, 0x18, 0x05, 2, 0x18, 0x00, 0x00, 7]))
        w = build_eeprom_stage_packet(0x0010, 0, 0x35, 8)
        self.assertEqual(w, bytes([0x07, 0x18, 0x03, 0, 0x10, 0x00, 0x35, 7]))

    def test_dpi_color_packet_matches_disassembly(self) -> None:
        # 30fa:1040 canlı önizleme (0x07 0x14): terslenmemiş 4-bit RGB, zone 0..7
        pkt = build_dpi_color_packet(3, (15, 0, 15))
        self.assertEqual(pkt[:4], bytes([0x07, 0x14, (3 << 5) | 0x00, 0xFF]))

    def test_led_preview_packet(self) -> None:
        # 30fa:1040 doğrulanmış 0x07 0x13 paketi
        p2 = build_led_preview_packet(mode=2, speed=3, brightness=4)
        self.assertEqual(p2, bytes([0x07, 0x13, 0x80, 0xA3, 0x1B, 0x04, 0x00, 0x02]))
        p8 = build_led_preview_packet(mode=8, speed=0, brightness=4)
        self.assertEqual(p8, bytes([0x07, 0x13, 0xFF, 0x80, 0x1B, 0x04, 0x80, 0x02]))
        poff = build_led_preview_packet(mode=13, speed=2, brightness=4)
        self.assertEqual(poff, bytes([0x07, 0x13, 0x80, 0x87, 0x1B, 0x04, 0x80, 0x02]))

    def test_factory_backup_7block_roundtrip(self) -> None:
        backup = os.path.join(os.path.dirname(__file__), "..", "backups", "factory_backup.bin")
        if not os.path.exists(backup):
            self.skipTest("factory_backup.bin yok")
        with open(backup, "rb") as f:
            data = f.read()
        self.assertEqual(data[3:7], bytes([0x40, 0x10, 0xFA, 0x30]))  # PID:VID LE
        prof = MouseProfile.decode_from_eeprom(data)
        self.assertEqual([s.index for s in prof.dpi_stages], [6, 8, 12, 13, 15, 18])
        self.assertEqual(prof.active_dpi_level, 1)
        self.assertEqual(prof.led_mode, 2)
        # Doğrulanmış 18-byte ters 8-bit RGB tablosu (0x0020..0x0031): 255 - byte
        self.assertEqual(prof.dpi_stages[0].rgb8, (15, 0, 240))   # mavi
        self.assertEqual(prof.dpi_stages[1].rgb8, (255, 15, 0))   # kırmızı
        self.assertEqual(prof.dpi_stages[2].rgb8, (240, 255, 0))  # sarı
        blocks = dict(prof.encode_eeprom_blocks())
        for addr in (ADDR_BUTTONS, ADDR_DPI, ADDR_LED, 0x0020, 0x0028, 0x0030, ADDR_LED_EXTRA):
            self.assertEqual(blocks[addr], data[addr:addr + 8], f"Mismatch at {addr:#06x}")

    def test_led_off_encoding(self) -> None:
        prof = MouseProfile(led_mode=13)
        blk = dict(prof.encode_eeprom_blocks())[ADDR_LED]
        self.assertEqual(blk[4] & 0x07, 0x07)

    def test_macro_encode_decode_roundtrip(self) -> None:
        m = MacroDef(
            name="Test",
            repeat_mode="count",
            repeat_count=3,
            steps=[MacroStep("W", 30, "press"), MacroStep("Space", 50, "down")],
        )
        blocks = encode_macro_blocks([m])
        self.assertEqual(len(blocks), MAX_MACRO_BYTES // 8)
        raw = bytearray(0x0100)
        for addr, blk in blocks:
            raw[addr:addr + 8] = blk
        decoded = decode_macros_from_eeprom(bytes(raw))
        self.assertEqual(len(decoded), 1)
        self.assertEqual(decoded[0].repeat_mode, "count")
        self.assertEqual(decoded[0].repeat_count, 3)
        self.assertEqual(decoded[0].steps[0].key, "W")
        self.assertEqual(decoded[0].steps[0].delay_ms, 30)

    def test_macro_capacity_overflow_raises(self) -> None:
        big = [MacroDef(name=f"M{i}", steps=[MacroStep("A", 20, "press")] * 25) for i in range(3)]
        with self.assertRaises(ValueError):
            encode_macro_blocks(big)

    def test_dry_run_device_apply(self) -> None:
        logs = []
        dev = SmxR47Device(dry_run=True, log_callback=logs.append)
        prof = MouseProfile(name="Test")
        dev.apply_preview(prof)
        dev.apply_profile(prof)
        self.assertGreater(len(logs), 50)

    def test_i18n_tr_en_key_parity(self) -> None:
        from smx_r47.i18n import STRINGS
        self.assertEqual(set(STRINGS["tr"].keys()), set(STRINGS["en"].keys()))

    def test_profile_store_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "profiles.json")
            store = ProfileStore(path)
            store.upsert(MouseProfile(name="Özel", led_mode=6, led_brightness=9))
            store.active_name = "Özel"
            store.save()
            store2 = ProfileStore(path)
            p = store2.get("Özel")
            self.assertEqual(p.led_mode, 6)
            self.assertEqual(p.led_brightness, 9)


if __name__ == "__main__":
    unittest.main()
