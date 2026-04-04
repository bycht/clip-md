"""剪贴板监听 - QClipboard.dataChanged 事件驱动 + fallback 轮询 + 智能抑制"""

import ctypes
import ctypes.wintypes
import logging

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)

# --- Windows API 声明 ---

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi


def _get_foreground_process_name() -> str:
    """获取当前前台窗口的进程名（如 Code.exe），失败时返回空字符串"""
    try:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return ""
        pid = ctypes.wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == 0:
            return ""
        # 打开进程获取名称
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        handle = kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value
        )
        if not handle:
            return ""
        try:
            buf = ctypes.create_unicode_buffer(260)
            size = ctypes.wintypes.DWORD(260)
            if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
                # 返回文件名部分，如 "Code.exe"
                full_path = buf.value
                return full_path.rsplit("\\", 1)[-1]
            return ""
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        return ""


class ClipboardMonitor:
    """剪贴板监听器，检测内容变化并通过信号总线通知"""

    def __init__(self, config_manager) -> None:
        self._bus = get_signal_bus()
        self._config = config_manager
        self._last_text: str = ""
        self._last_saved_text: str = ""
        self._paused: bool = False
        self._fallback_timer: QTimer | None = None

        # 监听信号总线
        self._bus.pause_toggled.connect(self._on_pause_toggled)
        self._bus.save_completed.connect(self._on_save_completed)

    def start(self) -> None:
        """启动剪贴板监听"""
        clipboard = QApplication.clipboard()
        if clipboard is None:
            logger.error("无法获取 QClipboard 实例")
            return

        # 记录当前剪贴板内容，避免启动时立即触发
        self._last_text = clipboard.text() or ""

        # 优先使用 dataChanged 信号（事件驱动，零轮询）
        clipboard.dataChanged.connect(self._on_clipboard_changed)
        logger.info("剪贴板监听已启动（dataChanged 模式）")

    def start_fallback(self) -> None:
        """启动 fallback 轮询模式（500ms QTimer + win32clipboard）"""
        if self._fallback_timer is not None:
            return
        self._fallback_timer = QTimer()
        self._fallback_timer.setInterval(500)
        self._fallback_timer.timeout.connect(self._poll_clipboard)
        self._fallback_timer.start()
        logger.info("剪贴板监听已启动（fallback 轮询模式）")

    def stop(self) -> None:
        """停止监听"""
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            try:
                clipboard.dataChanged.disconnect(self._on_clipboard_changed)
            except TypeError:
                pass
        if self._fallback_timer is not None:
            self._fallback_timer.stop()
            self._fallback_timer = None
        logger.info("剪贴板监听已停止")

    def _on_clipboard_changed(self) -> None:
        """dataChanged 信号回调"""
        if self._paused:
            return
        clipboard = QApplication.clipboard()
        if clipboard is None:
            return
        try:
            text = clipboard.text() or ""
        except Exception:
            logger.debug("剪贴板读取失败，静默跳过")
            return
        self._process_text(text)

    def _poll_clipboard(self) -> None:
        """fallback 轮询：通过 win32clipboard 读取 CF_UNICODETEXT"""
        if self._paused:
            return
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            try:
                if win32clipboard.IsClipboardFormatAvailable(
                    win32clipboard.CF_UNICODETEXT
                ):
                    text = win32clipboard.GetClipboardData(
                        win32clipboard.CF_UNICODETEXT
                    )
                else:
                    text = ""
            finally:
                win32clipboard.CloseClipboard()
        except Exception:
            # 剪贴板被锁定或其他错误，静默跳过
            return
        self._process_text(text or "")

    def _process_text(self, text: str) -> None:
        """处理剪贴板文本：去重、智能抑制、发信号"""
        # 内容 diff 去重
        if text == self._last_text:
            return
        self._last_text = text

        # 空文本不处理
        if not text.strip():
            return

        # 与上次已保存内容相同，跳过
        if text == self._last_saved_text:
            return

        # 智能抑制：前台进程在白名单��则跳过
        suppress_list = self._config.get("suppress_processes", [])
        if suppress_list:
            fg_process = _get_foreground_process_name()
            if fg_process and fg_process in suppress_list:
                logger.debug("智能抑制：前台进程 %s 在白名单中，跳过", fg_process)
                return

        self._bus.content_detected.emit(text)
        logger.info("检测到剪贴板内容变化")

    def _on_pause_toggled(self, paused: bool) -> None:
        """暂停/恢复"""
        self._paused = paused
        logger.info("监听%s", "已暂停" if paused else "已恢复")

    def _on_save_completed(self, file_path: str) -> None:
        """保存成功后记录已保存内容，用于重复内容检测"""
        self._last_saved_text = self._last_text
