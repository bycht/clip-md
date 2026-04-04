"""clipboard_monitor 单元测试"""

import sys

import pytest
from PyQt6.QtWidgets import QApplication

from clipboard_monitor import ClipboardMonitor
from platform_utils import get_foreground_process_name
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
    conn = bus.content_detected.connect(lambda t: detected.append(t))
    yield mon, detected, cfg
    bus.content_detected.disconnect(conn)


# --- 所有文本都触发 ---

class TestAllTextTriggers:
    def test_plain_text_triggers(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._process_text("普通短文本")
        assert len(detected) == 1

    def test_markdown_triggers(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._process_text("# 标题\n\n- 列表一\n- 列表二")
        assert len(detected) == 1

    def test_code_triggers(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._process_text("```python\ndef foo():\n    pass\n```")
        assert len(detected) == 1


# --- 去重 ---

class TestDedup:
    def test_same_content_ignored(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        mon._process_text("第一次出现的文本")
        assert len(detected) == 1
        detected.clear()
        mon._process_text("第一次出现的文本")
        assert len(detected) == 0

    def test_saved_content_ignored(self, monitor_and_signals):
        mon, detected, _ = monitor_and_signals
        text = "这段文本已经保存过了"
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
        fg = get_foreground_process_name()
        if fg:
            cfg._data["suppress_processes"] = [fg]
            mon._last_text = ""
            mon._process_text("应该被抑制的文本")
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
        name = get_foreground_process_name()
        assert isinstance(name, str)

    def test_returns_exe_name(self):
        name = get_foreground_process_name()
        if name:
            assert "." in name
