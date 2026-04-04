"""鼠标旁气泡 - 极简图标按钮，淡入淡出，不抢焦点"""

import logging
import os
from enum import Enum, auto

from PyQt6.QtCore import (
    QEasingCurve,
    QPoint,
    QPropertyAnimation,
    QSize,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QCursor, QFont, QGuiApplication, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)


class _State(Enum):
    """气泡状态"""
    IDLE = auto()       # 等待点击
    SUCCESS = auto()    # 保存成功
    FAILED = auto()     # 保存失败
    CLOSING = auto()    # 正在淡出


def _is_dark_theme() -> bool:
    """检测 Windows 系统是否为深色主题"""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return value == 0
    except Exception:
        return True  # 默认深色


class BubbleWidget(QWidget):
    """鼠标旁浮出的气泡图标"""

    # 基准尺寸（会根据 DPI 缩放）
    _BASE_VISUAL = 32
    _BASE_HOTZONE = 48
    _BASE_OFFSET_X = 20
    _BASE_OFFSET_Y = 15

    def __init__(self) -> None:
        super().__init__(None)
        self._bus = get_signal_bus()

        # 状态
        self._state = _State.IDLE
        self._text: str = ""
        self._saved_path: str = ""
        self._hovered: bool = False

        # DPI 缩放因子
        self._dpr: float = 1.0

        # 主题色
        self._update_theme_colors()

        # 窗口属性：无边框、透明、置顶、不抢焦点
        # 用 Tool（不在任务栏）+ WindowDoesNotAcceptFocus（不抢键盘焦点）
        # 不用 ToolTip（Win11 上点击后会被系统自动隐藏）
        # 不用 WS_EX_NOACTIVATE（Win11 上会阻止鼠标事件）
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        # 透明度属性（用于动画）
        self._opacity: float = 0.0

        # 自动消失定时器（3 秒）
        self._timeout_timer = QTimer(self)
        self._timeout_timer.setSingleShot(True)
        self._timeout_timer.timeout.connect(self._fade_out)

        # 成功状态延长定时器（1.5 秒后淡出）
        self._success_timer = QTimer(self)
        self._success_timer.setSingleShot(True)
        self._success_timer.timeout.connect(self._fade_out)

        # 淡入/淡出动画
        self._fade_anim = QPropertyAnimation(self, b"opacity_value")
        self._fade_anim.setDuration(150)

        # 监听信号
        self._bus.content_detected.connect(self._on_content_detected)
        self._bus.save_completed.connect(self._on_save_completed)
        self._bus.save_failed.connect(self._on_save_failed)

        # 启用鼠标追踪（悬停检测）
        self.setMouseTracking(True)

    # --- Qt 属性（用于 QPropertyAnimation）---

    @pyqtProperty(float)
    def opacity_value(self) -> float:
        return self._opacity

    @opacity_value.setter
    def opacity_value(self, val: float) -> None:
        self._opacity = val
        self.setWindowOpacity(val)
        if val <= 0 and self._state == _State.CLOSING:
            self.hide()

    # --- 主题 ---

    def _update_theme_colors(self) -> None:
        """根据系统主题设置配色"""
        dark = _is_dark_theme()
        if dark:
            self._bg_color = QColor(30, 30, 30, 224)       # rgba(30,30,30,0.88)
            self._text_color = QColor(255, 255, 255)
        else:
            self._bg_color = QColor(245, 245, 245, 224)    # 浅色半透明
            self._text_color = QColor(30, 30, 30)
        self._success_color = QColor(34, 139, 34, 224)      # rgba(34,139,34,0.88)
        self._fail_color = QColor(200, 50, 50, 224)         # rgba(200,50,50,0.88)

    # --- 尺寸（DPI 自适应）---

    def _scaled(self, base: int) -> int:
        return round(base * self._dpr)

    def sizeHint(self) -> QSize:
        s = self._scaled(self._BASE_HOTZONE)
        return QSize(s, s)

    # --- 显示 ---

    def _on_content_detected(self, text: str) -> None:
        """收到新内容，弹出气泡"""
        # 同一时间只存在一个气泡：先关闭旧的
        if self.isVisible():
            self._close_immediately()

        self._text = text
        self._state = _State.IDLE
        self._saved_path = ""
        self._hovered = False

        # 更新主题（可能在运行中切换了系统主题）
        self._update_theme_colors()

        # 获取 DPI 缩放
        screen = QGuiApplication.screenAt(QCursor.pos())
        if screen is None:
            screen = QGuiApplication.primaryScreen()
        self._dpr = screen.devicePixelRatio() if screen else 1.0

        # 设置尺寸
        hotzone = self._scaled(self._BASE_HOTZONE)
        self.setFixedSize(hotzone, hotzone)

        # 计算位置
        pos = self._calc_position(screen)
        self.move(pos)

        # 淡入
        self._fade_anim.stop()
        self._fade_anim.setDuration(150)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(1.0)
        self._state = _State.IDLE
        self.show()
        self._fade_anim.start()

        # 启动 3 秒倒计时
        self._timeout_timer.start(3000)
        logger.info("气泡弹出")

    def _calc_position(self, screen) -> QPoint:
        """计算气泡位置：鼠标��下方偏移，带边缘碰撞检测"""
        cursor_pos = QCursor.pos()
        offset_x = self._scaled(self._BASE_OFFSET_X)
        offset_y = self._scaled(self._BASE_OFFSET_Y)
        hotzone = self._scaled(self._BASE_HOTZONE)

        # 获取鼠标所在屏幕的可用区域
        if screen is not None:
            geo = screen.availableGeometry()
        else:
            geo = QGuiApplication.primaryScreen().availableGeometry()

        # 默认右下方
        x = cursor_pos.x() + offset_x
        y = cursor_pos.y() + offset_y

        # 边缘碰撞：靠右翻左
        if x + hotzone > geo.right():
            x = cursor_pos.x() - offset_x - hotzone
        # 边缘碰撞：靠下翻上
        if y + hotzone > geo.bottom():
            y = cursor_pos.y() - offset_y - hotzone

        return QPoint(x, y)

    # --- 绘制 ---

    def paintEvent(self, event) -> None:
        """绘制气泡图标（含手动阴影，不使用 QGraphicsDropShadowEffect）"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        hotzone = self._scaled(self._BASE_HOTZONE)
        visual = self._scaled(self._BASE_VISUAL)
        margin = (hotzone - visual) // 2
        radius = self._scaled(8)

        # 手动绘制柔和阴影（多层半透明圆角矩形，模拟模糊效果）
        shadow_layers = [
            (3, QColor(0, 0, 0, 12)),
            (2, QColor(0, 0, 0, 20)),
            (1, QColor(0, 0, 0, 30)),
        ]
        painter.setPen(Qt.PenStyle.NoPen)
        for offset, color in shadow_layers:
            painter.setBrush(color)
            painter.drawRoundedRect(
                margin - offset, margin + self._scaled(2),
                visual + offset * 2, visual + offset * 2,
                radius + offset, radius + offset,
            )

        # 背景色
        if self._state == _State.SUCCESS:
            bg = self._success_color
        elif self._state == _State.FAILED:
            bg = self._fail_color
        else:
            bg = self._bg_color

        # 绘制圆角方形背景
        painter.setBrush(bg)
        painter.drawRoundedRect(margin, margin, visual, visual, radius, radius)

        # 绘制文字图标
        text_color = self._text_color if self._state == _State.IDLE else QColor(255, 255, 255)
        painter.setPen(QPen(text_color))

        if self._state == _State.SUCCESS:
            icon_text = "✓"
            font_size = self._scaled(18)
        elif self._state == _State.FAILED:
            icon_text = "⚠"
            font_size = self._scaled(16)
        else:
            icon_text = "M↓"
            font_size = self._scaled(12)

        font = QFont("Segoe UI", font_size)
        font.setBold(True)
        font.setPixelSize(font_size)
        painter.setFont(font)
        painter.drawText(
            margin, margin, visual, visual,
            Qt.AlignmentFlag.AlignCenter, icon_text,
        )
        painter.end()

    # --- 鼠标事件 ---

    def enterEvent(self, event) -> None:
        """鼠标进入：暂停倒计时"""
        self._hovered = True
        self._timeout_timer.stop()
        self._success_timer.stop()

    def leaveEvent(self, event) -> None:
        """鼠标离开：恢复倒计时"""
        self._hovered = False
        if self._state == _State.IDLE:
            self._timeout_timer.start(3000)
        elif self._state == _State.SUCCESS:
            self._success_timer.start(1500)

    def mousePressEvent(self, event) -> None:
        """鼠标点击"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self._state == _State.IDLE:
                # 立即切换为成功状态（不等异步保存完成）
                self._timeout_timer.stop()
                self._state = _State.SUCCESS
                self._force_redraw()
                # 启动 1.5 秒展示定时器
                if not self._hovered:
                    self._success_timer.start(1500)
                # 触发异步保存
                self._bus.save_requested.emit(self._text)
                logger.info("点击保存，立即显示成功状态")
            elif self._state == _State.SUCCESS and self._saved_path:
                # 成功状态再次点击：打开文件
                try:
                    os.startfile(self._saved_path)
                    logger.info("打开文件: %s", self._saved_path)
                except Exception as e:
                    logger.error("打开文件失败: %s", e)
        elif event.button() == Qt.MouseButton.RightButton:
            # 右键立即消失
            self._close_immediately()

    def keyPressEvent(self, event) -> None:
        """ESC 键立即消失"""
        if event.key() == Qt.Key.Key_Escape:
            self._close_immediately()

    # --- 保存结果回调 ---

    def _on_save_completed(self, file_path: str) -> None:
        """保存成功：记录文件路径（状态已在点击时切换）"""
        if not self.isVisible() or self._state == _State.CLOSING:
            return
        self._saved_path = file_path
        logger.info("保存成功: %s", file_path)

    def _on_save_failed(self, error: str) -> None:
        """保存失败：回滚为红色 ⚠（即使当前已显示成功状态）"""
        if not self.isVisible() or self._state == _State.CLOSING:
            return
        self._state = _State.FAILED
        self._timeout_timer.stop()
        self._success_timer.stop()
        self._force_redraw()
        # 2 秒后淡出
        QTimer.singleShot(2000, self._fade_out)
        logger.info("保存失败，气泡切换为错误状态")

    # --- 重绘 / 淡出 / 关闭 ---

    def _force_redraw(self) -> None:
        """强制重绘并提交到屏幕

        WA_TranslucentBackground 使用 layered window，repaint() 只更新内部缓冲区，
        不触发 UpdateLayeredWindow。需要额外调用 setWindowOpacity 强制提交 surface。
        """
        self.repaint()
        self.setWindowOpacity(self._opacity)

    def _fade_out(self) -> None:
        """淡出动画"""
        if self._state == _State.CLOSING or not self.isVisible():
            return
        self._state = _State.CLOSING
        self._fade_anim.stop()
        self._fade_anim.setDuration(200)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self._fade_anim.setStartValue(self._opacity)
        self._fade_anim.setEndValue(0.0)
        self._fade_anim.start()

    def _close_immediately(self) -> None:
        """立即关闭，无动画"""
        self._state = _State.CLOSING
        self._timeout_timer.stop()
        self._success_timer.stop()
        self._fade_anim.stop()
        self._opacity = 0.0
        self.hide()
