"""首次启动引导窗口 - 毛玻璃效果，跟随系统深色/浅色主题"""

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QColor, QMouseEvent, QPainter
from PyQt6.QtWidgets import (
    QDialog,
    QFileDialog,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from config_manager import DEFAULT_CONFIG
from i18n import tr
from theme_utils import enable_acrylic, is_dark_theme


# 样式表（背景透明，让毛玻璃效果透出来）
_DARK_STYLE = """
* {
    background: transparent;
}
QLabel#title {
    color: #ffffff;
    font-size: 18px;
    font-weight: bold;
}
QLabel#desc {
    color: #bbbbbb;
    font-size: 13px;
}
QPushButton {
    background-color: rgba(255, 255, 255, 0.08);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: rgba(255, 255, 255, 0.15);
}
QPushButton#primary {
    background-color: #0078d4;
    border: 1px solid #0078d4;
}
QPushButton#primary:hover {
    background-color: #1a86d9;
}
"""

_LIGHT_STYLE = """
* {
    background: transparent;
}
QLabel#title {
    color: #1a1a1a;
    font-size: 18px;
    font-weight: bold;
}
QLabel#desc {
    color: #444444;
    font-size: 13px;
}
QPushButton {
    background-color: rgba(0, 0, 0, 0.05);
    color: #1a1a1a;
    border: 1px solid rgba(0, 0, 0, 0.1);
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: rgba(0, 0, 0, 0.1);
}
QPushButton#primary {
    background-color: #0078d4;
    color: #ffffff;
    border: 1px solid #0078d4;
}
QPushButton#primary:hover {
    background-color: #1a86d9;
}
"""

# 纯色 fallback 样式（毛玻璃不可用时）
_DARK_FALLBACK_BG = QColor(30, 30, 30, 230)
_LIGHT_FALLBACK_BG = QColor(245, 245, 245, 230)


class WelcomeDialog(QDialog):
    """首次启动欢迎窗口"""

    def __init__(self, config_manager) -> None:
        super().__init__(None)
        self._config = config_manager
        self._chosen_path: str = ""
        self._dark = is_dark_theme()
        self._blur_enabled: bool = False
        self._blur_active: bool = False  # 毛玻璃是否实际生效
        self._drag_pos: QPoint | None = None  # 拖动起始位置

        self.setWindowTitle("ClipMD")
        self.setFixedSize(400, 200)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # 跟随系统主题
        self.setStyleSheet(_DARK_STYLE if self._dark else _LIGHT_STYLE)

        # 投影
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        self._build_ui()

    def showEvent(self, event) -> None:
        """窗口显示时启用毛玻璃效果（需要在窗口有 HWND 后调用）"""
        super().showEvent(event)
        if not self._blur_enabled:
            self._apply_blur()
            self._blur_enabled = True

    def _apply_blur(self) -> None:
        """尝试启用 Acrylic 毛玻璃（不用 Mica，Mica 会采样壁纸导致偏色）"""
        hwnd = int(self.winId())
        if enable_acrylic(hwnd, self._dark):
            self._blur_active = True
            return
        # 失败：fallback 由 paintEvent 绘制不透明背景

    def paintEvent(self, event) -> None:
        """绘制圆角背景：毛玻璃生效时极淡底色，否则用不透明 fallback"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        if self._blur_active:
            # 毛玻璃已生效，Acrylic 自带底色，这里不再叠加
            painter.setBrush(QColor(0, 0, 0, 1))
        else:
            painter.setBrush(_DARK_FALLBACK_BG if self._dark else _LIGHT_FALLBACK_BG)

        painter.drawRoundedRect(self.rect(), 12, 12)
        painter.end()

    # --- 拖动支持（无边框窗口）---

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_pos = None

    def _build_ui(self) -> None:
        """构建界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(12)

        # 标题
        title = QLabel(tr("welcome.title"))
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 说明
        desc = QLabel(tr("welcome.description"))
        desc.setObjectName("desc")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        layout.addStretch()

        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        default_path = DEFAULT_CONFIG["save_path"]
        btn_default = QPushButton(tr("welcome.btn_default"))
        btn_default.setToolTip(default_path)
        btn_default.clicked.connect(lambda: self._accept_path(default_path))
        btn_layout.addWidget(btn_default)

        btn_choose = QPushButton(tr("welcome.btn_choose"))
        btn_choose.setObjectName("primary")
        btn_choose.clicked.connect(self._choose_folder)
        btn_layout.addWidget(btn_choose)

        layout.addLayout(btn_layout)

    def _choose_folder(self) -> None:
        """打开文件夹选择器"""
        path = QFileDialog.getExistingDirectory(self, tr("welcome.dialog_choose_folder"))
        if path:
            self._accept_path(path)

    def _accept_path(self, path: str) -> None:
        """确认路径，写入配置，关闭窗口"""
        self._chosen_path = path
        # 写入完整默认配置 + 用户选的路径
        config = dict(DEFAULT_CONFIG)
        config["save_path"] = path
        self._config.save(config)
        self.accept()

    @property
    def chosen_path(self) -> str:
        """用户选择的保存路径"""
        return self._chosen_path
