"""系统托盘管理 - 托盘图标、右键菜单、全局快捷键、最近未保存队列（跨平台）"""

import logging
import sys
from collections import deque
from pathlib import Path

from PyQt6.QtGui import QAction, QActionGroup, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMenu,
    QMessageBox,
    QSystemTrayIcon,
)

import i18n
from filename_generator import generate_filename
from i18n import SUPPORTED_LANGUAGES, tr
from platform_utils import (
    is_light_taskbar,
    open_file,
    register_hotkey,
    unregister_hotkeys,
    is_autostart_enabled,
    set_autostart,
    remove_autostart,
)
from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)

# 图标资源路径（打包后在临时目录中，开发时在项目目录中）
_BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
_ICONS = {
    # (任务栏主题, 暂停状态) → 图标路径
    (False, False): _BASE_DIR / "assets" / "icon_light.ico",       # 深色任务栏，正常
    (False, True):  _BASE_DIR / "assets" / "icon_light_paused.ico", # 深色任务栏，暂停
    (True, False):  _BASE_DIR / "assets" / "icon_dark.ico",        # 浅色任务栏，正常
    (True, True):   _BASE_DIR / "assets" / "icon_dark_paused.ico", # 浅色任务栏，暂停
}


class TrayManager:
    """系统托盘管理器"""

    def __init__(self, config_manager) -> None:
        self._bus = get_signal_bus()
        self._config = config_manager
        self._today_count: int = 0
        self._paused: bool = self._config.get("paused", False)

        # 最近未保存队列：原文，最多 5 条
        self._unsaved_queue: deque[str] = deque(maxlen=5)

        # 托盘图标
        self._tray = QSystemTrayIcon()
        self._update_icon()
        self._update_tooltip()

        # 右键菜单
        self._menu = QMenu()
        self._build_menu()
        self._tray.setContextMenu(self._menu)

        # 左键单击 → 打开保存文件夹
        self._tray.activated.connect(self._on_tray_activated)

        # 监听信号
        self._bus.content_detected.connect(self._on_content_detected)
        self._bus.save_completed.connect(self._on_save_completed)
        self._bus.pause_toggled.connect(self._on_pause_toggled)

        # 全局快捷键
        self._hotkey_registered: bool = False
        self._register_hotkey()

        self._tray.show()
        logger.info("系统托盘已启动")

    # --- 图标 & Tooltip ---

    def _update_icon(self) -> None:
        """根据任务栏主题 + 暂停状态选择图标"""
        light = is_light_taskbar()
        icon_path = _ICONS.get((light, self._paused))
        if icon_path and icon_path.exists():
            self._tray.setIcon(QIcon(str(icon_path)))
        else:
            app = QApplication.instance()
            if app:
                self._tray.setIcon(app.windowIcon())

    def _update_tooltip(self) -> None:
        """更新托盘 Tooltip"""
        if self._paused:
            self._tray.setToolTip(tr("tray.tooltip_paused"))
        else:
            self._tray.setToolTip(
                tr("tray.tooltip_monitoring", count=self._today_count)
            )

    # --- 右键菜单 ---

    def _build_menu(self) -> None:
        """构建右键菜单"""
        self._menu.clear()

        # 设置保存路径
        self._menu.addAction(tr("tray.menu_set_save_path"), self._choose_save_path)

        # 打开保存文件夹
        self._menu.addAction(tr("tray.menu_open_save_folder"), self._open_save_folder)

        self._menu.addSeparator()

        # 最近未保存（子菜单）
        self._unsaved_menu = self._menu.addMenu(tr("tray.menu_unsaved"))
        self._rebuild_unsaved_menu()

        self._menu.addSeparator()

        # 暂停/恢复
        self._pause_action = self._menu.addAction("", self._toggle_pause)
        self._update_pause_action_text()

        # 开机自启
        self._autostart_action = self._menu.addAction(
            tr("tray.menu_autostart"), self._toggle_autostart
        )
        self._autostart_action.setCheckable(True)
        self._autostart_action.setChecked(is_autostart_enabled())

        # 语言切换子菜单
        self._build_language_menu()

        self._menu.addSeparator()

        # 退出
        self._menu.addAction(tr("tray.menu_exit"), self._quit)

    def _build_language_menu(self) -> None:
        """构建语言切换子菜单（互斥单选）"""
        lang_menu = self._menu.addMenu(tr("tray.menu_language"))
        # 用 QActionGroup 实现互斥
        self._lang_group = QActionGroup(lang_menu)
        self._lang_group.setExclusive(True)
        current_lang = i18n.get_current_language()
        for code, native_name in SUPPORTED_LANGUAGES:
            action = QAction(native_name, lang_menu)
            action.setCheckable(True)
            action.setChecked(code == current_lang)
            # 用默认参数捕获 code，避免 lambda 闭包问题
            action.triggered.connect(
                lambda checked=False, c=code: self._on_language_selected(c)
            )
            self._lang_group.addAction(action)
            lang_menu.addAction(action)

    def _rebuild_unsaved_menu(self) -> None:
        """重建最近未保存子菜单"""
        self._unsaved_menu.clear()
        if not self._unsaved_queue:
            action = self._unsaved_menu.addAction(tr("tray.menu_unsaved_empty"))
            action.setEnabled(False)
            return
        for text in self._unsaved_queue:
            title = generate_filename(text).removesuffix(".md")
            action = self._unsaved_menu.addAction(
                title,
                lambda checked=False, t=text: self._save_from_queue(t),
            )

    def _update_pause_action_text(self) -> None:
        """更新暂停菜单项文字"""
        if self._paused:
            self._pause_action.setText(tr("tray.menu_resume"))
        else:
            self._pause_action.setText(tr("tray.menu_pause"))

    # --- 菜单动作 ---

    def _choose_save_path(self) -> None:
        """打开文件夹选择对话框"""
        current = self._config.get("save_path", "")
        path = QFileDialog.getExistingDirectory(
            None, tr("tray.dialog_choose_folder"), current
        )
        if path:
            self._config.set("save_path", path)
            logger.info("保存路径已更新: %s", path)

    def _on_language_selected(self, lang_code: str) -> None:
        """切换语言：保存到配置并提示需要重启

        实时切换 Qt 文本会涉及大量 widget 重建（菜单、托盘图标、引导气泡等），
        且首次启动后 welcome_dialog 已经销毁。重启提示是更稳健、更可预期的做法。
        """
        if lang_code == self._config.get("language"):
            return
        self._config.set("language", lang_code)
        logger.info("语言切换为 %s（重启后生效）", lang_code)
        QMessageBox.information(
            None,
            tr("tray.language_changed_title"),
            tr("tray.language_changed_message"),
        )

    def _open_save_folder(self) -> None:
        """打开保存文件夹"""
        save_path = self._config.get("save_path", "")
        if save_path and Path(save_path).exists():
            open_file(save_path)
        else:
            logger.warning("保存路径不存在: %s", save_path)

    def _toggle_pause(self) -> None:
        """暂停/恢复监听"""
        self._paused = not self._paused
        self._config.set("paused", self._paused)
        self._bus.pause_toggled.emit(self._paused)
        self._update_pause_action_text()
        self._update_icon()
        self._update_tooltip()
        logger.info("监听%s", "已暂停" if self._paused else "已恢复")

    def _toggle_autostart(self) -> None:
        """切换开机自启"""
        if is_autostart_enabled():
            remove_autostart()
            self._autostart_action.setChecked(False)
        else:
            set_autostart()
            self._autostart_action.setChecked(True)
        self._config.set("auto_start", is_autostart_enabled())

    def _save_from_queue(self, text: str) -> None:
        """从未保存队列中保存某条"""
        self._bus.save_requested.emit(text)
        # 从队列中移除
        try:
            self._unsaved_queue.remove(text)
        except ValueError:
            pass
        self._rebuild_unsaved_menu()

    def _quit(self) -> None:
        """退出应用"""
        unregister_hotkeys()
        self._tray.hide()
        QApplication.quit()

    # --- 左键点击 ---

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """托盘图标被点击"""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._open_save_folder()

    # --- 信号回调 ---

    def _on_content_detected(self, text: str) -> None:
        """新内容检测到，加入未保存队列"""
        self._unsaved_queue.append(text)
        self._rebuild_unsaved_menu()

    def _on_save_completed(self, file_path: str) -> None:
        """保存成功，更新计数和队列"""
        self._today_count += 1
        self._update_tooltip()

    def _on_pause_toggled(self, paused: bool) -> None:
        """外部触发的暂停状态变更"""
        self._paused = paused
        self._update_pause_action_text()
        self._update_icon()
        self._update_tooltip()

    # --- 全局快捷键 ---

    def _register_hotkey(self) -> None:
        """注册全局快捷键"""
        hotkey = self._config.get("hotkey", "ctrl+alt+m")
        self._hotkey_registered = register_hotkey(hotkey, self._on_hotkey)

    def _on_hotkey(self) -> None:
        """快捷键回调：强制保存当前剪贴板为 .md"""
        clipboard = QApplication.clipboard()
        if clipboard is None:
            return
        try:
            text = clipboard.text() or ""
        except Exception:
            return
        if not text.strip():
            return
        self._bus.save_requested.emit(text)
        logger.info("快捷键触发保存为 .md")
