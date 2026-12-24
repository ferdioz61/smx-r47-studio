#!/usr/bin/env python3
"""SMX-R47 Studio giriş noktası (Qt6 masaüstü uygulaması veya CLI)."""

from __future__ import annotations

import sys


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        from smx_r47.cli import run_cli
        return run_cli(sys.argv[2:])

    smoke_test = "--smoke-test" in sys.argv
    dry_run = "--dry-run" in sys.argv or smoke_test

    if "--lang" in sys.argv:
        lidx = sys.argv.index("--lang")
        if lidx + 1 < len(sys.argv):
            from smx_r47.i18n import set_lang
            set_lang(sys.argv[lidx + 1], persist=False)

    import os
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication
    from smx_r47.ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("SMX-R47 Studio")
    assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    for fname in ("smx-r47-studio.svg", "smx-r47-studio.png"):
        icon_path = os.path.join(assets_dir, fname)
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
            break
    win = MainWindow(dry_run=dry_run)
    win.show()

    if smoke_test:
        # Tüm sekmeleri ve temel kontrolleri doğrula
        assert win.tabs.count() == 5, f"Beklenen 5 sekme, bulunan {win.tabs.count()}"
        for i in range(win.tabs.count()):
            win.tabs.setCurrentIndex(i)
            app.processEvents()
        win.device.apply_preview(win._current_profile)
        win.device.apply_profile(win._current_profile)
        print(f"SMOKE TEST OK — {win.tabs.count()} sekme, {len(win.device.packet_log)} simüle paket.")
        win.close()
        return 0

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
