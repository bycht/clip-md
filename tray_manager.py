"""系统托盘管理 - 托盘图标、右键菜单、全局快捷键、最近未保存队列"""

import logging
import os
import sys
import winreg
from collections import deque
from pathlib import Path

import keyboard
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QFileDialog, QMenu, QSystemTrayIcon

from file_saver import extract_title
from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)

# 图标资源路径（打包后在临时目录中，开发时在项目目录中）
_BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
ICON_NORMAL = _BASE_DIR / "assets" / "icon.ico"
ICON_PAUSED = _BASE_DIR / "assets" / "icon_paused.ico"

# 注册表路径
_REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_REG_APP_NAME = "ClipMD"


class TrayManager:
    """系统托盘管理器"""

    def __init__(self, config_manager) -> None:
        self._bus = get_signal_bus()
        self._config = config_manager
        self._today_count: int = 0
        self._paused: bool = self._config.get("paused", False)

        # 最近未保存队列：(原文, is_markdown)，最多 5 条
        self._unsaved_queue: deque[tuple[str, bool]] = deque(maxlen=5)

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
        """根据暂停状态切换图标"""
        icon_path = ICON_PAUSED if self._paused else ICON_NORMAL
        if icon_path.exists():
            self._tray.setIcon(QIcon(str(icon_path)))
        else:
            # 备用：使用应用图标
            app = QApplication.instance()
            if app:
                self._tray.setIcon(app.windowIcon())

    def _update_tooltip(self) -> None:
        """更新托盘 Tooltip"""
        if self._paused:
            self._tray.setToolTip("ClipMD · 已暂停")
        else:
            mode = self._config.get("mode", "md")
            mode_text = "智能模式" if mode == "smart" else "MD模式"
            self._tray.setToolTip(
                f"ClipMD · {mode_text} · 今日已保存 {self._today_count} 条"
            )

    # --- 右键菜单 ---

    def _build_menu(self) -> None:
        """构建右键菜单"""
        self._menu.clear()

        # 设置保存路径
        self._menu.addAction("设置保存路径...", self._choose_save_path)

        # 打开保存文件夹
        self._menu.addAction("打开保存文件夹", self._open_save_folder)

        self._menu.addSeparator()

        # 最近未保存（子菜单）
        self._unsaved_menu = self._menu.addMenu("最近未保存")
        self._rebuild_unsaved_menu()

        self._menu.addSeparator()

        # 模式切换
        mode = self._config.get("mode", "md")
        self._mode_action = self._menu.addAction(
            "智能模式" if mode == "md" else "MD模式",
            self._toggle_mode,
        )
        self._update_mode_action_text()

        # 暂停/恢复
        self._pause_action = self._menu.addAction("", self._toggle_pause)
        self._update_pause_action_text()

        # 开机自启
        self._autostart_action = self._menu.addAction("开机自启", self._toggle_autostart)
        self._autostart_action.setCheckable(True)
        self._autostart_action.setChecked(self._is_autostart_enabled())

        self._menu.addSeparator()

        # 退出
        self._menu.addAction("退出", self._quit)

    def _rebuild_unsaved_menu(self) -> None:
        """重建最近未保存子菜单"""
        self._unsaved_menu.clear()
        if not self._unsaved_queue:
            action = self._unsaved_menu.addAction("（空）")
            action.setEnabled(False)
            return
        for i, (text, is_md) in enumerate(self._unsaved_queue):
            title = extract_title(text, is_md)
            prefix = "[MD] " if is_md else "[TXT] "
            action = self._unsaved_menu.addAction(
                prefix + title,
                lambda checked=False, t=text, m=is_md: self._save_from_queue(t, m),
            )

    def _update_mode_action_text(self) -> None:
        """更新模式菜单项文字"""
        mode = self._config.get("mode", "md")
        if mode == "md":
            self._mode_action.setText("切换到 智能模式")
        else:
            self._mode_action.setText("切换到 MD模式")

    def _update_pause_action_text(self) -> None:
        """更新暂停菜单项文字"""
        if self._paused:
            self._pause_action.setText("恢复监听")
        else:
            self._pause_action.setText("暂停监听")

    # --- 菜单动作 ---

    def _choose_save_path(self) -> None:
        """打开文件夹选择对话框"""
        current = self._config.get("save_path", "")
        path = QFileDialog.getExistingDirectory(None, "选择保存文件夹", current)
        if path:
            self._config.set("save_path", path)
            logger.info("保存路径已更新: %s", path)

    def _open_save_folder(self) -> None:
        """打开保存文件夹"""
        save_path = self._config.get("save_path", "")
        if save_path and Path(save_path).exists():
            os.startfile(save_path)
        else:
            logger.warning("保存路径不存在: %s", save_path)

    def _toggle_mode(self) -> None:
        """切换工作模式"""
        current = self._config.get("mode", "md")
        new_mode = "smart" if current == "md" else "md"
        self._config.set("mode", new_mode)
        self._bus.mode_changed.emit(new_mode)
        self._update_mode_action_text()
        self._update_tooltip()
        logger.info("模式切换: %s → %s", current, new_mode)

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
        if self._is_autostart_enabled():
            self._remove_autostart()
            self._autostart_action.setChecked(False)
        else:
            self._set_autostart()
            self._autostart_action.setChecked(True)
        self._config.set("auto_start", self._is_autostart_enabled())

    def _save_from_queue(self, text: str, is_markdown: bool) -> None:
        """从未保存队列中保存某条"""
        self._bus.save_requested.emit(text, is_markdown)
        # 从队列中移除
        try:
            self._unsaved_queue.remove((text, is_markdown))
        except ValueError:
            pass
        self._rebuild_unsaved_menu()

    def _quit(self) -> None:
        """退出应用"""
        self._unregister_hotkey()
        self._tray.hide()
        QApplication.quit()

    # --- 左键点击 ---

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """托盘图标被点击"""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._open_save_folder()

    # --- 信号回调 ---

    def _on_content_detected(self, text: str, is_markdown: bool) -> None:
        """新内容检测到，加入未保存队列"""
        self._unsaved_queue.append((text, is_markdown))
        self._rebuild_unsaved_menu()

    def _on_save_completed(self, file_path: str) -> None:
        """保存成功，更新计数和队列"""
        self._today_count += 1
        self._update_tooltip()
        # 从未保存队列中移除已保存的内容（如果存在）
        # 无法精确匹配原文，所以不做移除（气泡点击保存时不经过队列）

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
        try:
            keyboard.add_hotkey(hotkey, self._on_hotkey, suppress=False)
            self._hotkey_registered = True
            logger.info("全局快捷键已注册: %s", hotkey)
        except Exception as e:
            logger.error("全局快捷键注册失败: %s", e)

    def _unregister_hotkey(self) -> None:
        """注销全局快捷键"""
        if self._hotkey_registered:
            try:
                keyboard.unhook_all_hotkeys()
                self._hotkey_registered = False
            except Exception:
                pass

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
        # 强制保存为 Markdown
        self._bus.save_requested.emit(text, True)
        logger.info("快捷键触发强制保存为 .md")

    # --- 开机自启（注册表）---

    @staticmethod
    def _is_autostart_enabled() -> bool:
        """检查是否已设置开机自启"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG_RUN_KEY, 0, winreg.KEY_READ)
            try:
                winreg.QueryValueEx(key, _REG_APP_NAME)
                return True
            except FileNotFoundError:
                return False
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False

    @staticmethod
    def _set_autostart() -> None:
        """写入注册表，启用开机自启"""
        try:
            exe_path = sys.executable
            # 如果是打包的 exe，直接用；否则用 python + 脚本路径
            if getattr(sys, "frozen", False):
                cmd = f'"{exe_path}"'
            else:
                script = Path(__file__).parent / "main.py"
                cmd = f'"{exe_path}" "{script}"'
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG_RUN_KEY, 0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, _REG_APP_NAME, 0, winreg.REG_SZ, cmd)
            winreg.CloseKey(key)
            logger.info("已启用开机自启")
        except Exception as e:
            logger.error("设置开机自启失败: %s", e)

    @staticmethod
    def _remove_autostart() -> None:
        """删除注册表项，禁用开机自启"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, _REG_RUN_KEY, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, _REG_APP_NAME)
            winreg.CloseKey(key)
            logger.info("已禁用开机自启")
        except FileNotFoundError:
            pass  # 本来就没设置
        except Exception as e:
            logger.error("移除开机自启失败: %s", e)
