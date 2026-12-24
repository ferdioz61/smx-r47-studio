"""Tıklanabilir ve LED önizlemeli vektörel Rampage SMX-R47 fare şeması."""

from __future__ import annotations

from typing import Dict, Optional

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QWidget


class MouseSvgWidget(QWidget):
    """Vektörel fare çizimi: 7 tıklanabilir tuş + canlı LED şerit/logo önizleme."""

    buttonClicked = Signal(int)  # 0..6

    def __init__(self, interactive: bool = True, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._interactive = interactive
        self._selected: int = -1
        self._hover: int = -1
        self._led_color: QColor = QColor("#00e5ff")
        self._led_color2: QColor = QColor("#7c4dff")
        self._led_on: bool = True
        self._button_rects: Dict[int, QRectF] = {}
        self.setMinimumSize(220, 320)
        if interactive:
            self.setMouseTracking(True)
            self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_selected_button(self, idx: int) -> None:
        self._selected = idx
        self.update()

    def set_led_colors(self, primary: QColor, secondary: Optional[QColor] = None, enabled: bool = True) -> None:
        self._led_color = primary
        self._led_color2 = secondary or primary
        self._led_on = enabled
        self.update()

    def _compute_layout(self) -> Dict[int, QRectF]:
        w, h = self.width(), self.height()
        cx = w / 2.0
        mw = min(w * 0.62, 165.0)
        mh = min(h * 0.86, 290.0)
        top = (h - mh) / 2.0
        return {
            0: QRectF(cx - mw * 0.44, top + mh * 0.08, mw * 0.36, mh * 0.30),  # 1. Sol
            1: QRectF(cx - mw * 0.08, top + mh * 0.13, mw * 0.16, mh * 0.19),  # 2. Tekerlek
            2: QRectF(cx + mw * 0.08, top + mh * 0.08, mw * 0.36, mh * 0.30),  # 3. Sağ
            3: QRectF(cx - mw * 0.52, top + mh * 0.48, mw * 0.12, mh * 0.13),  # 4. Geri
            4: QRectF(cx - mw * 0.52, top + mh * 0.33, mw * 0.12, mh * 0.13),  # 5. İleri
            5: QRectF(cx - mw * 0.09, top + mh * 0.35, mw * 0.18, mh * 0.08),  # 6. DPI
            6: QRectF(cx - mw * 0.09, top + mh * 0.45, mw * 0.18, mh * 0.08),  # 7. Ek/Ateş
        }

    def paintEvent(self, _event) -> None:  # type: ignore[override]
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx = w / 2.0
        mw = min(w * 0.62, 165.0)
        mh = min(h * 0.86, 290.0)
        top = (h - mh) / 2.0
        left = cx - mw / 2.0

        body = QRectF(left, top, mw, mh)
        self._button_rects = self._compute_layout()

        # LED alt ışıma
        if self._led_on:
            glow_grad = QLinearGradient(left, top, left + mw, top + mh)
            c1 = QColor(self._led_color)
            c2 = QColor(self._led_color2)
            c1.setAlpha(110)
            c2.setAlpha(110)
            glow_grad.setColorAt(0.0, c1)
            glow_grad.setColorAt(1.0, c2)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(glow_grad)
            p.drawRoundedRect(body.adjusted(-5, -5, 5, 5), mw * 0.48, mw * 0.48)

        # Fare gövdesi (Breeze Koyu)
        body_grad = QLinearGradient(left, top, left + mw, top + mh)
        body_grad.setColorAt(0.0, QColor("#30343a"))
        body_grad.setColorAt(1.0, QColor("#1e2126"))
        led_pen = QPen(self._led_color if self._led_on else QColor("#4d535c"), 2.4)
        p.setPen(led_pen)
        p.setBrush(body_grad)
        p.drawRoundedRect(body, mw * 0.45, mw * 0.45)

        # Bölücü çizgi
        p.setPen(QPen(QColor("#4a5058"), 1.2))
        p.drawLine(QPointF(cx, top + 6), QPointF(cx, top + mh * 0.38))
        p.drawLine(QPointF(left + 6, top + mh * 0.39), QPointF(left + mw - 6, top + mh * 0.39))

        # Tuşlar
        font = QFont()
        font.setBold(True)
        font.setPointSize(9)
        p.setFont(font)
        for idx, rect in self._button_rects.items():
            is_sel = idx == self._selected
            is_hov = idx == self._hover
            if is_sel:
                fill = QColor(self._led_color)
                fill.setAlpha(165)
                border = QColor("#ffffff")
            elif is_hov and self._interactive:
                fill = QColor("#4d5866")
                border = self._led_color
            else:
                fill = QColor("#292d33")
                border = QColor("#565d68")
            p.setBrush(QBrush(fill))
            p.setPen(QPen(border, 1.4))
            rad = 7.0 if idx in (0, 2) else 5.0
            p.drawRoundedRect(rect, rad, rad)
            p.setPen(QColor("#ffffff") if is_sel else QColor("#d5d9df"))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(idx + 1))

        # LED alt logo / yay çizgisi
        logo_center = QPointF(cx, top + mh * 0.72)
        p.setPen(Qt.PenStyle.NoPen)
        if self._led_on:
            p.setBrush(self._led_color)
        else:
            p.setBrush(QColor("#3f444c"))
        path = QPainterPath()
        path.addEllipse(logo_center, mw * 0.14, mw * 0.14)
        p.drawPath(path)

        p.setPen(QColor("#1a1d21") if self._led_on else QColor("#888"))
        small = QFont()
        small.setBold(True)
        small.setPointSize(7)
        p.setFont(small)
        p.drawText(QRectF(cx - 26, top + mh * 0.65, 52, 26), Qt.AlignmentFlag.AlignCenter, "R47")

        # Alt LED şeridi
        strip_pen = QPen(self._led_color2 if self._led_on else QColor("#3f444c"), 4.0)
        strip_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(strip_pen)
        p.drawArc(body.adjusted(10, 10, -10, -10), 215 * 16, 110 * 16)

    def _hit_test(self, pos: QPointF) -> int:
        for idx, rect in self._button_rects.items():
            if rect.contains(pos):
                return idx
        return -1

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        if not self._interactive:
            return
        idx = self._hit_test(event.position())
        if idx != self._hover:
            self._hover = idx
            self.update()

    def leaveEvent(self, _event) -> None:  # type: ignore[override]
        self._hover = -1
        self.update()

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if not self._interactive:
            return
        idx = self._hit_test(event.position())
        if idx >= 0:
            self._selected = idx
            self.buttonClicked.emit(idx)
            self.update()
