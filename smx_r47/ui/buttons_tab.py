"""Tuş atamaları sekmesi — etkileşimli vektörel fare şeması."""

from __future__ import annotations

from typing import List, Optional

from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..i18n import t
from ..protocol import BUTTON_ACTIONS, BUTTON_NAMES, MouseProfile
from .mouse_svg import MouseSvgWidget


class ButtonsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._profile: Optional[MouseProfile] = None
        self._loading = False
        self._combos: List[QComboBox] = []
        self._row_labels: List[QLabel] = []
        self._build_ui()

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setSpacing(16)

        diagram_box = QGroupBox(t("btn_schema_box"))
        d_layout = QVBoxLayout(diagram_box)
        self._mouse_svg = MouseSvgWidget(interactive=True)
        self._mouse_svg.buttonClicked.connect(self._highlight_button)
        d_layout.addWidget(self._mouse_svg, 1)
        hint = QLabel(t("btn_schema_hint"))
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #aaa; font-size: 11px;")
        d_layout.addWidget(hint)
        root.addWidget(diagram_box, 1)

        assign_box = QGroupBox(t("btn_assign_box"))
        assign_l = QVBoxLayout(assign_box)
        form = QFormLayout()
        for i, name in enumerate(BUTTON_NAMES):
            lbl = QLabel(name + ":")
            combo = QComboBox()
            for code, label in BUTTON_ACTIONS:
                combo.addItem(f"{label} (0x{code:02X})", code)
            combo.currentIndexChanged.connect(self._on_changed)
            combo.activated.connect(lambda _=0, idx=i: self._mouse_svg.set_selected_button(idx))
            form.addRow(lbl, combo)
            self._row_labels.append(lbl)
            self._combos.append(combo)
        assign_l.addLayout(form)

        self._warn_lbl = QLabel(t("btn_left_warn"))
        self._warn_lbl.setWordWrap(True)
        self._warn_lbl.setStyleSheet("color: #ff6b6b; padding: 6px; border: 1px solid #ff6b6b; border-radius: 6px;")
        self._warn_lbl.setVisible(False)
        assign_l.addWidget(self._warn_lbl)

        btn_default = QPushButton(t("btn_reset_layout"))
        btn_default.clicked.connect(self._reset_buttons)
        assign_l.addWidget(btn_default)
        assign_l.addStretch(1)
        root.addWidget(assign_box, 2)

    def _highlight_button(self, idx: int) -> None:
        for i, lbl in enumerate(self._row_labels):
            if i == idx:
                lbl.setStyleSheet("color: #00e5ff; font-weight: bold;")
            else:
                lbl.setStyleSheet("")
        if 0 <= idx < len(self._combos):
            self._combos[idx].setFocus()

    def load_profile(self, profile: MouseProfile) -> None:
        self._loading = True
        self._profile = profile
        for i, combo in enumerate(self._combos):
            code = profile.buttons[i] if i < len(profile.buttons) else 0x20
            idx = combo.findData(code)
            combo.setCurrentIndex(max(0, idx))
        self._loading = False
        self._check_left_click_warning()

    def _check_left_click_warning(self) -> None:
        has_left = any(int(c.currentData()) == 0x21 for c in self._combos)
        self._warn_lbl.setVisible(not has_left)

    def has_left_click(self) -> bool:
        return any(int(c.currentData()) == 0x21 for c in self._combos)

    def _on_changed(self) -> None:
        if self._loading or self._profile is None:
            return
        self._profile.buttons = [int(c.currentData()) for c in self._combos]
        self._check_left_click_warning()

    def _reset_buttons(self) -> None:
        if self._profile is None:
            return
        self._profile.buttons = [0x21, 0x22, 0x23, 0x24, 0x25, 0x06, 0x20]
        self.load_profile(self._profile)
