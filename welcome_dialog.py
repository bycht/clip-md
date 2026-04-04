"""首次启动引导窗口 - 毛玻璃效果，跟随系统深色/浅色主题"""

import ctypes
import ctypes.wintypes
import platform
import winreg

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter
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


def _is_dark_theme() -> bool:
    """检测 Windows 系统是否为深色主题"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return value == 0
    except Exception:
        return True


def _get_windows_build() -> int:
    """获取 Windows 构建号"""
    try:
        return int(platform.version().split(".")[-1])
    except Exception:
        return 0


def _enable_acrylic(hwnd: int, dark: bool) -> bool:
    """通过 SetWindowCompositionAttribute 启用 Acrylic Blur（Win10 1803+）"""
    try:
        # AccentPolicy 结构体
        class ACCENT_POLICY(ctypes.Structure):
            _fields_ = [
                ("AccentState", ctypes.c_int),
                ("AccentFlags", ctypes.c_int),
                ("GradientColor", ctypes.c_uint),
                ("AnimationId", ctypes.c_int),
            ]

        class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
            _fields_ = [
                ("Attribute", ctypes.c_int),
                ("Data", ctypes.POINTER(ACCENT_POLICY)),
                ("SizeOfData", ctypes.c_size_t),
            ]

        # AccentState: ACCENT_ENABLE_ACRYLICBLURBEHIND = 4
        # GradientColor: ABGR 格式的半透明底色
        if dark:
            gradient = 0xBF1E1E1E  # rgba(30,30,30,0.75) → ABGR
        else:
            gradient = 0xBFFFFFFF  # rgba(255,255,255,0.75) → ABGR

        accent = ACCENT_POLICY()
        accent.AccentState = 4  # ACCENT_ENABLE_ACRYLICBLURBEHIND
        accent.AccentFlags = 2  # ACCENT_FLAG_DRAW_ALL_BORDERS
        accent.GradientColor = gradient
        accent.AnimationId = 0

        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19  # WCA_ACCENT_POLICY
        data.Data = ctypes.pointer(accent)
        data.SizeOfData = ctypes.sizeof(accent)

        result = ctypes.windll.user32.SetWindowCompositionAttribute(
            hwnd, ctypes.byref(data)
        )
        return bool(result)
    except Exception:
        return False


def _enable_mica(hwnd: int, dark: bool) -> bool:
    """通过 DwmSetWindowAttribute 启用 Mica 材质（Win11 22000+）"""
    try:
        dwmapi = ctypes.windll.dwmapi

        # 设置深色/浅色模式
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        use_dark = ctypes.c_int(1 if dark else 0)
        dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(use_dark), ctypes.sizeof(use_dark),
        )

        # 启用 Mica 背景
        DWMWA_SYSTEMBACKDROP_TYPE = 38
        backdrop_type = ctypes.c_int(2)  # DWMSBT_MAINWINDOW (Mica)
        result = dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_SYSTEMBACKDROP_TYPE,
            ctypes.byref(backdrop_type), ctypes.sizeof(backdrop_type),
        )
        return result == 0
    except Exception:
        return False


# 样式表（背景透明，让毛玻璃效果透出来）
_DARK_STYLE = """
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
        self._dark = _is_dark_theme()
        self._blur_enabled: bool = False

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
        """尝试启用毛玻璃：Win11 优先 Mica，Win10 用 Acrylic，都失败则 fallback"""
        hwnd = int(self.winId())
        build = _get_windows_build()

        if build >= 22000:
            # Win11：优先 Mica
            if _enable_mica(hwnd, self._dark):
                return
        # Win10 / Mica 失败：尝试 Acrylic
        if _enable_acrylic(hwnd, self._dark):
            return
        # 都失败：fallback 由 paintEvent 绘制半透明背景

    def paintEvent(self, event) -> None:
        """绘制圆角背景（毛玻璃的 fallback，或作为毛玻璃的底色补充）"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        if self._dark:
            painter.setBrush(_DARK_FALLBACK_BG)
        else:
            painter.setBrush(_LIGHT_FALLBACK_BG)

        painter.drawRoundedRect(self.rect(), 12, 12)
        painter.end()

    def _build_ui(self) -> None:
        """构建界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(12)

        # 标题
        title = QLabel("欢迎使用 ClipMD")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 说明
        desc = QLabel("自动检测剪贴板内容，一键保存为本地文件。\n请选择文件保存位置：")
        desc.setObjectName("desc")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        layout.addStretch()

        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        default_path = DEFAULT_CONFIG["save_path"]
        btn_default = QPushButton("使用默认路径")
        btn_default.setToolTip(default_path)
        btn_default.clicked.connect(lambda: self._accept_path(default_path))
        btn_layout.addWidget(btn_default)

        btn_choose = QPushButton("选择保存文件夹")
        btn_choose.setObjectName("primary")
        btn_choose.clicked.connect(self._choose_folder)
        btn_layout.addWidget(btn_choose)

        layout.addLayout(btn_layout)

    def _choose_folder(self) -> None:
        """打开文件夹选择器"""
        path = QFileDialog.getExistingDirectory(self, "选择保存文件夹")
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
