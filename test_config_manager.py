"""config_manager 单元测试"""

import json
import os
import shutil
import tempfile

import pytest

# 必须在 import config_manager 之前设置 APPDATA，否则模块级常量已绑定
_tmp_appdata = tempfile.mkdtemp()
os.environ["APPDATA"] = _tmp_appdata

import importlib
import config_manager as cm

# 每次测试前 reload，确保 CONFIG_DIR/CONFIG_PATH 指向临时目录
importlib.reload(cm)

from signal_bus import get_signal_bus


@pytest.fixture(autouse=True)
def _clean_config_dir():
    """每个测试前清空配置目录"""
    if cm.CONFIG_DIR.exists():
        shutil.rmtree(cm.CONFIG_DIR)
    yield
    if cm.CONFIG_DIR.exists():
        shutil.rmtree(cm.CONFIG_DIR)


class TestLoad:
    def test_no_file_returns_none(self):
        mgr = cm.ConfigManager()
        assert mgr.load() is None

    def test_load_valid_config(self):
        cm.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        cm.CONFIG_PATH.write_text(
            json.dumps({"mode": "smart"}), encoding="utf-8"
        )
        mgr = cm.ConfigManager()
        cfg = mgr.load()
        assert cfg is not None
        assert cfg["mode"] == "smart"

    def test_load_corrupted_json_returns_none(self):
        cm.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        cm.CONFIG_PATH.write_text("{invalid json", encoding="utf-8")
        mgr = cm.ConfigManager()
        assert mgr.load() is None


class TestSave:
    def test_save_creates_file(self):
        mgr = cm.ConfigManager()
        mgr.save(dict(cm.DEFAULT_CONFIG))
        assert cm.CONFIG_PATH.exists()

    def test_save_is_valid_json(self):
        mgr = cm.ConfigManager()
        mgr.save(dict(cm.DEFAULT_CONFIG))
        data = json.loads(cm.CONFIG_PATH.read_text(encoding="utf-8"))
        assert data["bubble_timeout_sec"] == 3

    def test_save_roundtrip(self):
        mgr = cm.ConfigManager()
        cfg = dict(cm.DEFAULT_CONFIG)
        cfg["save_path"] = "D:/Custom"
        mgr.save(cfg)

        mgr2 = cm.ConfigManager()
        loaded = mgr2.load()
        assert loaded["save_path"] == "D:/Custom"

    def test_save_emits_config_changed(self):
        bus = get_signal_bus()
        received = []
        bus.config_changed.connect(lambda c: received.append(c))

        mgr = cm.ConfigManager()
        mgr.save(dict(cm.DEFAULT_CONFIG))
        assert len(received) == 1
        assert "save_path" in received[0]


class TestGetSet:
    def test_get_returns_default_when_no_config(self):
        mgr = cm.ConfigManager()
        assert mgr.get("mode", "fallback") == "fallback"

    def test_set_persists(self):
        mgr = cm.ConfigManager()
        mgr.set("mode", "smart")
        assert mgr.get("mode") == "smart"

        mgr2 = cm.ConfigManager()
        mgr2.load()
        assert mgr2.get("mode") == "smart"


class TestDefaultConfig:
    def test_all_keys_present(self):
        expected = {
            "save_path", "auto_start", "paused",
            "bubble_timeout_sec",
            "hotkey", "suppress_processes",
            "language",
        }
        assert set(cm.DEFAULT_CONFIG.keys()) == expected

    def test_default_bubble_timeout(self):
        assert cm.DEFAULT_CONFIG["bubble_timeout_sec"] == 3

    def test_default_language_is_auto(self):
        assert cm.DEFAULT_CONFIG["language"] == "auto"
