"""信号总线 - 所有模块间通信的枢纽，QObject 单例"""

from PyQt6.QtCore import QObject, pyqtSignal


class SignalBus(QObject):
    """全局信号总线，各模块只通过这里的信号通信，不直接互相引用"""

    # 剪贴板内容变化（原文）
    clipboard_changed = pyqtSignal(str)

    # 检测到可保存内容（原文, 是否为 Markdown）
    content_detected = pyqtSignal(str, bool)

    # 用户确认保存（原文, 是否为 Markdown）
    save_requested = pyqtSignal(str, bool)

    # 保存成功（文件路径）
    save_completed = pyqtSignal(str)

    # 保存失败（错误信息）
    save_failed = pyqtSignal(str)

    # 配置变更（完整配置字典）
    config_changed = pyqtSignal(dict)

    # 模式切换（"md" / "smart"）
    mode_changed = pyqtSignal(str)

    # 暂停/恢复切换（True=暂停）
    pause_toggled = pyqtSignal(bool)


# 全局单例
_instance: SignalBus | None = None


def get_signal_bus() -> SignalBus:
    """获取信号总线单例"""
    global _instance
    if _instance is None:
        _instance = SignalBus()
    return _instance
