"""Linux hidraw üzerinden Rampage SMX-R47 X-JAMMER (30fa:1040) iletişimi."""

from __future__ import annotations

import fcntl
import glob
import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, List, Optional

from .protocol import (
    PRODUCT_ID,
    REPORT_ID,
    REPORT_SIZE,
    VENDOR_ID,
    MouseProfile,
    build_eeprom_commit_packet,
    build_eeprom_end_packet,
    build_eeprom_read_packet,
    build_eeprom_stage_packet,
    build_reload_packets,
    validate_packet,
)


def _ioc(dir_: int, type_: str, nr: int, size: int) -> int:
    return (dir_ << 30) | (size << 16) | (ord(type_) << 8) | nr


def _hidiocsfeature(length: int) -> int:
    return _ioc(3, "H", 0x06, length)


def _hidiocgfeature(length: int) -> int:
    return _ioc(3, "H", 0x07, length)


@dataclass
class DeviceInfo:
    path: str
    name: str
    vid: int
    pid: int
    writable: bool


def find_smx_r47() -> Optional[DeviceInfo]:
    """VID:PID 30fa:1040 ve Report ID 0x07 (Usage Page 0xFF01) arayüzünü bulur."""
    for sys_path in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        uevent_path = os.path.join(sys_path, "device", "uevent")
        rdesc_path = os.path.join(sys_path, "device", "report_descriptor")
        try:
            with open(uevent_path, "r", encoding="utf-8", errors="ignore") as f:
                uevent = f.read()
        except OSError:
            continue

        vid_pid_tag = f"{VENDOR_ID:08X}:{PRODUCT_ID:08X}"
        if vid_pid_tag not in uevent.upper():
            continue

        # Usage Page 0xFF01 (06 01 ff) ve Report ID 0x07 (85 07) kontrolü
        try:
            with open(rdesc_path, "rb") as f:
                rdesc = f.read()
        except OSError:
            continue
        if b"\x06\x01\xff" not in rdesc or b"\x85\x07" not in rdesc:
            continue

        name = "SMX-R47 Gaming mouse"
        for line in uevent.splitlines():
            if line.startswith("HID_NAME="):
                name = line.split("=", 1)[1].strip()
                break

        dev_node = os.path.join("/dev", os.path.basename(sys_path))
        writable = os.access(dev_node, os.R_OK | os.W_OK)
        return DeviceInfo(path=dev_node, name=name, vid=VENDOR_ID, pid=PRODUCT_ID, writable=writable)
    return None


