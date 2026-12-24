"""DPI (Donanım EEPROM) ve KDE Plasma Sistem Fare Hızı sekmesi."""

from __future__ import annotations

from typing import List, Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .. import kde_mouse
from ..i18n import t
from ..protocol import DPI_VALUES, MouseProfile, rgb4_to_hex, rgb4_to_rgb8, rgb8_to_rgb4


class DpiTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._profile: Optional[MouseProfile] = None
        self._loading = False
        self._en_checks: List[QCheckBox] = []
        self._active_radios: List[QRadioButton] = []
        self._dpi_combos: List[QComboBox] = []
        self._color_btns: List[QPushButton] = []
        self._build_ui()
        self._load_kde_values()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(12)

        # Kart 1: Gerçek Donanım Ayarları (SMX-R47 EEPROM)
        hw_box = QGroupBox(t("dpi_hw_box"))
        hw_l = QVBoxLayout(hw_box)

        grid = QGridLayout()
        grid.addWidget(QLabel(t("dpi_col_stage")), 0, 0)
        grid.addWidget(QLabel(t("dpi_col_enabled")), 0, 1)
        grid.addWidget(QLabel(t("dpi_col_active")), 0, 2)
        grid.addWidget(QLabel(t("dpi_col_value")), 0, 3)
        grid.addWidget(QLabel(t("dpi_col_color")), 0, 4)

        for i in range(6):
            grid.addWidget(QLabel(t("dpi_stage_fmt", n=i + 1)), i + 1, 0)
            chk = QCheckBox()
            chk.toggled.connect(self._on_changed)
            grid.addWidget(chk, i + 1, 1)

            rb = QRadioButton()
            rb.toggled.connect(self._on_changed)
            grid.addWidget(rb, i + 1, 2)

            combo = QComboBox()
            for idx, val in enumerate(DPI_VALUES):
                combo.addItem(f"{val} DPI (#{idx})", idx)
            combo.currentIndexChanged.connect(self._on_changed)
            grid.addWidget(combo, i + 1, 3)

            cbtn = QPushButton(t("dpi_color_btn"))
            cbtn.setFixedWidth(96)
            cbtn.clicked.connect(lambda _=False, stage=i: self._pick_stage_color(stage))
            grid.addWidget(cbtn, i + 1, 4)

            self._en_checks.append(chk)
            self._active_radios.append(rb)
            self._dpi_combos.append(combo)
            self._color_btns.append(cbtn)

        hw_l.addLayout(grid)

        fire_form = QFormLayout()
        self._fire_spin = QSpinBox()
        self._fire_spin.setRange(8, 250)
        self._fire_spin.setSingleStep(8)
        self._fire_spin.setSuffix(" ms")
        self._fire_spin.valueChanged.connect(self._on_changed)
        fire_form.addRow(t("dpi_fire"), self._fire_spin)
        hw_l.addLayout(fire_form)

        hw_note = QLabel(t("dpi_hw_note"))
        hw_note.setStyleSheet("color: #aaa; font-size: 11px;")
        hw_l.addWidget(hw_note)
        root.addWidget(hw_box)

        # Kart 2: KDE Plasma Sistem Ayarları (KWin / libinput)
        kde_box = QGroupBox(t("dpi_kde_box"))
        kde_form = QFormLayout(kde_box)

        self._ptr_slider = QSlider(Qt.Orientation.Horizontal)
        self._ptr_slider.setRange(-100, 100)
        self._ptr_lbl = QLabel("0.00")
        ptr_row = QHBoxLayout()
        ptr_row.addWidget(self._ptr_slider, 1)
        ptr_row.addWidget(self._ptr_lbl)
        self._ptr_slider.valueChanged.connect(lambda v: self._ptr_lbl.setText(f"{v/100:+.2f}"))
        kde_form.addRow(t("dpi_ptr_speed"), ptr_row)

        self._scroll_slider = QSlider(Qt.Orientation.Horizontal)
        self._scroll_slider.setRange(2, 50)
        self._scroll_lbl = QLabel("1.0x")
        sc_row = QHBoxLayout()
        sc_row.addWidget(self._scroll_slider, 1)
        sc_row.addWidget(self._scroll_lbl)
        self._scroll_slider.valueChanged.connect(lambda v: self._scroll_lbl.setText(f"{v/10:.1f}x"))
        kde_form.addRow(t("dpi_scroll_factor"), sc_row)

        kde_btns = QHBoxLayout()
        self._btn_kde_apply = QPushButton(t("dpi_kde_apply"))
        self._btn_kde_apply.setEnabled(kde_mouse.is_available())
        self._btn_kde_apply.clicked.connect(self._apply_kde_settings)
        btn_kde_open = QPushButton(t("dpi_kde_open"))
        btn_kde_open.clicked.connect(kde_mouse.open_kde_mouse_settings)
        kde_btns.addWidget(self._btn_kde_apply)
        kde_btns.addWidget(btn_kde_open)
        kde_btns.addStretch(1)
        kde_form.addRow("", kde_btns)

        root.addWidget(kde_box)
        root.addStretch(1)

    def _load_kde_values(self) -> None:
        if not kde_mouse.is_available():
            return
        accel = kde_mouse.get_pointer_speed()
        scroll = kde_mouse.get_scroll_factor()
        self._ptr_slider.setValue(int(round(accel * 100)))
        self._scroll_slider.setValue(int(round(scroll * 10)))

    def _apply_kde_settings(self) -> None:
        try:
            kde_mouse.set_pointer_speed(self._ptr_slider.value() / 100.0)
            kde_mouse.set_scroll_factor(self._scroll_slider.value() / 10.0)
            QMessageBox.information(self, t("dpi_kde_apply"), t("dpi_kde_ok"))
        except Exception as exc:
            QMessageBox.warning(self, t("dpi_kde_err"), str(exc))

    def load_profile(self, profile: MouseProfile) -> None:
        self._loading = True
        self._profile = profile
        for i in range(6):
            st = profile.dpi_stages[i]
            self._en_checks[i].setChecked(st.enabled)
            self._active_radios[i].setChecked(i == profile.active_dpi_level)
            cidx = self._dpi_combos[i].findData(min(len(DPI_VALUES) - 1, st.index))
            self._dpi_combos[i].setCurrentIndex(max(0, cidx))
            self._style_btn(i, st.color)
        self._fire_spin.setValue(profile.fire_delay_ms)
        self._loading = False

    def _style_btn(self, idx: int, rgb4: tuple[int, int, int]) -> None:
        hx = rgb4_to_hex(rgb4)
        r8, g8, b8 = rgb4_to_rgb8(*rgb4)
        fg = "#111" if (r8 * 0.299 + g8 * 0.587 + b8 * 0.114) > 130 else "#eee"
        self._color_btns[idx].setStyleSheet(
            f"background-color: {hx}; color: {fg}; font-weight: bold; border: 1px solid #555; border-radius: 5px;"
        )

    def _pick_stage_color(self, idx: int) -> None:
        if self._profile is None:
            return
        r8, g8, b8 = rgb4_to_rgb8(*self._profile.dpi_stages[idx].color)
        chosen = QColorDialog.getColor(QColor(r8, g8, b8), self, t("dpi_pick_title", n=idx + 1))
        if not chosen.isValid():
            return
        rgb4 = rgb8_to_rgb4(chosen.red(), chosen.green(), chosen.blue())
        self._profile.dpi_stages[idx].color = rgb4
        self._profile.dpi_stages[idx].rgb8 = (chosen.red(), chosen.green(), chosen.blue())
        self._style_btn(idx, rgb4)

    def _on_changed(self) -> None:
        if self._loading or self._profile is None:
            return
        for i in range(6):
            self._profile.dpi_stages[i].enabled = self._en_checks[i].isChecked()
            self._profile.dpi_stages[i].index = int(self._dpi_combos[i].currentData())
            if self._active_radios[i].isChecked():
                self._profile.active_dpi_level = i
        self._profile.fire_delay_ms = self._fire_spin.value()
