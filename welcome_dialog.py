"""首次启动引导窗口 - 选择保存文件夹，风格与气泡一致"""

import winreg
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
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


# 样式表
_DARK_STYLE = """
QDialog {
    background-color: #1e1e1e;
    border-radius: 12px;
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
    background-color: #333333;
    color: #ffffff;
    border: 1px solid #555555;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #444444;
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
QDialog {
    background-color: #f5f5f5;
    border-radius: 12px;
}
QLabel#title {
    color: #1e1e1e;
    font-size: 18px;
    font-weight: bold;
}
QLabel#desc {
    color: #555555;
    font-size: 13px;
}
QPushButton {
    background-color: #e0e0e0;
    color: #1e1e1e;
    border: 1px solid #cccccc;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #d0d0d0;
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


class WelcomeDialog(QDialog):
    """首次启动欢迎窗口"""

    def __init__(self, config_manager) -> None:
        super().__init__(None)
        self._config = config_manager
        self._chosen_path: str = ""

        self.setWindowTitle("ClipMD")
        self.setFixedSize(400, 200)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # 跟随系统主题
        self.setStyleSheet(_DARK_STYLE if _is_dark_theme() else _LIGHT_STYLE)

        # 投影
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        self._build_ui()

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
        desc = QLabel("自动检测剪贴板中的 Markdown 内容，一键保存为本地文件。\n请选择文件保存位置：")
        desc.setObjectName("desc")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        layout.addStretch()

        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        default_path = DEFAULT_CONFIG["save_path"]
        btn_default = QPushButton(f"使用默认路径")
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
