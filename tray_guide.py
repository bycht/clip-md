"""托盘引导气泡 - 首次启动后引导用户找到系统托盘图标"""

import logging

from PyQt6.QtCore import (
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QRect,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from i18n import tr
from theme_utils import enable_acrylic, is_dark_theme

logger = logging.getLogger(__name__)


class TrayGuide(QWidget):
    """首次启动后的托盘引导气泡，纯文字圆角方框"""

    _WIDTH = 280
    _HEIGHT = 88
    _RADIUS = 10
    _MARGIN_BOTTOM = 10
    _MARGIN_RIGHT = 16
    _SLIDE_DISTANCE = 30
    _CLOSE_SIZE = 20  # 关闭按钮热区大小
    _CLOSE_MARGIN = 8  # 关闭按钮距右上角的间距

    def __init__(self) -> None:
        super().__init__(None)
        self._dark = is_dark_theme()
        self._opacity_val: float = 0.0
        self._closing: bool = False
        self._blur_enabled: bool = False
        self._blur_active: bool = False

        # 窗口属性：无边框、透明、置顶、不抢焦点
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self.setFixedSize(self._WIDTH, self._HEIGHT)

        # 自动消失定时器（5 秒）
        self._dismiss_timer = QTimer(self)
        self._dismiss_timer.setSingleShot(True)
        self._dismiss_timer.timeout.connect(self._fade_out)

        # 入场动画：透明度 + 位置同时进行
        self._opacity_anim = QPropertyAnimation(self, b"guide_opacity")
        self._pos_anim = QPropertyAnimation(self, b"pos")
        self._enter_group = QParallelAnimationGroup(self)
        self._enter_group.addAnimation(self._opacity_anim)
        self._enter_group.addAnimation(self._pos_anim)

    # --- Qt 属性（用于透明度动画）---

    @pyqtProperty(float)
    def guide_opacity(self) -> float:
        return self._opacity_val

    @guide_opacity.setter
    def guide_opacity(self, val: float) -> None:
        self._opacity_val = val
        self.setWindowOpacity(val)
        if val <= 0 and self._closing:
            self.hide()

    # --- 显示引导 ---

    def show_guide(self) -> None:
        """显示引导气泡（从下方滑入 + 淡入，300ms ease-out）"""
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        geo = screen.availableGeometry()

        final_x = geo.x() + geo.width() - self._WIDTH - self._MARGIN_RIGHT
        final_y = geo.y() + geo.height() - self._HEIGHT - self._MARGIN_BOTTOM
        start_y = final_y + self._SLIDE_DISTANCE

        # 透明度动画：0 → 1
        self._opacity_anim.setDuration(300)
        self._opacity_anim.setStartValue(0.0)
        self._opacity_anim.setEndValue(1.0)
        self._opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        # 位置动画：从下方滑入
        self._pos_anim.setDuration(300)
        self._pos_anim.setStartValue(QPoint(final_x, start_y))
        self._pos_anim.setEndValue(QPoint(final_x, final_y))
        self._pos_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.move(final_x, start_y)
        self.setWindowOpacity(0.0)
        self.show()
        self._enter_group.start()

        self._dismiss_timer.start(5000)
        logger.info("托盘引导气泡已显示")

    # --- 毛玻璃效果 ---

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if not self._blur_enabled:
            self._apply_blur()
            self._blur_enabled = True

    def _apply_blur(self) -> None:
        """尝试启用 Acrylic 毛玻璃"""
        hwnd = int(self.winId())
        if enable_acrylic(hwnd, self._dark):
            self._blur_active = True

    # --- 绘制 ---

    def paintEvent(self, event) -> None:
        """绘制圆角方框 + 纯文字 + 关闭按钮"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self._WIDTH
        h = self._HEIGHT
        r = self._RADIUS

        # 背景
        painter.setPen(Qt.PenStyle.NoPen)
        if self._blur_active:
            painter.setBrush(QColor(0, 0, 0, 1))
        else:
            if self._dark:
                painter.setBrush(QColor(0, 0, 0, 220))
            else:
                painter.setBrush(QColor(255, 255, 255, 220))
        painter.drawRoundedRect(0, 0, w, h, r, r)

        # 细边框
        border = QColor(255, 255, 255, 30) if self._dark else QColor(0, 0, 0, 20)
        painter.setPen(border)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(0, 0, w, h, r, r)

        # 文字颜色
        if self._dark:
            main_color = QColor(255, 255, 255)
            sub_color = QColor(180, 180, 180)
            close_color = QColor(180, 180, 180)
        else:
            main_color = QColor(30, 30, 30)
            sub_color = QColor(100, 100, 100)
            close_color = QColor(150, 150, 150)

        # 主标题
        font_main = QFont("Segoe UI")
        font_main.setPixelSize(16)
        font_main.setBold(True)
        painter.setPen(main_color)
        painter.setFont(font_main)
        painter.drawText(
            QRect(16, 16, w - 48, 28),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            tr("tray_guide.title"),
        )

        # 副标题
        font_sub = QFont("Segoe UI")
        font_sub.setPixelSize(13)
        painter.setPen(sub_color)
        painter.setFont(font_sub)
        painter.drawText(
            QRect(16, 48, w - 32, 24),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            tr("tray_guide.subtitle"),
        )

        # 关闭按钮 ×
        cx = w - self._CLOSE_MARGIN - self._CLOSE_SIZE // 2
        cy = self._CLOSE_MARGIN + self._CLOSE_SIZE // 2
        cross = 5  # × 的半臂长度
        pen = QPen(close_color, 1.5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(cx - cross, cy - cross, cx + cross, cy + cross)
        painter.drawLine(cx - cross, cy + cross, cx + cross, cy - cross)

        painter.end()

    # --- 交互 ---

    def _close_rect(self) -> QRect:
        """关闭按钮的点击热区"""
        x = self._WIDTH - self._CLOSE_MARGIN - self._CLOSE_SIZE
        y = self._CLOSE_MARGIN
        return QRect(x, y, self._CLOSE_SIZE, self._CLOSE_SIZE)

    def mousePressEvent(self, event) -> None:
        """只有点击 × 按钮才关闭"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self._close_rect().contains(event.pos()):
                self._fade_out()

    # --- 淡出 ---

    def _fade_out(self) -> None:
        """淡出动画（200ms ease-in）"""
        if self._closing:
            return
        self._closing = True
        self._dismiss_timer.stop()
        self._enter_group.stop()

        self._fadeout_anim = QPropertyAnimation(self, b"guide_opacity")
        self._fadeout_anim.setDuration(200)
        self._fadeout_anim.setStartValue(self._opacity_val)
        self._fadeout_anim.setEndValue(0.0)
        self._fadeout_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self._fadeout_anim.start()
        logger.info("托盘引导气泡淡出")
