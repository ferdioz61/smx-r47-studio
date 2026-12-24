"""SMX-R47 Studio komut satırı arayüzü (CLI)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from .device import SmxR47Device
from .profiles import ProfileStore
from .protocol import DPI_VALUES, LED_MODES, MouseProfile


def run_cli(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="smx-r47-studio --cli",
        description="Rampage SMX-R47 X-JAMMER (30fa:1040) komut satırı aracı",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Cihaza hiçbir paket göndermeden simülasyon modunda çalıştır",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Cihaz bağlantısını ve mevcut durumu göster")
    p_dump = sub.add_parser("dump", help="Salt-okunur EEPROM dökümü al")
    p_dump.add_argument("--size", type=int, default=128, help="Okunacak byte sayısı (varsayılan: 128)")
    p_dump.add_argument("--out", help="İsteğe bağlı çıktı .bin dosya yolu")

    p_led = sub.add_parser("led", help="Canlı LED önizleme paketi gönder (EEPROM'a yazmaz)")
    p_led.add_argument("--mode", type=int, required=True, help="LED mod ID (0..14)")
    p_led.add_argument("--speed", type=int, default=4, help="Hız (0..7)")
    p_led.add_argument("--brightness", type=int, default=7, help="Parlaklık (0..7)")

    p_dpi = sub.add_parser("dpi", help="DPI kademelerini listele")
    p_dpi.add_argument("--profile", help="Profil adı")

    p_apply = sub.add_parser("apply", help="Kayıtlı profili cihaza uygula")
    p_apply.add_argument("profile", help="Uygulanacak profil adı")

    sub.add_parser("profile", help="Kayıtlı profilleri listele")
    sub.add_parser("apply-active", help="Kayıtlı aktif profili uygula (autostart için)")

    p_restore = sub.add_parser("restore-factory", help="Fabrika EEPROM yedeğini geri yükle")
    default_backup = str(Path(__file__).resolve().parent.parent / "backups" / "factory_backup.bin")
    p_restore.add_argument(
        "--file",
        default=default_backup,
        help="Yedek .bin dosya yolu",
    )

    args = parser.parse_args(argv)
    dev = SmxR47Device(dry_run=args.dry_run, log_callback=lambda line: print(line))
    store = ProfileStore()

    if args.cmd == "status":
        info = dev.info
        if info is None:
            print("Cihaz bulunamadı (VID:PID 30fa:1040, Report ID 0x07).")
            return 1
        print(f"Cihaz     : {info.name}")
        print(f"Arayüz    : {info.path} (yazılabilir: {'evet' if info.writable else 'hayır'})")
        print(f"VID:PID   : {info.vid:04x}:{info.pid:04x}")
        print(f"Dry-Run   : {'evet' if args.dry_run else 'hayır'}")
        if not args.dry_run:
            feat = dev.get_feature("status GET_FEATURE")
            print(f"GET_FEAT  : {feat.hex(' ')}")
        return 0

    if args.cmd == "dump":
        dump = dev.dump_eeprom(0x0000, args.size)
        for off in range(0, len(dump), 16):
            print(f"  {off:#06x}: {dump[off:off+16].hex(' ')}")
        if args.out:
            with open(args.out, "wb") as f:
                f.write(dump)
            print(f"Kaydedildi: {args.out} ({len(dump)} byte)")
        prof = MouseProfile.decode_from_eeprom(dump)
        print(f"Çözümlenen LED modu: {LED_MODES[prof.led_mode][1]} | Parlaklık: {prof.led_brightness} | Hız: {prof.led_speed}")
        print("DPI kademeleri:", [f"{s.dpi} ({'A' if s.enabled else 'P'})" for s in prof.dpi_stages])
        return 0

    if args.cmd == "led":
        prof = store.get(store.active_name)
        prof.led_mode = args.mode
        prof.led_speed = args.speed
        prof.led_brightness = args.brightness
        dev.apply_preview(prof)
        return 0

    if args.cmd == "dpi":
        prof = store.get(args.profile or store.active_name)
        print(f"Profil: {prof.name} (aktif kademe: {prof.active_dpi_level + 1})")
        for i, st in enumerate(prof.dpi_stages):
            state = "AKTİF" if st.enabled else "PASİF"
            print(f"  Kademe {i+1}: {st.dpi:4d} DPI  [{state}]  RGB4={st.color}")
        print("Desteklenen DPI değerleri:", sorted(set(DPI_VALUES)))
        return 0

    if args.cmd == "profile":
        for p in store.profiles:
            mark = "*" if p.name == store.active_name else " "
            print(f"{mark} {p.name} — LED: {LED_MODES[p.led_mode][1]}")
        return 0

    if args.cmd == "apply":
        prof = store.get(args.profile)
        print(f"Profil uygulanıyor: {prof.name} (dry_run={args.dry_run})")
        dev.apply_profile(prof)
        return 0

    if args.cmd == "apply-active":
        import os
        if not os.path.exists(store.path) or dev.info is None:
            return 0
        prof = store.get(store.active_name)
        print(f"Aktif profil uygulanıyor: {prof.name} (dry_run={args.dry_run})")
        dev.apply_profile(prof)
        return 0

    if args.cmd == "restore-factory":
        print(f"Fabrika yedeği geri yükleniyor: {args.file} (dry_run={args.dry_run})")
        dev.restore_factory_backup(args.file)
        print("Tamamlandı.")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(run_cli())
