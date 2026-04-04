"""ClipMD 主入口 - 串联所有模块、单实例守护、日志初始化"""

import ctypes
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox


def _setup_logging() -> None:
    """初始化日志：RotatingFileHandler，%APPDATA%/ClipMD/clipmd.log，1MB x 2"""
    log_dir = Path(os.environ.get("APPDATA", "")) / "ClipMD"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "clipmd.log"

    handler = RotatingFileHandler(
        log_path, maxBytes=1_000_000, backupCount=2, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)


def _ensure_single_instance() -> bool:
    """使用 Windows 命名 Mutex 确保单实例，返回 True 表示是首个实例"""
    try:
        mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "ClipMD_SingleInstance_Mutex")
        last_error = ctypes.windll.kernel32.GetLastError()
        ERROR_ALREADY_EXISTS = 183
        if last_error == ERROR_ALREADY_EXISTS:
            return False
        return True
    except Exception:
        # 无法创建 Mutex 时放行，避免阻止启动
        return True


def main() -> None:
    """主函数"""
    # 高 DPI 适配（必须在 QApplication 之前设置）
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # 无主窗口，托盘常驻

    # 单实例守护
    if not _ensure_single_instance():
        QMessageBox.information(None, "ClipMD", "ClipMD 已在运行")
        sys.exit(0)

    # 日志初始化
    _setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("ClipMD 启动")

    # 实例化配置管理器
    from config_manager import ConfigManager
    config_mgr = ConfigManager()

    # 首次启动检测
    tray_guide = None  # 引导气泡引用，防止被垃圾回收
    if config_mgr.load() is None:
        from welcome_dialog import WelcomeDialog
        dlg = WelcomeDialog(config_mgr)
        result = dlg.exec()
        if result != WelcomeDialog.DialogCode.Accepted:
            logger.info("用户取消首次引导，退出")
            sys.exit(0)
        # welcome_dialog 已写入配置，重新加载
        config_mgr.load()
        logger.info("首次引导完成，保存路径: %s", config_mgr.get("save_path"))

        # 延迟 300ms 显示托盘引导气泡（等托盘图标先出现）
        from tray_guide import TrayGuide
        tray_guide = TrayGuide()
        QTimer.singleShot(300, tray_guide.show_guide)

    # 预热 jieba 分词词典（子线程，不阻塞 UI）
    import threading
    from keyword_extractor import warmup as _ke_warmup
    threading.Thread(target=_ke_warmup, daemon=True).start()

    # 实例化所有模块（信号连接在各模块构造函数中完成）
    from bubble_widget import BubbleWidget
    from clipboard_monitor import ClipboardMonitor
    from file_saver import FileSaver
    from tray_manager import TrayManager

    clipboard_monitor = ClipboardMonitor(config_mgr)
    file_saver = FileSaver(config_mgr)
    bubble = BubbleWidget()
    tray = TrayManager(config_mgr)

    # 启动剪贴板监听
    clipboard_monitor.start()

    logger.info("所有模块已启动，进入事件循环")
    exit_code = app.exec()
    logger.info("ClipMD 退出，exit_code=%d", exit_code)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
