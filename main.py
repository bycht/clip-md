"""ClipMD 主入口 - 串联所有模块、单实例守护、日志初始化（跨平台）"""

import logging
import sys
from logging.handlers import RotatingFileHandler

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox


def _setup_logging() -> None:
    """初始化日志：RotatingFileHandler，平台规范日志目录，1MB x 2"""
    from platform_utils import get_log_dir

    log_dir = get_log_dir()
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


def main() -> None:
    """主函数"""
    # 1. 日志（不依赖 Qt，最先初始化以捕获所有早期事件）
    _setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("ClipMD 启动")

    # 2. 高 DPI 适配（必须在 QApplication 之前设置）
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    # 3. QApplication
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # 无主窗口，托盘常驻

    # 4. 提前加载配置以读取语言偏好（i18n 需要在任何 UI 之前初始化）
    from config_manager import ConfigManager
    config_mgr = ConfigManager()
    existing_config = config_mgr.load()
    user_language = (
        existing_config.get("language", "auto") if existing_config else "auto"
    )

    # 5. 初始化 i18n（必须在任何用户可见的 UI 字符串之前）
    import i18n
    i18n.init(user_language)
    from i18n import tr

    # 6. 单实例守护（跨平台）
    from platform_utils import ensure_single_instance
    if not ensure_single_instance():
        QMessageBox.information(None, "ClipMD", tr("main.already_running"))
        sys.exit(0)

    # 7. 首次启动检测
    tray_guide = None  # 引导气泡引用，防止被垃圾回收
    if existing_config is None:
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