class SmxR47Device:
    """Güvenli hidraw sürücüsü (whitelist + dry-run + zaman damgalı paket günlüğü)."""

    def __init__(
        self,
        dry_run: bool = False,
        log_callback: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.dry_run = dry_run
        self._log_cb = log_callback
        self.packet_log: List[str] = []
        self.info: Optional[DeviceInfo] = find_smx_r47()

    def refresh(self) -> Optional[DeviceInfo]:
        self.info = find_smx_r47()
        return self.info

    def _log(self, direction: str, packet: bytes, note: str = "") -> None:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        tag = "DRY" if self.dry_run else direction
        suffix = f"  # {note}" if note else ""
        line = f"[{ts}] {tag:3s} {packet.hex(' ')}{suffix}"
        self.packet_log.append(line)
        if len(self.packet_log) > 500:
            self.packet_log = self.packet_log[-500:]
        if self._log_cb is not None:
            self._log_cb(line)

    def _open_fd(self) -> int:
        if self.info is None:
            self.refresh()
        if self.info is None:
            raise FileNotFoundError("Rampage SMX-R47 (30fa:1040, Report ID 0x07) bulunamadı.")
        return os.open(self.info.path, os.O_RDWR | os.O_NONBLOCK)

    def send_feature(self, packet: bytes, note: str = "") -> None:
        safe = validate_packet(packet)
        self._log("TX", safe, note)
        if self.dry_run:
            return
        fd = self._open_fd()
        try:
            fcntl.ioctl(fd, _hidiocsfeature(REPORT_SIZE), bytearray(safe))
        finally:
            os.close(fd)

    def get_feature(self, note: str = "") -> bytes:
        buf = bytearray([REPORT_ID] + [0] * (REPORT_SIZE - 1))
        if self.dry_run:
            self._log("RX", bytes(buf), note or "simüle edildi")
            return bytes(buf)
        fd = self._open_fd()
        try:
            fcntl.ioctl(fd, _hidiocgfeature(REPORT_SIZE), buf)
        finally:
            os.close(fd)
        raw = bytes(buf)
        self._log("RX", raw, note)
        return raw

    def read_eeprom_block(self, addr: int, length: int = 8) -> bytes:
        """Salt-okunur EEPROM bloğu okur (0x03/0x09 yazma göndermez)."""
        if self.dry_run:
            self._log("RX", bytes(length), f"dry-run read {addr:#06x} ({length}B)")
            return bytes(length)
        fd = self._open_fd()
        out = bytearray()
        try:
            for i in range(length):
                cmd = build_eeprom_read_packet(addr, i, length)
                self._log("TX", cmd, f"read {addr:#06x}[{i}]")
                fcntl.ioctl(fd, _hidiocsfeature(REPORT_SIZE), bytearray(cmd))
                time.sleep(0.002)
                resp = bytearray([REPORT_ID] + [0] * (REPORT_SIZE - 1))
                fcntl.ioctl(fd, _hidiocgfeature(REPORT_SIZE), resp)
                out.append(resp[1])
            time.sleep(0.002)
            end = build_eeprom_end_packet(0)
            fcntl.ioctl(fd, _hidiocsfeature(REPORT_SIZE), bytearray(end))
            self._log("TX", end, "end read")
        finally:
            os.close(fd)
        return bytes(out)

    def dump_eeprom(self, start: int = 0x0000, size: int = 0x0100) -> bytes:
        data = bytearray()
        for addr in range(start, start + size, 8):
            chunk = min(8, start + size - addr)
            data.extend(self.read_eeprom_block(addr, chunk))
        return bytes(data)

    def write_eeprom_block(self, addr: int, data: bytes) -> None:
        """Güvenli EEPROM blok yazımı (validate_packet korumalı, 0x0000..0x0007 yasaklı)."""
        length = len(data)
        if not (1 <= length <= 8):
            raise ValueError("Blok uzunluğu 1..8 aralığında olmalıdır")
        # Önce tüm paketleri doğrula (atomik ön-kontrol)
        stage_pkts = [build_eeprom_stage_packet(addr, i, b, length) for i, b in enumerate(data)]
        commit_pkt = build_eeprom_commit_packet(addr, length)
        end_pkt = build_eeprom_end_packet(addr)

        if self.dry_run:
            for i, pkt in enumerate(stage_pkts):
                self._log("TX", pkt, f"stage {addr:#06x}[{i}]={data[i]:#04x}")
            self._log("TX", commit_pkt, f"commit {addr:#06x} ({length}B)")
            self._log("TX", end_pkt, "end write")
            return

        fd = self._open_fd()
        try:
            for i, pkt in enumerate(stage_pkts):
                self._log("TX", pkt, f"stage {addr:#06x}[{i}]={data[i]:#04x}")
                fcntl.ioctl(fd, _hidiocsfeature(REPORT_SIZE), bytearray(pkt))
                time.sleep(0.002)
            time.sleep(0.004)
            self._log("TX", commit_pkt, f"commit {addr:#06x} ({length}B)")
            fcntl.ioctl(fd, _hidiocsfeature(REPORT_SIZE), bytearray(commit_pkt))
            time.sleep(0.002)
            self._log("TX", end_pkt, "end write")
            fcntl.ioctl(fd, _hidiocsfeature(REPORT_SIZE), bytearray(end_pkt))
        finally:
            os.close(fd)

    def apply_preview(self, profile: MouseProfile, color_override: Optional[tuple[int, int, int]] = None) -> None:
        """EEPROM'a yazmadan canlı LED/DPI rengi önizlemesi gönderir."""
        for pkt in profile.build_preview_packets(color_override=color_override):
            self.send_feature(pkt, "preview")
            if not self.dry_run:
                time.sleep(0.003)

    def apply_profile(self, profile: MouseProfile) -> None:
        """Profili güvenli EEPROM bloklarına yazar ve reload gönderir."""
        for addr, blk in profile.encode_eeprom_blocks():
            self.write_eeprom_block(addr, blk)
        for pkt in build_reload_packets():
            self.send_feature(pkt, "reload")
            if not self.dry_run:
                time.sleep(0.005)

    def restore_factory_backup(self, backup_path: str) -> None:
        """Fabrika EEPROM yedeğinin güvenli aralığını (0x0008..0x003F) geri yükler."""
        with open(backup_path, "rb") as f:
            data = f.read()
        if len(data) < 0x40:
            raise ValueError(f"Yedek dosyası çok kısa: {len(data)} byte")
        for addr in range(0x0008, 0x0040, 8):
            self.write_eeprom_block(addr, data[addr:addr + 8])
            if not self.dry_run:
                time.sleep(0.008)
        for pkt in build_reload_packets():
            self.send_feature(pkt, "reload factory")
            if not self.dry_run:
                time.sleep(0.005)
