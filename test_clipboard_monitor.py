"""clipboard_monitor 单元测试"""

import sys

import pytest
from PyQt6.QtWidgets import QApplication

from clipboard_monitor import ClipboardMonitor, _get_foreground_process_name
from signal_bus import get_signal_bus


@pytest.fixture(scope="session")
def qapp():
    """整个测试会话共享一个 QApplication"""
    app = QApplication.instance() or QApplication(sys.argv)
    return app


class MockConfig:
    """可配置的 mock"""

    def __init__(self, **overrides):
        self._data = {
            "mode": "md",
            "score_threshold": 4,
            "suppress_processes": [],
        }
        self._data.update(overrides)

    def get(self, key, default=None):
        return self._data.get(key, default)


@pytest.fixture()
def monitor_and_signals(qapp):
    """返回一个新 monitor + 收集 content_detected 信号的列表"""
    bus = get_signal_bus()
    cfg = MockConfig()
    mon = ClipboardMonitor(cfg)
    detected = []
    conn = bus.content_detected.connect(lambda t, m: detected.append((t, m)))
    yield mon, detected, cfg
    bus.content_detected.disconnect(conn)


# --- MD 模式 ---

class TestMdMode:
    def test_plain_text_ignored(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._process_text("普通短文本")
        assert len(detected) == 0

    def test_markdown_triggers(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        text = "# 标题\n\n足够长的正文内容确保超过三十个字符的限制要求\n\n- 一\n- 二"
        mon._process_text(text)
        assert len(detected) == 1
        assert detected[0][1] is True  # is_markdown

    def test_short_markdown_ignored(self, monitor_and_signals):
        """< 30 字符的 MD 内容在 MD 模式下不触发"""
        mon, detected, _ = monitor_and_signals
        mon._process_text("# Hi")
        assert len(detected) == 0

    def test_code_only_ignored(self, monitor_and_signals):
        """纯代码片段在 MD 模式下不触发"""
        mon, detected, _ = monitor_and_signals
        text = "```python\ndef foo():\n    pass\n```\n这段文本足够长超过三十个字符避免短文本过滤"
        mon._process_text(text)
        assert len(detected) == 0


# --- 智能模式 ---

class TestSmartMode:
    def test_non_md_triggers(self, monitor_and_signals):
        mon, detected, cfg = monitor_and_signals
        cfg._data["mode"] = "smart"
        mon._process_text("普通文本在智能模式下应该触发保存操作")
        assert len(detected) == 1
        assert detected[0][1] is False  # is_markdown = False

    def test_md_also_triggers(self, monitor_and_signals):
        mon, detected, cfg = monitor_and_signals
        cfg._data["mode"] = "smart"
        text = "# 标题\n\n足够长的正文内容确保超过三十个字符的限制\n\n- 一\n- 二"
        mon._process_text(text)
        assert len(detected) == 1
        assert detected[0][1] is True


# --- 去重 ---

class TestDedup:
    def test_same_content_ignored(self, monitor_and_signals):
        mon, detected, cfg = monitor_and_signals
        cfg._data["mode"] = "smart"
        mon._process_text("第一次出现的文本内容")
        assert len(detected) == 1
        detected.clear()
        mon._process_text("第一次出现的文本内容")
        assert len(detected) == 0

    def test_saved_content_ignored(self, monitor_and_signals):
        mon, detected, cfg = monitor_and_signals
        cfg._data["mode"] = "smart"
        text = "这段文本已经保存过了不应再触发"
        mon._last_saved_text = text
        mon._last_text = ""
        mon._process_text(text)
        assert len(detected) == 0

    def test_empty_text_ignored(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._last_text = ""
        mon._process_text("   \n\n  ")
        assert len(detected) == 0


# --- 智能抑制 ---

class TestSuppression:
    def test_whitelisted_process_suppressed(self, monitor_and_signals):
        mon, detected, cfg = monitor_and_signals
        cfg._data["mode"] = "smart"
        # 把当前前台进程加入白名单
        fg = _get_foreground_process_name()
        if fg:
            cfg._data["suppress_processes"] = [fg]
            mon._last_text = ""
            mon._process_text("应该被抑制的文本内容信息")
            assert len(detected) == 0


# --- 暂停/恢复 ---

class TestPause:
    def test_pause_toggled(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._on_pause_toggled(True)
        assert mon._paused is True
        mon._on_pause_toggled(False)
        assert mon._paused is False


# --- 前台进程名获取 ---

class TestForegroundProcess:
    def test_returns_string(self):
        name = _get_foreground_process_name()
        assert isinstance(name, str)

    def test_returns_exe_name(self):
        name = _get_foreground_process_name()
        # 应该像 "WindowsTerminal.exe" 这样的格式
        if name:
            assert "." in name
