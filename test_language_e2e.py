"""i18n + 语言切换 端到端集成测试

模拟全新用户的完整生命周期：
1. 全新启动 → 没有 config.json
2. 早期 i18n.init("auto") → 跟随系统 locale
3. welcome_dialog 写入 default config（含 language=auto）
4. tray_manager 渲染语言子菜单
5. 用户点繁中 → tray._on_language_selected("zh_TW")
6. config.json 落盘后 language=zh_TW
7. 模拟下次启动 → 提前 load config → i18n.init("zh_TW") → 实际生效

整个测试用临时 APPDATA 目录，不接触真实用户配置。
"""

import importlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from PyQt6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

# 关键：必须在 import config_manager 之前设置 APPDATA，否则模块级常量已绑定
_tmp_appdata = tempfile.mkdtemp(prefix="clipmd_e2e_")
os.environ["APPDATA"] = _tmp_appdata

import config_manager as cm
import i18n

# reload 让 CONFIG_DIR / CONFIG_PATH 重新计算
importlib.reload(cm)


class TestFreshUserLifecycle(unittest.TestCase):
    """全新用户首次启动 → 配置落盘 → 切换语言 → 重启加载 完整生命周期"""

    def setUp(self):
        # 每个测试前清空临时 config 目录
        if cm.CONFIG_DIR.exists():
            shutil.rmtree(cm.CONFIG_DIR)
        # i18n 状态也重置
        i18n._current_lang = i18n.FALLBACK_LANGUAGE
        i18n._translations = {}

    def tearDown(self):
        if cm.CONFIG_DIR.exists():
            shutil.rmtree(cm.CONFIG_DIR)

    # -------- Step 1: 全新启动，config 不存在 --------

    def test_step1_fresh_start_no_config(self):
        """全新启动时 ConfigManager.load() 返回 None，触发首次引导"""
        mgr = cm.ConfigManager()
        self.assertIsNone(mgr.load())

    # -------- Step 2: i18n auto 检测可正常初始化 --------

    def test_step2_i18n_auto_init_works(self):
        """i18n.init('auto') 在没有任何配置的情况下也能正常工作"""
        i18n.init("auto")
        # 应该返回支持的语言之一
        codes = {c for c, _ in i18n.SUPPORTED_LANGUAGES}
        self.assertIn(i18n.get_current_language(), codes)
        # 取个 key 应该有值
        self.assertNotEqual(i18n.tr("welcome.title"), "[tr:welcome.title]")

    # -------- Step 3: welcome_dialog._accept_path 写入 default+用户路径 --------

    def test_step3_welcome_dialog_writes_default_with_user_path(self):
        """welcome_dialog 写入 DEFAULT_CONFIG + 用户选的路径"""
        from welcome_dialog import WelcomeDialog
        i18n.init("zh_CN")
        mgr = cm.ConfigManager()
        dlg = WelcomeDialog(mgr)
        try:
            dlg._accept_path("D:/Test/ClipMD")

            # config.json 必须存在
            self.assertTrue(cm.CONFIG_PATH.exists())

            # 重新加载，验证内容
            saved = json.loads(cm.CONFIG_PATH.read_text(encoding="utf-8"))
            self.assertEqual(saved["save_path"], "D:/Test/ClipMD")
            # language 字段必须存在，默认 auto
            self.assertEqual(saved.get("language"), "auto")
            # 其他默认字段也都在
            self.assertIn("hotkey", saved)
            self.assertIn("bubble_timeout_sec", saved)
        finally:
            dlg.deleteLater()

    # -------- Step 4: 用 tray_manager 模拟用户点击切换语言 --------

    def test_step4_tray_language_selection_persists_to_disk(self):
        """tray_manager._on_language_selected 真的把语言写到磁盘上的 config.json"""
        from tray_manager import TrayManager
        from welcome_dialog import WelcomeDialog

        i18n.init("zh_CN")

        # 先走 welcome 流程让 config.json 落地
        mgr = cm.ConfigManager()
        dlg = WelcomeDialog(mgr)
        dlg._accept_path("D:/Test/ClipMD")
        dlg.deleteLater()

        # 实例化 tray_manager（mock 掉 hotkey/autostart 避免污染）
        with patch("tray_manager.register_hotkey", return_value=False), \
             patch("tray_manager.is_autostart_enabled", return_value=False), \
             patch("tray_manager.QMessageBox.information"):
            tray = TrayManager(mgr)
            try:
                # 用户点繁中
                tray._on_language_selected("zh_TW")

                # config.json 文件必须更新
                saved = json.loads(cm.CONFIG_PATH.read_text(encoding="utf-8"))
                self.assertEqual(saved["language"], "zh_TW")
                # save_path 不应该被改动
                self.assertEqual(saved["save_path"], "D:/Test/ClipMD")
            finally:
                tray._tray.hide()

    # -------- Step 5: 模拟"下次启动" 读取 language=zh_TW 并实际生效 --------

    def test_step5_next_launch_loads_zh_tw_correctly(self):
        """模拟用户切换为繁中后重启 ClipMD：早期 load → init("zh_TW") → 看到繁体字符串"""
        # 先制造一个含 language=zh_TW 的 config 文件
        cm.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        config = dict(cm.DEFAULT_CONFIG)
        config["language"] = "zh_TW"
        config["save_path"] = "D:/Test/ClipMD"
        cm.CONFIG_PATH.write_text(
            json.dumps(config, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        # 模拟 main.py 启动流程的相关步骤
        mgr = cm.ConfigManager()
        existing_config = mgr.load()
        self.assertIsNotNone(existing_config)
        user_language = existing_config.get("language", "auto")
        self.assertEqual(user_language, "zh_TW")

        i18n.init(user_language)
        self.assertEqual(i18n.get_current_language(), "zh_TW")

        # 此时 tr() 必须返回繁中字符串
        exit_text = i18n.tr("tray.menu_exit")
        # 繁中文件里 menu_exit 是 "退出"
        self.assertEqual(exit_text, "退出")
        # 取个明显不同的 key 验证不是回退
        title = i18n.tr("welcome.title")
        # OpenCC 转换后的繁中："歡迎使用 ClipMD"
        self.assertIn("歡迎", title)

    # -------- Step 6: language=auto 字段在重启时正确触发自动检测 --------

    def test_step6_language_auto_triggers_detection(self):
        """language=auto 时 main.py 的初始化流程应该触发自动检测"""
        cm.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        config = dict(cm.DEFAULT_CONFIG)  # language 默认就是 "auto"
        cm.CONFIG_PATH.write_text(
            json.dumps(config, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        mgr = cm.ConfigManager()
        existing_config = mgr.load()
        user_language = existing_config.get("language", "auto")
        self.assertEqual(user_language, "auto")

        i18n.init(user_language)
        # 自动检测后必须落到合法语言
        codes = {c for c, _ in i18n.SUPPORTED_LANGUAGES}
        self.assertIn(i18n.get_current_language(), codes)

    # -------- Step 7: 缺 language 字段的旧 config（向后兼容） --------

    def test_step7_legacy_config_without_language_field(self):
        """旧版本用户的 config.json 没有 language 字段时，启动逻辑应回退到 auto"""
        cm.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        # 模拟旧 config：故意不写 language 字段
        legacy = {
            "save_path": "D:/Old",
            "auto_start": False,
            "paused": False,
            "bubble_timeout_sec": 3,
            "hotkey": "ctrl+alt+m",
            "suppress_processes": [],
        }
        cm.CONFIG_PATH.write_text(
            json.dumps(legacy, ensure_ascii=False),
            encoding="utf-8",
        )

        mgr = cm.ConfigManager()
        existing_config = mgr.load()
        # 模拟 main.py 第 4 步的 .get("language", "auto")
        user_language = existing_config.get("language", "auto")
        self.assertEqual(user_language, "auto")

        # i18n.init("auto") 应该正常工作
        i18n.init(user_language)
        codes = {c for c, _ in i18n.SUPPORTED_LANGUAGES}
        self.assertIn(i18n.get_current_language(), codes)


class TestPyInstallerPathResolution(unittest.TestCase):
    """验证 i18n._get_translations_dir() 的开发期 vs 打包期路径解析"""

    def test_dev_mode_path(self):
        """开发期：translations 目录在 i18n.py 的同级"""
        # 确保 sys._MEIPASS 不存在
        if hasattr(sys, "_MEIPASS"):
            del sys._MEIPASS
        path = i18n._get_translations_dir()
        # 必须是项目根的 translations
        self.assertEqual(path.name, "translations")
        self.assertTrue(path.exists(), f"translations 目录不存在: {path}")

    def test_meipass_mode_path(self):
        """打包后模式：translations 目录在 _MEIPASS 下"""
        fake_meipass = tempfile.mkdtemp(prefix="fake_meipass_")
        try:
            sys._MEIPASS = fake_meipass
            path = i18n._get_translations_dir()
            self.assertEqual(str(path), str(Path(fake_meipass) / "translations"))
        finally:
            if hasattr(sys, "_MEIPASS"):
                del sys._MEIPASS
            shutil.rmtree(fake_meipass, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
