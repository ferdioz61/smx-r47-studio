"""Aydınlatma (LED/RGB) sekmesi — etkileşimli renk spektrumu, animasyonlu önizleme ve hızlı palet."""

from __future__ import annotations

import math
from typing import Callable, List, Optional, Tuple

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from ..i18n import t
from ..protocol import (
    LED_MODES,
    QUICK_PALETTE_RGB4,
    MouseProfile,
    rgb4_to_hex,
    rgb4_to_rgb8,
    rgb8_to_rgb4,
)
from .mouse_svg import MouseSvgWidget


class ColorSpectrumBar(QWidget):
    """Tıklanabilir ve sürüklenebilir HSV renk spektrumu (seçili rengi belirgin imleçle gösterir)."""

    colorPicked = Signal(tuple)  # (r4, g4, b4)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(30)
        self.setMinimumWidth(180)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self._hue: float = 0.5  # 0.0..1.0
        self._selected_color: QColor = QColor("#00ffff")

    def set_color_rgb4(self, rgb4: Tuple[int, int, int]) -> None:
        r8, g8, b8 = rgb4_to_rgb8(*rgb4)
        c = QColor(r8, g8, b8)
        self._selected_color = c
        h = c.hsvHueF()
        if h >= 0.0:
            self._hue = h
        self.update()

    def paintEvent(self, _event) -> None:  # type: ignore[override]
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect().adjusted(2, 4, -2, -4)
        grad = QLinearGradient(rect.left(), 0, rect.right(), 0)
        for i in range(7):
            grad.setColorAt(i / 6.0, QColor.fromHsvF(min(i / 6.0, 0.999), 1.0, 1.0))
        p.setPen(QPen(QColor("#666"), 1.0))
        p.setBrush(grad)
        p.drawRoundedRect(rect, 6, 6)

        # Seçili renk imleci (dış siyah kontur + iç beyaz kontur + renk dolgusu)
        x = rect.left() + self._hue * rect.width()
        ix = int(max(rect.left() + 5, min(rect.right() - 5, x)))
        p.setPen(QPen(QColor("#000"), 3.0))
        p.drawLine(ix, 1, ix, self.height() - 2)
        p.setPen(QPen(QColor("#fff"), 2.0))
        p.setBrush(self._selected_color)
        p.drawEllipse(ix - 6, (self.height() // 2) - 6, 12, 12)

    def _pick_at(self, x: float) -> None:
        rect = self.rect().adjusted(2, 4, -2, -4)
        if rect.width() <= 0:
            return
        self._hue = max(0.0, min(0.999, (x - rect.left()) / rect.width()))
        c = QColor.fromHsvF(self._hue, 1.0, 1.0)
        rgb4 = rgb8_to_rgb4(c.red(), c.green(), c.blue())
        self._selected_color = QColor(*rgb4_to_rgb8(*rgb4))
        self.update()
        self.colorPicked.emit(rgb4)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        self._pick_at(event.position().x())

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._pick_at(event.position().x())


class LightingTab(QWidget):
    def __init__(
        self,
        on_preview: Optional[Callable[[Optional[Tuple[int, int, int]]], None]] = None,
        on_colors_changed: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__()
        self._on_preview = on_preview
        self._on_colors_changed = on_colors_changed
        self._profile: Optional[MouseProfile] = None
        self._color_btns: List[QPushButton] = []
        self._color_checks: List[QCheckBox] = []
        self._selected_slot: int = 0
        self._phase: float = 0.0
        self._loading = False
        self._build_ui()

        self._anim = QTimer(self)
        self._anim.setInterval(80)
        self._anim.timeout.connect(self._tick_animation)
        self._anim.start()

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setSpacing(14)

        # Sol: Vektörel canlı fare önizlemesi + etkileşimli renk spektrumu
        prev_box = QGroupBox(t("led_preview_box"))
        prev_l = QVBoxLayout(prev_box)
        self._mouse_svg = MouseSvgWidget(interactive=False)
        prev_l.addWidget(self._mouse_svg, 1)

        self._spectrum = ColorSpectrumBar()
        self._spectrum.colorPicked.connect(self._apply_color_to_selected)
        prev_l.addWidget(self._spectrum)

        self._selected_info = QLabel(t("led_selected_fmt", slot=1, hex="#0000ff", rgb=(0, 0, 15)))
        self._selected_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._selected_info.setStyleSheet("color: #ccc; font-size: 11px;")
        prev_l.addWidget(self._selected_info)

        self._btn_preview = QPushButton(t("btn_preview_long"))
        self._btn_preview.setToolTip(t("btn_preview_tip"))
        self._btn_preview.clicked.connect(lambda: self._emit_preview(self._selected_rgb4()))
        prev_l.addWidget(self._btn_preview)
        root.addWidget(prev_box, 1)

        # Sağ: Efekt & renk ayarları
        right = QVBoxLayout()
        fx_box = QGroupBox(t("led_fx_box"))
        form = QFormLayout(fx_box)

        self._mode_combo = QComboBox()
        for mode_id, label in LED_MODES:
            self._mode_combo.addItem(f"{mode_id:02d} — {label}", mode_id)
        self._mode_combo.currentIndexChanged.connect(self._on_changed)
        form.addRow(t("led_mode"), self._mode_combo)

        self._brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self._brightness_slider.setRange(0, 4)
        self._brightness_lbl = QLabel("4 / 4")
        brt_row = QHBoxLayout()
        brt_row.addWidget(self._brightness_slider, 1)
        brt_row.addWidget(self._brightness_lbl)
        self._brightness_slider.valueChanged.connect(self._on_changed)
        form.addRow(t("led_brightness"), brt_row)

        self._speed_slider = QSlider(Qt.Orientation.Horizontal)
        self._speed_slider.setRange(0, 5)
        self._speed_lbl = QLabel("2 / 5")
        spd_row = QHBoxLayout()
        spd_row.addWidget(self._speed_slider, 1)
        spd_row.addWidget(self._speed_lbl)
        self._speed_slider.valueChanged.connect(self._on_changed)
        form.addRow(t("led_speed"), spd_row)

        self._dir_combo = QComboBox()
        self._dir_combo.addItem(t("led_dir_cw"), 0)
        self._dir_combo.addItem(t("led_dir_ccw"), 1)
        self._dir_combo.addItem(t("led_dir_both"), 2)
        self._dir_combo.currentIndexChanged.connect(self._on_changed)
        form.addRow(t("led_direction"), self._dir_combo)

        self._symmetry_chk = QCheckBox(t("led_symmetry"))
        self._symmetry_chk.toggled.connect(self._on_changed)
        form.addRow("", self._symmetry_chk)

        self._auto_preview_chk = QCheckBox(t("led_auto_preview"))
        self._auto_preview_chk.setChecked(True)
        form.addRow("", self._auto_preview_chk)
        right.addWidget(fx_box)

        # 7 döngü rengi
        col_box = QGroupBox(t("led_colors_box"))
        col_l = QVBoxLayout(col_box)
        slots_row = QHBoxLayout()
        for i in range(7):
            vbox = QVBoxLayout()
            btn = QPushButton(f"R{i+1}")
            btn.setFixedSize(52, 36)
            btn.clicked.connect(lambda _=False, idx=i: self._select_slot(idx))
            chk = QCheckBox(t("led_active"))
            chk.setChecked(True)
            chk.toggled.connect(self._on_changed)
            vbox.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
            vbox.addWidget(chk, alignment=Qt.AlignmentFlag.AlignCenter)
            slots_row.addLayout(vbox)
            self._color_btns.append(btn)
            self._color_checks.append(chk)
        col_l.addLayout(slots_row)

        # Hızlı 16-renk paleti
        pal_lbl = QLabel(t("led_palette_lbl"))
        col_l.addWidget(pal_lbl)
        pal_grid = QGridLayout()
        for idx, (cname, rgb4) in enumerate(QUICK_PALETTE_RGB4):
            pbtn = QPushButton()
            pbtn.setFixedSize(30, 22)
            pbtn.setToolTip(cname)
            hx = rgb4_to_hex(rgb4)
            pbtn.setStyleSheet(f"background-color: {hx}; border: 1px solid #666; border-radius: 4px;")
            pbtn.clicked.connect(lambda _=False, c=rgb4: self._apply_color_to_selected(c))
            pal_grid.addWidget(pbtn, idx // 8, idx % 8)
        col_l.addLayout(pal_grid)

        custom_btn = QPushButton(t("led_custom_btn"))
        custom_btn.clicked.connect(lambda: self._pick_color(self._selected_slot))
        col_l.addWidget(custom_btn)

        tip = QLabel(t("led_tip"))
        tip.setWordWrap(True)
        tip.setStyleSheet("color: #aaa; font-size: 11px;")
        col_l.addWidget(tip)

        right.addWidget(col_box)
        right.addStretch(1)
        root.addLayout(right, 2)

    def _selected_rgb4(self) -> Optional[Tuple[int, int, int]]:
        if self._profile is None:
            return None
        return self._profile.user_colors[self._selected_slot]

    def load_profile(self, profile: MouseProfile) -> None:
        self._loading = True
        self._profile = profile
        idx = self._mode_combo.findData(profile.led_mode)
        self._mode_combo.setCurrentIndex(max(0, idx))
        self._brightness_slider.setValue(min(4, profile.led_brightness))
        self._speed_slider.setValue(min(5, profile.led_speed))
        didx = self._dir_combo.findData(min(2, profile.led_direction))
        self._dir_combo.setCurrentIndex(max(0, didx))
        self._symmetry_chk.setChecked(profile.led_symmetry)
        for i in range(7):
            rgb4 = profile.user_colors[i] if i < len(profile.user_colors) else (0, 15, 15)
            self._style_color_btn(i, rgb4)
            self._color_checks[i].setChecked(bool(profile.led_cycle_mask & (1 << i)))
        self._loading = False
        self._sync_selected_indicators()

    def _style_color_btn(self, idx: int, rgb4: tuple[int, int, int]) -> None:
        hx = rgb4_to_hex(rgb4)
        border = "3px solid #fff" if idx == self._selected_slot else "1px solid #555"
        r8, g8, b8 = rgb4_to_rgb8(*rgb4)
        fg = "#111" if (r8 * 0.299 + g8 * 0.587 + b8 * 0.114) > 130 else "#eee"
        self._color_btns[idx].setStyleSheet(
            f"background-color: {hx}; color: {fg}; font-weight: bold; "
            f"border: {border}; border-radius: 6px;"
        )

    def _sync_selected_indicators(self) -> None:
        self._brightness_lbl.setText(f"{self._brightness_slider.value()} / 4")
        self._speed_lbl.setText(f"{self._speed_slider.value()} / 5")
        if self._profile is None:
            return
        rgb4 = self._profile.user_colors[self._selected_slot]
        self._spectrum.set_color_rgb4(rgb4)
        hx = rgb4_to_hex(rgb4)
        self._selected_info.setText(t("led_selected_fmt", slot=self._selected_slot + 1, hex=hx, rgb=rgb4))

    def _select_slot(self, idx: int) -> None:
        self._selected_slot = idx
        if self._profile is None:
            return
        for i in range(7):
            self._style_color_btn(i, self._profile.user_colors[i])
        self._sync_selected_indicators()
        if self._auto_preview_chk.isChecked():
            self._emit_preview(self._profile.user_colors[idx])

    def _apply_color_to_selected(self, rgb4: tuple[int, int, int]) -> None:
        if self._profile is None:
            return
        self._profile.user_colors[self._selected_slot] = rgb4
        # Sabit (02), DPI Nefes (00) ve Tekli Akış (04) modları DPI kademesi rengini kullanır
        if self._profile.led_mode in (0, 2, 4):
            r8, g8, b8 = rgb4_to_rgb8(*rgb4)
            for st in self._profile.dpi_stages:
                st.color = rgb4
                st.rgb8 = (r8, g8, b8)
            if self._on_colors_changed is not None:
                self._on_colors_changed()
        self._style_color_btn(self._selected_slot, rgb4)
        self._sync_selected_indicators()
        if self._auto_preview_chk.isChecked():
            self._emit_preview(rgb4)

    def _pick_color(self, idx: int) -> None:
        if self._profile is None:
            return
        r8, g8, b8 = rgb4_to_rgb8(*self._profile.user_colors[idx])
        chosen = QColorDialog.getColor(QColor(r8, g8, b8), self, t("led_pick_title", n=idx + 1))
        if not chosen.isValid():
            return
        self._apply_color_to_selected(rgb8_to_rgb4(chosen.red(), chosen.green(), chosen.blue()))

    def _on_changed(self) -> None:
        if self._loading or self._profile is None:
            return
        self._profile.led_mode = int(self._mode_combo.currentData())
        self._profile.led_brightness = self._brightness_slider.value()
        self._profile.led_speed = self._speed_slider.value()
        self._profile.led_direction = int(self._dir_combo.currentData())
        self._profile.led_symmetry = self._symmetry_chk.isChecked()
        mask = 0
        for i, chk in enumerate(self._color_checks):
            if chk.isChecked():
                mask |= (1 << i)
        self._profile.led_cycle_mask = mask
        self._sync_selected_indicators()
        if self._auto_preview_chk.isChecked():
            self._emit_preview(None)

    def _tick_animation(self) -> None:
        if self._profile is None:
            return
        if self._profile.led_mode == 13 or self._profile.led_brightness == 0:
            self._mouse_svg.set_led_colors(QColor("#222"), enabled=False)
            return

        scale = self._profile.led_brightness / 15.0
        if self._profile.led_mode in (2, 14):  # Sabit / Tek Renk Nefes
            base = QColor(rgb4_to_hex(self._profile.user_colors[self._selected_slot]))
            if self._profile.led_mode == 14:
                self._phase += 0.04 * max(1, self._profile.led_speed + 1)
                scale *= 0.25 + 0.75 * (0.5 + 0.5 * math.sin(self._phase * 2.5))
            c = QColor(int(base.red() * scale), int(base.green() * scale), int(base.blue() * scale))
            self._mouse_svg.set_led_colors(c, c, enabled=True)
            return

        spd = max(1, self._profile.led_speed + 1)
        self._phase += 0.04 * spd
        active = [
            QColor(rgb4_to_hex(self._profile.user_colors[i]))
            for i in range(7)
            if self._profile.led_cycle_mask & (1 << i)
        ] or [QColor(rgb4_to_hex(self._profile.user_colors[self._selected_slot]))]

        idx1 = int(self._phase) % len(active)
        idx2 = (idx1 + 1) % len(active)
        c1, c2 = active[idx1], active[idx2]
        if self._profile.led_mode in (0, 1):
            scale *= 0.25 + 0.75 * (0.5 + 0.5 * math.sin(self._phase * 2.5))
        c1 = QColor(int(c1.red() * scale), int(c1.green() * scale), int(c1.blue() * scale))
        c2 = QColor(int(c2.red() * scale), int(c2.green() * scale), int(c2.blue() * scale))
        self._mouse_svg.set_led_colors(c1, c2, enabled=True)

    def _emit_preview(self, color_override: Optional[Tuple[int, int, int]] = None) -> None:
        if self._on_preview is not None:
            self._on_preview(color_override)

    def stop_animation(self) -> None:
        if self._anim.isActive():
            self._anim.stop()

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self.stop_animation()
        super().closeEvent(event)
