"""Ayarlar, profil yedekleme, udev durumu ve canlı HID paket günlüğü sekmesi."""

from __future__ import annotations

import os
from typing import Callable, Optional

from PySide6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..i18n import t


class SettingsTab(QWidget):
    def __init__(
        self,
        on_new_profile: Callable[[str], None],
        on_delete_profile: Callable[[], None],
        on_export_profile: Callable[[str], None],
        on_import_profile: Callable[[str], None],
        on_backup_eeprom: Callable[[str], None],
        on_restore_factory: Callable[[], None],
    ) -> None:
        super().__init__()
        self._on_new_profile = on_new_profile
        self._on_delete_profile = on_delete_profile
        self._on_export_profile = on_export_profile
        self._on_import_profile = on_import_profile
        self._on_backup_eeprom = on_backup_eeprom
        self._on_restore_factory = on_restore_factory
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(12)

        # Profil yönetimi
        prof_box = QGroupBox(t("set_prof_box"))
        p_row = QHBoxLayout(prof_box)
        btn_new = QPushButton(t("set_new_prof"))
        btn_new.clicked.connect(self._ask_new_profile)
        btn_del = QPushButton(t("set_del_prof"))
        btn_del.clicked.connect(self._on_delete_profile)
        btn_exp = QPushButton(t("set_export"))
        btn_exp.clicked.connect(self._ask_export)
        btn_imp = QPushButton(t("set_import"))
        btn_imp.clicked.connect(self._ask_import)
        for b in (btn_new, btn_del, btn_exp, btn_imp):
            p_row.addWidget(b)
        root.addWidget(prof_box)

        # Sistem & güvenlik
        sys_box = QGroupBox(t("set_sys_box"))
        sys_l = QVBoxLayout(sys_box)
        udev_installed = os.path.exists("/etc/udev/rules.d/99-smx-r47.rules")
        udev_txt = t("set_udev_ok") if udev_installed else t("set_udev_opt")
        self._udev_lbl = QLabel(t("set_udev_fmt", status=udev_txt))
        self._udev_lbl.setWordWrap(True)
        sys_l.addWidget(self._udev_lbl)

        self._safety_lbl = QLabel(t("set_safety"))
        self._safety_lbl.setWordWrap(True)
        sys_l.addWidget(self._safety_lbl)

        b_row = QHBoxLayout()
        btn_backup = QPushButton(t("set_backup_btn"))
        btn_backup.clicked.connect(self._ask_backup)
        btn_restore = QPushButton(t("set_restore_btn"))
        btn_restore.clicked.connect(self._on_restore_factory)
        b_row.addWidget(btn_backup)
        b_row.addWidget(btn_restore)
        b_row.addStretch(1)
        sys_l.addLayout(b_row)
        root.addWidget(sys_box)

        # Canlı HID paket günlüğü
        log_box = QGroupBox(t("set_log_box"))
        log_l = QVBoxLayout(log_box)
        self._log_view = QPlainTextEdit()
        self._log_view.setReadOnly(True)
        self._log_view.setPlaceholderText(t("set_log_placeholder"))
        self._log_view.setStyleSheet("font-family: monospace; font-size: 11px;")
        log_l.addWidget(self._log_view, 1)

        btn_clear = QPushButton(t("set_log_clear"))
        btn_clear.clicked.connect(self._log_view.clear)
        log_l.addWidget(btn_clear)
        root.addWidget(log_box, 1)

    def append_log(self, line: str) -> None:
        self._log_view.appendPlainText(line)

    def _ask_new_profile(self) -> None:
        name, ok = QInputDialog.getText(self, t("set_new_prof_title"), t("set_new_prof_prompt"))
        if ok and name.strip():
            self._on_new_profile(name.strip())

    def _ask_export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, t("set_export_title"), "profile.json", "JSON (*.json)")
        if path:
            self._on_export_profile(path)

    def _ask_import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, t("set_import_title"), "", "JSON (*.json)")
        if path:
            self._on_import_profile(path)

    def _ask_backup(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, t("set_backup_title"), "smx_r47_backup.bin", "Binary (*.bin)"
        )
        if path:
            self._on_backup_eeprom(path)
            QMessageBox.information(self, t("set_backup_title"), t("set_backup_done", path=path))
