"""Makro Stüdyosu sekmesi — canlı kayıt (Record), adım düzenleme ve EEPROM kapasitesi."""

from __future__ import annotations

import time
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..i18n import t
from ..protocol import (
    KEY_TO_HID,
    MAX_MACRO_BYTES,
    MAX_MACRO_SLOTS,
    MacroDef,
    MacroStep,
    MouseProfile,
    macro_byte_size,
)


class MacrosTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._profile: Optional[MouseProfile] = None
        self._loading = False
        self._recording = False
        self._last_key_ts: float = 0.0
        self._build_ui()

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setSpacing(12)

        # Sol: Slot listesi & donanım kapasitesi
        left_box = QGroupBox(t("mac_slots_box", n=MAX_MACRO_SLOTS))
        left_l = QVBoxLayout(left_box)
        self._macro_list = QListWidget()
        self._macro_list.currentRowChanged.connect(self._on_select_macro)
        left_l.addWidget(self._macro_list, 1)

        btn_row = QHBoxLayout()
        btn_new = QPushButton(t("mac_new"))
        btn_new.clicked.connect(self._new_macro)
        btn_del = QPushButton(t("mac_del"))
        btn_del.clicked.connect(self._delete_macro)
        btn_row.addWidget(btn_new)
        btn_row.addWidget(btn_del)
        left_l.addLayout(btn_row)

        cap_lbl = QLabel(t("mac_cap_lbl"))
        left_l.addWidget(cap_lbl)
        self._cap_bar = QProgressBar()
        self._cap_bar.setRange(0, MAX_MACRO_BYTES)
        self._cap_bar.setFormat("%v / %m byte")
        left_l.addWidget(self._cap_bar)

        self._write_chk = QCheckBox(t("mac_write_chk"))
        self._write_chk.toggled.connect(self._on_write_flag)
        left_l.addWidget(self._write_chk)
        root.addWidget(left_box, 1)

        # Sağ: Düzenleyici
        right_box = QGroupBox(t("mac_editor_box"))
        right_l = QVBoxLayout(right_box)

        meta = QFormLayout()
        self._name_edit = QLineEdit()
        self._name_edit.textChanged.connect(self._on_meta_changed)
        meta.addRow(t("mac_name"), self._name_edit)

        self._repeat_combo = QComboBox()
        self._repeat_combo.addItem(t("mac_rep_once"), "once")
        self._repeat_combo.addItem(t("mac_rep_hold"), "hold")
        self._repeat_combo.addItem(t("mac_rep_toggle"), "toggle")
        self._repeat_combo.addItem(t("mac_rep_count"), "count")
        self._repeat_combo.currentIndexChanged.connect(self._on_meta_changed)
        meta.addRow(t("mac_repeat_mode"), self._repeat_combo)

        self._repeat_spin = QSpinBox()
        self._repeat_spin.setRange(1, 255)
        self._repeat_spin.valueChanged.connect(self._on_meta_changed)
        meta.addRow(t("mac_repeat_count"), self._repeat_spin)
        right_l.addLayout(meta)

        rec_row = QHBoxLayout()
        self._btn_record = QPushButton(t("mac_rec_start"))
        self._btn_record.setCheckable(True)
        self._btn_record.clicked.connect(self._toggle_recording)
        self._rec_status = QLabel(t("mac_rec_hint"))
        self._rec_status.setStyleSheet("color: #aaa; font-size: 11px;")
        rec_row.addWidget(self._btn_record)
        rec_row.addWidget(self._rec_status, 1)
        right_l.addLayout(rec_row)

        self._steps_table = QTableWidget(0, 3)
        self._steps_table.setHorizontalHeaderLabels([t("mac_col_key"), t("mac_col_type"), t("mac_col_delay")])
        self._steps_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        right_l.addWidget(self._steps_table, 1)

        move_row = QHBoxLayout()
        btn_up = QPushButton(t("mac_up"))
        btn_up.clicked.connect(lambda: self._move_step(-1))
        btn_dn = QPushButton(t("mac_down"))
        btn_dn.clicked.connect(lambda: self._move_step(1))
        btn_rm_step = QPushButton(t("mac_rm_step"))
        btn_rm_step.clicked.connect(self._remove_step)
        move_row.addWidget(btn_up)
        move_row.addWidget(btn_dn)
        move_row.addStretch(1)
        move_row.addWidget(btn_rm_step)
        right_l.addLayout(move_row)

        add_row = QHBoxLayout()
        self._step_key = QComboBox()
        for k in KEY_TO_HID:
            self._step_key.addItem(k)
        self._step_action = QComboBox()
        self._step_action.addItem(t("mac_act_press"), "press")
        self._step_action.addItem(t("mac_act_down"), "down")
        self._step_action.addItem(t("mac_act_up"), "up")
        self._step_delay = QSpinBox()
        self._step_delay.setRange(10, 630)
        self._step_delay.setSingleStep(10)
        self._step_delay.setValue(30)
        self._step_delay.setSuffix(" ms")
        btn_add_step = QPushButton(t("mac_add_step"))
        btn_add_step.clicked.connect(self._add_step)
        add_row.addWidget(self._step_key, 2)
        add_row.addWidget(self._step_action, 1)
        add_row.addWidget(self._step_delay)
        add_row.addWidget(btn_add_step)
        right_l.addLayout(add_row)

        root.addWidget(right_box, 3)

    def load_profile(self, profile: MouseProfile) -> None:
        self._loading = True
        self._profile = profile
        self._write_chk.setChecked(profile.write_macros)
        self._macro_list.clear()
        for m in profile.macros:
            self._macro_list.addItem(m.name)
        self._loading = False
        if profile.macros:
            self._macro_list.setCurrentRow(0)
        else:
            self._clear_editor()
        self._update_capacity()

    def _update_capacity(self) -> None:
        used = macro_byte_size(self._profile.macros) if self._profile else 0
        self._cap_bar.setValue(min(used, MAX_MACRO_BYTES))
        if used > MAX_MACRO_BYTES:
            self._cap_bar.setStyleSheet("QProgressBar::chunk { background-color: #e55; }")
        else:
            self._cap_bar.setStyleSheet("")

    def _on_write_flag(self, checked: bool) -> None:
        if not self._loading and self._profile is not None:
            self._profile.write_macros = checked

    def _toggle_recording(self, active: bool) -> None:
        if active and self._current_macro() is None:
            self._btn_record.setChecked(False)
            QMessageBox.information(self, t("mac_select_title"), t("mac_select_body"))
            return
        self._recording = active
        self._last_key_ts = time.monotonic()
        if active:
            self._btn_record.setText(t("mac_rec_stop"))
            self._btn_record.setStyleSheet("background-color: #c33; color: #fff; font-weight: bold;")
            self._rec_status.setText(t("mac_rec_active"))
            self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self.setFocus()
        else:
            self._btn_record.setText(t("mac_rec_start"))
            self._btn_record.setStyleSheet("")
            self._rec_status.setText(t("mac_rec_stopped"))

    def keyPressEvent(self, event) -> None:  # type: ignore[override]
        if not self._recording:
            super().keyPressEvent(event)
            return
        m = self._current_macro()
        if m is None or event.isAutoRepeat():
            return
        now = time.monotonic()
        delay_ms = max(10, min(630, int(round((now - self._last_key_ts) * 1000 / 10)) * 10))
        self._last_key_ts = now
        key_txt = self._qt_key_to_name(event.key(), event.text())
        if key_txt:
            m.steps.append(MacroStep(key=key_txt, delay_ms=delay_ms, action="press"))
            self._on_select_macro(self._macro_list.currentRow())
            self._update_capacity()

    def _qt_key_to_name(self, key: int, text: str) -> str:
        mapping = {
            Qt.Key.Key_Space: "Space",
            Qt.Key.Key_Return: "Enter",
            Qt.Key.Key_Enter: "Enter",
            Qt.Key.Key_Escape: "Escape",
            Qt.Key.Key_Backspace: "Backspace",
            Qt.Key.Key_Tab: "Tab",
            Qt.Key.Key_Up: "Up",
            Qt.Key.Key_Down: "Down",
            Qt.Key.Key_Left: "Left",
            Qt.Key.Key_Right: "Right",
            Qt.Key.Key_Control: "Ctrl",
            Qt.Key.Key_Shift: "Shift",
            Qt.Key.Key_Alt: "Alt",
        }
        if key in mapping:
            return mapping[key]
        if Qt.Key.Key_F1 <= key <= Qt.Key.Key_F12:
            return f"F{key - Qt.Key.Key_F1 + 1}"
        up = text.upper()
        if up in KEY_TO_HID:
            return up
        return ""

    def _current_macro(self) -> Optional[MacroDef]:
        if self._profile is None:
            return None
        row = self._macro_list.currentRow()
        if 0 <= row < len(self._profile.macros):
            return self._profile.macros[row]
        return None

    def _clear_editor(self) -> None:
        self._loading = True
        self._name_edit.setText("")
        self._steps_table.setRowCount(0)
        self._loading = False

    def _on_select_macro(self, row: int) -> None:
        m = self._current_macro()
        if m is None:
            self._clear_editor()
            return
        self._loading = True
        self._name_edit.setText(m.name)
        ridx = self._repeat_combo.findData(m.repeat_mode)
        self._repeat_combo.setCurrentIndex(max(0, ridx))
        self._repeat_spin.setValue(m.repeat_count)
        self._steps_table.setRowCount(len(m.steps))
        for i, st in enumerate(m.steps):
            self._steps_table.setItem(i, 0, QTableWidgetItem(st.key))
            self._steps_table.setItem(i, 1, QTableWidgetItem(st.action))
            self._steps_table.setItem(i, 2, QTableWidgetItem(str(st.delay_ms)))
        self._loading = False

    def _on_meta_changed(self) -> None:
        if self._loading:
            return
        m = self._current_macro()
        if m is None:
            return
        m.name = self._name_edit.text().strip() or "Makro"
        m.repeat_mode = str(self._repeat_combo.currentData())
        m.repeat_count = self._repeat_spin.value()
        item = self._macro_list.currentItem()
        if item is not None:
            item.setText(m.name)

    def _new_macro(self) -> None:
        if self._profile is None:
            return
        if len(self._profile.macros) >= MAX_MACRO_SLOTS:
            QMessageBox.information(self, t("mac_limit_title"), t("mac_limit_body", n=MAX_MACRO_SLOTS))
            return
        name, ok = QInputDialog.getText(self, t("mac_new_title"), t("mac_new_prompt"))
        if not ok or not name.strip():
            return
        self._profile.macros.append(MacroDef(name=name.strip()))
        self._macro_list.addItem(name.strip())
        self._macro_list.setCurrentRow(len(self._profile.macros) - 1)
        self._update_capacity()

    def _delete_macro(self) -> None:
        if self._profile is None:
            return
        row = self._macro_list.currentRow()
        if 0 <= row < len(self._profile.macros):
            self._profile.macros.pop(row)
            self._macro_list.takeItem(row)
            self._update_capacity()

    def _add_step(self) -> None:
        m = self._current_macro()
        if m is None:
            return
        st = MacroStep(
            key=self._step_key.currentText(),
            delay_ms=self._step_delay.value(),
            action=str(self._step_action.currentData()),
        )
        m.steps.append(st)
        self._on_select_macro(self._macro_list.currentRow())
        self._update_capacity()

    def _remove_step(self) -> None:
        m = self._current_macro()
        if m is None:
            return
        row = self._steps_table.currentRow()
        if 0 <= row < len(m.steps):
            m.steps.pop(row)
            self._on_select_macro(self._macro_list.currentRow())
            self._update_capacity()

    def _move_step(self, delta: int) -> None:
        m = self._current_macro()
        if m is None:
            return
        row = self._steps_table.currentRow()
        new_row = row + delta
        if 0 <= row < len(m.steps) and 0 <= new_row < len(m.steps):
            m.steps[row], m.steps[new_row] = m.steps[new_row], m.steps[row]
            self._on_select_macro(self._macro_list.currentRow())
            self._steps_table.selectRow(new_row)
