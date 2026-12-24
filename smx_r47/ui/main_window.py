"""SMX-R47 Studio v2 ana penceresi (Qt6 / KDE Plasma Breeze uyumlu)."""

from __future__ import annotations

import os

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .. import __app_name__, __version__
from ..device import SmxR47Device
from ..i18n import get_lang, set_lang, t
from ..profiles import ProfileStore
from ..protocol import MouseProfile
from .buttons_tab import ButtonsTab
from .dpi_tab import DpiTab
from .lighting_tab import LightingTab
from .macros_tab import MacrosTab
from .settings_tab import SettingsTab


class MainWindow(QMainWindow):
    def __init__(self, dry_run: bool = False) -> None:
        super().__init__()
        self.setWindowTitle(f"{__app_name__} v{__version__} — Rampage SMX-R47 X-JAMMER")
        self.resize(960, 650)
        assets_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "assets",
        )
        for fname in ("smx-r47-studio.svg", "smx-r47-studio.png"):
            icon_path = os.path.join(assets_dir, fname)
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                break

        self.store = ProfileStore()
        self.device = SmxR47Device(dry_run=dry_run, log_callback=self._on_packet_log)
        self._current_profile: MouseProfile = self.store.get(self.store.active_name)

        self._build_ui()
        self._refresh_device_status()
        self._reload_profile_combo()

        # Açılışta gerçek cihaz bağlıysa ve dry-run kapalıysa mevcut ayarları salt-okunur oku
        if not dry_run and self.device.info is not None and self.device.info.writable:
            try:
                dump = self.device.dump_eeprom(0x0000, 0x0100)
                self._current_profile = MouseProfile.decode_from_eeprom(dump, name=self._current_profile.name)
                self.statusBar().showMessage(t("msg_loaded_device"), 4000)
            except Exception:
                pass

        self._load_current_into_tabs()

    def _build_ui(self) -> None:
        if hasattr(self, "lighting_tab"):
            self.lighting_tab.stop_animation()
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(10)

        top = QHBoxLayout()
        self._status_lbl = QLabel(f"<b>{t('device_label')}</b> {t('device_searching')}")
        top.addWidget(self._status_lbl, 1)

        top.addWidget(QLabel(t("profile_label")))
        self._profile_combo = QComboBox()
        self._profile_combo.setMinimumWidth(140)
        self._profile_combo.currentTextChanged.connect(self._on_profile_selected)
        top.addWidget(self._profile_combo)

        top.addWidget(QLabel(t("lang_label")))
        self._lang_combo = QComboBox()
        self._lang_combo.addItem("TR", "tr")
        self._lang_combo.addItem("EN", "en")
        self._lang_combo.setCurrentIndex(0 if get_lang() == "tr" else 1)
        self._lang_combo.currentIndexChanged.connect(self._on_lang_changed)
        top.addWidget(self._lang_combo)

        self._dry_run_chk = QCheckBox(t("dry_run"))
        self._dry_run_chk.setChecked(self.device.dry_run)
        self._dry_run_chk.toggled.connect(self._on_dry_run_toggled)
        top.addWidget(self._dry_run_chk)
        root.addLayout(top)

        self.tabs = QTabWidget()
        self.lighting_tab = LightingTab(
            on_preview=self._on_preview_clicked,
            on_colors_changed=lambda: self.dpi_tab.load_profile(self._current_profile),
        )
        self.dpi_tab = DpiTab()
        self.buttons_tab = ButtonsTab()
        self.macros_tab = MacrosTab()
        self.settings_tab = SettingsTab(
            on_new_profile=self._on_new_profile,
            on_delete_profile=self._on_delete_profile,
            on_export_profile=self._on_export_profile,
            on_import_profile=self._on_import_profile,
            on_backup_eeprom=self._on_backup_eeprom,
            on_restore_factory=self._on_restore_factory,
        )

        self.tabs.addTab(self.lighting_tab, t("tab_lighting"))
        self.tabs.addTab(self.dpi_tab, t("tab_dpi"))
        self.tabs.addTab(self.buttons_tab, t("tab_buttons"))
        self.tabs.addTab(self.macros_tab, t("tab_macros"))
        self.tabs.addTab(self.settings_tab, t("tab_settings"))
        root.addWidget(self.tabs, 1)

        bottom = QHBoxLayout()
        self._btn_refresh = QPushButton(t("btn_read_device"))
        self._btn_refresh.setToolTip(t("btn_read_device_tip"))
        self._btn_refresh.clicked.connect(self._on_read_device)

        self._btn_reset = QPushButton(t("btn_reset"))
        self._btn_reset.clicked.connect(self._on_reset_profile)

        self._btn_preview = QPushButton(t("btn_preview"))
        self._btn_preview.setToolTip(t("btn_preview_tip"))
        self._btn_preview.clicked.connect(self._on_preview_clicked)

        self._btn_apply = QPushButton(t("btn_apply"))
        self._btn_apply.setDefault(True)
        self._btn_apply.setStyleSheet("font-weight: bold; padding: 6px 18px;")
        self._btn_apply.clicked.connect(self._on_apply_clicked)

        bottom.addWidget(self._btn_refresh)
        bottom.addWidget(self._btn_reset)
        bottom.addWidget(self._btn_preview)
        bottom.addStretch(1)
        bottom.addWidget(self._btn_apply)
        root.addLayout(bottom)

    def _on_lang_changed(self) -> None:
        lang = str(self._lang_combo.currentData())
        if lang == get_lang():
            return
        cur_tab = self.tabs.currentIndex()
        set_lang(lang, persist=True)
        self._build_ui()
        self._refresh_device_status()
        self._reload_profile_combo()
        self._load_current_into_tabs()
        self.tabs.setCurrentIndex(cur_tab)

    def _on_packet_log(self, line: str) -> None:
        if hasattr(self, "settings_tab"):
            self.settings_tab.append_log(line)

    def _refresh_device_status(self) -> None:
        info = self.device.refresh()
        if info is None:
            self._status_lbl.setText(
                f"<b>{t('device_label')}</b> <span style='color:#e55;'>{t('device_disconnected')}</span>"
            )
        else:
            perm = t("perm_rw") if info.writable else t("perm_ro")
            self._status_lbl.setText(
                f"<b>{t('device_label')}</b> <span style='color:#4c9;'>{info.name}</span> ({info.path}, {perm})"
            )

    def _reload_profile_combo(self) -> None:
        self._profile_combo.blockSignals(True)
        self._profile_combo.clear()
        for p in self.store.profiles:
            self._profile_combo.addItem(p.name)
        idx = self._profile_combo.findText(self.store.active_name)
        self._profile_combo.setCurrentIndex(max(0, idx))
        self._profile_combo.blockSignals(False)

    def _load_current_into_tabs(self) -> None:
        self.lighting_tab.load_profile(self._current_profile)
        self.dpi_tab.load_profile(self._current_profile)
        self.buttons_tab.load_profile(self._current_profile)
        self.macros_tab.load_profile(self._current_profile)

    def _on_dry_run_toggled(self, checked: bool) -> None:
        self.device.dry_run = checked
        mode_txt = t("msg_dry_on") if checked else t("msg_dry_off")
        self.statusBar().showMessage(t("msg_dry_status", state=mode_txt), 4000)

    def _on_profile_selected(self, name: str) -> None:
        if not name:
            return
        self.store.active_name = name
        self._current_profile = self.store.get(name)
        self._load_current_into_tabs()

    def _on_preview_clicked(self, color_override: tuple[int, int, int] | None = None) -> None:
        try:
            self.device.apply_preview(self._current_profile, color_override=color_override)
            self.statusBar().showMessage(t("msg_preview_ok"), 3000)
        except Exception as exc:
            QMessageBox.warning(self, t("msg_preview_err"), str(exc))

    def _on_read_device(self) -> None:
        try:
            dump = self.device.dump_eeprom(0x0000, 0x0100)
            prof = MouseProfile.decode_from_eeprom(dump, name=self._current_profile.name)
            self._current_profile = prof
            self.store.upsert(prof)
            self._load_current_into_tabs()
            self.statusBar().showMessage(t("msg_read_ok"), 4000)
        except Exception as exc:
            QMessageBox.warning(self, t("msg_read_err"), str(exc))

    def _on_apply_clicked(self) -> None:
        if not self.buttons_tab.has_left_click():
            ans_lc = QMessageBox.warning(
                self,
                t("msg_left_title"),
                t("msg_left_body"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ans_lc != QMessageBox.StandardButton.Yes:
                return
        if not self.device.dry_run:
            ans = QMessageBox.question(
                self,
                t("msg_apply_title"),
                t("msg_apply_body", name=self._current_profile.name),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ans != QMessageBox.StandardButton.Yes:
                return
        try:
            self.store.upsert(self._current_profile)
            self.store.save()
            self.device.apply_profile(self._current_profile)
            msg = t("msg_apply_dry") if self.device.dry_run else t("msg_apply_ok")
            self.statusBar().showMessage(msg, 4000)
        except Exception as exc:
            QMessageBox.critical(self, t("msg_apply_err"), str(exc))

    def _on_reset_profile(self) -> None:
        self._current_profile = MouseProfile(name=self._current_profile.name)
        self._load_current_into_tabs()
        self.statusBar().showMessage(t("msg_reset_ok"), 3000)

    def _on_new_profile(self, name: str) -> None:
        prof = MouseProfile(name=name)
        self.store.upsert(prof)
        self.store.active_name = name
        self.store.save()
        self._current_profile = prof
        self._reload_profile_combo()
        self._load_current_into_tabs()

    def _on_delete_profile(self) -> None:
        if self.store.delete(self._current_profile.name):
            self.store.save()
            self._current_profile = self.store.get(self.store.active_name)
            self._reload_profile_combo()
            self._load_current_into_tabs()
        else:
            QMessageBox.information(self, t("set_prof_box"), t("msg_one_profile"))

    def _on_export_profile(self, path: str) -> None:
        self.store.export_profile(self._current_profile, path)
        self.statusBar().showMessage(t("msg_exported", path=path), 4000)

    def _on_import_profile(self, path: str) -> None:
        prof = self.store.import_profile(path)
        self.store.active_name = prof.name
        self.store.save()
        self._current_profile = prof
        self._reload_profile_combo()
        self._load_current_into_tabs()
        self.statusBar().showMessage(t("msg_imported", name=prof.name), 4000)

    def _on_backup_eeprom(self, path: str) -> None:
        dump = self.device.dump_eeprom(0x0000, 0x0100)
        with open(path, "wb") as f:
            f.write(dump)

    def _on_restore_factory(self) -> None:
        backup_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "backups",
            "factory_backup.bin",
        )
        if not os.path.exists(backup_path):
            QMessageBox.warning(self, t("msg_restore_missing_title"), t("msg_restore_missing_body", path=backup_path))
            return
        ans = QMessageBox.question(
            self,
            t("msg_restore_title"),
            t("msg_restore_body"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ans != QMessageBox.StandardButton.Yes:
            return
        try:
            self.device.restore_factory_backup(backup_path)
            with open(backup_path, "rb") as f:
                self._current_profile = MouseProfile.decode_from_eeprom(f.read(), name=self._current_profile.name)
            self._load_current_into_tabs()
            self.statusBar().showMessage(t("msg_restore_ok"), 4000)
        except Exception as exc:
            QMessageBox.critical(self, t("msg_restore_err"), str(exc))

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self.lighting_tab.stop_animation()
        super().closeEvent(event)
