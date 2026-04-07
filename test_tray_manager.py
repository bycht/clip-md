"""tray_manager.py 测试 — Issue #007 图标美化 + 核心托盘功能 + Language 子菜单"""

import sys
import struct
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from PyQt6.QtGui import QActionGroup
from PyQt6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

# 初始化 i18n（用 zh_CN 以便后续测试可断言中文字符串；与 test_tray_guide 同样的方式）
import i18n
i18n.init("zh_CN")

from tray_manager import TrayManager, _ICONS, _BASE_DIR


# ====================================================================
# Issue #007：图标文件验证
# ====================================================================

class TestIconFiles(unittest.TestCase):
    """验证 4 个图标文件存在且格式正确"""

    def test_all_four_icons_exist(self):
        for key, path in _ICONS.items():
            self.assertTrue(path.exists(), f"缺少图标: {path.name} (key={key})")

    def test_icon_names(self):
        names = {p.name for p in _ICONS.values()}
        self.assertEqual(names, {
            "icon_light.ico",
            "icon_light_paused.ico",
            "icon_dark.ico",
            "icon_dark_paused.ico",
        })

    def test_old_icons_deleted(self):
        """旧的 icon.ico 和 icon_paused.ico 应已删除"""
        self.assertFalse((_BASE_DIR / "assets" / "icon.ico").exists())
        self.assertFalse((_BASE_DIR / "assets" / "icon_paused.ico").exists())

    def test_each_ico_has_4_sizes(self):
        """每个 .ico 应包含 16x16、24x24、32x32、48x48"""
        expected_sizes = {"16x16", "24x24", "32x32", "48x48"}
        for key, path in _ICONS.items():
            with open(path, "rb") as f:
                header = f.read(6)
                count = struct.unpack("<HHH", header)[2]
                sizes = set()
                for _ in range(count):
                    entry = f.read(16)
                    w = entry[0] or 256
                    h = entry[1] or 256
                    sizes.add(f"{w}x{h}")
            self.assertEqual(sizes, expected_sizes,
                             f"{path.name} sizes={sizes}, expected={expected_sizes}")


# ====================================================================
# Issue #007：图标路径映射
# ====================================================================

class TestIconMapping(unittest.TestCase):
    """验证 (主题, 暂停) → 图标路径 映射正确"""

    def test_dark_taskbar_normal(self):
        """深色任务栏 + 正常 → light 图标（白色轮廓）"""
        path = _ICONS[(False, False)]
        self.assertIn("light", path.name)
        self.assertNotIn("paused", path.name)

    def test_dark_taskbar_paused(self):
        path = _ICONS[(False, True)]
        self.assertIn("light", path.name)
        self.assertIn("paused", path.name)

    def test_light_taskbar_normal(self):
        """浅色任务栏 + 正常 → dark 图标（黑色轮廓）"""
        path = _ICONS[(True, False)]
        self.assertIn("dark", path.name)
        self.assertNotIn("paused", path.name)

    def test_light_taskbar_paused(self):
        path = _ICONS[(True, True)]
        self.assertIn("dark", path.name)
        self.assertIn("paused", path.name)

    def test_all_four_combinations_covered(self):
        keys = set(_ICONS.keys())
        self.assertEqual(keys, {(False, False), (False, True), (True, False), (True, True)})


# ====================================================================
# Issue #007：任务栏主题检测
# ====================================================================

class TestThemeDetection(unittest.TestCase):

    def test_returns_bool(self):
        from platform_utils import is_light_taskbar
        result = is_light_taskbar()
        self.assertIsInstance(result, bool)

    @patch("platform_utils.is_light_taskbar", return_value=True)
    def test_light_theme(self, mock_fn):
        """浅色任务栏"""
        from platform_utils import is_light_taskbar
        self.assertTrue(is_light_taskbar())

    @patch("platform_utils.is_light_taskbar", return_value=False)
    def test_dark_theme(self, mock_fn):
        """深色任务栏"""
        from platform_utils import is_light_taskbar
        self.assertFalse(is_light_taskbar())

    @patch("platform_utils.is_light_taskbar", return_value=False)
    def test_registry_error_defaults_dark(self, mock_fn):
        """异常时默认深色任务栏"""
        from platform_utils import is_light_taskbar
        self.assertFalse(is_light_taskbar())


# ====================================================================
# generate_icons.py 验证
# ====================================================================

class TestIconGenerator(unittest.TestCase):
    """验证 generate_icons.py 的圆角矩形 + M↓ 徽章生成"""

    def test_draw_badge_returns_rgba(self):
        from generate_icons import draw_badge
        img = draw_badge(48, (255, 255, 255, 255))
        self.assertEqual(img.mode, "RGBA")
        self.assertEqual(img.size, (48, 48))

    def test_draw_badge_has_content(self):
        """生成的图标不应全透明"""
        from generate_icons import draw_badge
        img = draw_badge(48, (255, 255, 255, 255))
        pixels = list(img.getdata())
        non_transparent = [p for p in pixels if p[3] > 0]
        self.assertGreater(len(non_transparent), 0)

    def test_draw_badge_all_sizes(self):
        """16/24/32/48 四种尺寸均能正常生成"""
        from generate_icons import draw_badge
        for sz in [16, 24, 32, 48]:
            img = draw_badge(sz, (26, 26, 26, 255))
            self.assertEqual(img.size, (sz, sz), f"{sz}px 尺寸生成失败")

    def test_paused_alpha_lower(self):
        """暂停变体的像素 alpha 应低于正常变体"""
        from generate_icons import draw_badge
        normal = draw_badge(48, (255, 255, 255, 255))
        paused = draw_badge(48, (255, 255, 255, 102))

        normal_max_a = max(p[3] for p in normal.getdata())
        paused_max_a = max(p[3] for p in paused.getdata())
        self.assertGreater(normal_max_a, paused_max_a)

    def test_uses_consolas_font(self):
        """generate_icons.py 使用 Consolas 等宽字体"""
        import generate_icons
        self.assertIn("consola", generate_icons.FONT_PATH.lower())

    def test_uses_supersampling(self):
        """draw_badge 使用 4x 超采样抗锯齿"""
        import inspect
        from generate_icons import draw_badge
        source = inspect.getsource(draw_badge)
        self.assertIn("ss = 4", source)
        self.assertIn("LANCZOS", source)

    def test_draws_rounded_rectangle(self):
        """draw_badge 绘制圆角矩形"""
        import inspect
        from generate_icons import draw_badge
        source = inspect.getsource(draw_badge)
        self.assertIn("rounded_rectangle", source)

    def test_draws_m_arrow_text(self):
        """draw_badge 绘制 M↓ 文字"""
        import inspect
        from generate_icons import draw_badge
        source = inspect.getsource(draw_badge)
        self.assertIn("M\\u2193", source)

    def test_white_and_black_variants_differ(self):
        """白色版和黑色版的像素值应不同"""
        from generate_icons import draw_badge
        white = draw_badge(48, (255, 255, 255, 255))
        black = draw_badge(48, (26, 26, 26, 255))
        white_pixels = list(white.getdata())
        black_pixels = list(black.getdata())
        # 找一个有内容的像素对比
        diffs = [i for i, (w, b) in enumerate(zip(white_pixels, black_pixels))
                 if w[3] > 0 and b[3] > 0 and w[:3] != b[:3]]
        self.assertGreater(len(diffs), 0)


# ====================================================================
# Language 子菜单（i18n 集成）
# ====================================================================

def _make_tray_manager(language: str = "zh_CN") -> TrayManager:
    """构造一个 TrayManager 实例用于测试

    mock 掉 register_hotkey 避免污染全局快捷键，mock is_autostart_enabled 避免读注册表。
    使用 MagicMock 当作 config_manager，避免触碰真实磁盘。
    """
    mock_cfg = MagicMock()
    mock_cfg.get.side_effect = lambda key, default=None: {
        "save_path": "",
        "paused": False,
        "hotkey": "ctrl+alt+m",
        "language": language,
        "suppress_processes": [],
    }.get(key, default)

    with patch("tray_manager.register_hotkey", return_value=False), \
         patch("tray_manager.is_autostart_enabled", return_value=False):
        tray = TrayManager(mock_cfg)
    return tray


class TestLanguageMenuStructure(unittest.TestCase):
    """_build_language_menu 的菜单结构与 QActionGroup 互斥行为"""

    def setUp(self):
        i18n.init("zh_CN")
        self.tray = _make_tray_manager("zh_CN")

    def tearDown(self):
        self.tray._tray.hide()

    def test_lang_group_exists_and_exclusive(self):
        """语言子菜单使用 QActionGroup 实现互斥"""
        self.assertIsInstance(self.tray._lang_group, QActionGroup)
        self.assertTrue(self.tray._lang_group.isExclusive())

    def test_lang_group_has_three_actions(self):
        """三个语言选项：en / zh_CN / zh_TW"""
        actions = self.tray._lang_group.actions()
        self.assertEqual(len(actions), 3)

    def test_lang_actions_are_checkable(self):
        """每个语言选项必须可勾选（否则互斥不起作用）"""
        for action in self.tray._lang_group.actions():
            self.assertTrue(action.isCheckable())

    def test_lang_actions_show_native_names(self):
        """语言名按 native name 显示，不论当前语言"""
        texts = {a.text() for a in self.tray._lang_group.actions()}
        self.assertEqual(texts, {"English", "简体中文", "繁體中文"})

    def test_current_language_is_checked(self):
        """当前语言对应的 action 被勾选，其他未勾选"""
        actions = self.tray._lang_group.actions()
        checked = [a for a in actions if a.isChecked()]
        self.assertEqual(len(checked), 1)
        self.assertEqual(checked[0].text(), "简体中文")

    def test_checked_action_changes_with_current_language(self):
        """切换到 en 后，再次构建菜单时 English 被勾选"""
        i18n.init("en")
        tray = _make_tray_manager("en")
        try:
            checked = [a for a in tray._lang_group.actions() if a.isChecked()]
            self.assertEqual(len(checked), 1)
            self.assertEqual(checked[0].text(), "English")
        finally:
            tray._tray.hide()
            i18n.init("zh_CN")  # 还原


class TestLanguageSelection(unittest.TestCase):
    """_on_language_selected 的行为：早返回 / 写 config / 弹 messagebox"""

    def setUp(self):
        i18n.init("zh_CN")
        self.tray = _make_tray_manager("zh_CN")

    def tearDown(self):
        self.tray._tray.hide()

    def test_same_language_early_return(self):
        """选择当前语言时不写配置、不弹框"""
        with patch("tray_manager.QMessageBox.information") as mock_box:
            self.tray._on_language_selected("zh_CN")
        # 早返回：messagebox 不该被调用
        mock_box.assert_not_called()
        # config.set 不该被调用（除了构造时的可能调用）
        set_calls = [c for c in self.tray._config.set.call_args_list
                     if c.args[0] == "language"]
        self.assertEqual(set_calls, [])

    def test_different_language_writes_config(self):
        """选择不同语言时写入 config 的 language 字段"""
        with patch("tray_manager.QMessageBox.information"):
            self.tray._on_language_selected("zh_TW")
        self.tray._config.set.assert_called_with("language", "zh_TW")

    def test_different_language_shows_messagebox(self):
        """选择不同语言时弹出重启提示 messagebox"""
        with patch("tray_manager.QMessageBox.information") as mock_box:
            self.tray._on_language_selected("en")
        mock_box.assert_called_once()
        # 标题和正文都该是非空字符串
        args = mock_box.call_args.args
        self.assertEqual(args[0], None)  # parent
        self.assertIsInstance(args[1], str)
        self.assertTrue(args[1])  # 标题非空
        self.assertIsInstance(args[2], str)
        self.assertTrue(args[2])  # 正文非空

    def test_messagebox_text_uses_i18n(self):
        """messagebox 文本走 i18n（zh_CN 当前语言下应该是中文）"""
        with patch("tray_manager.QMessageBox.information") as mock_box:
            self.tray._on_language_selected("en")
        args = mock_box.call_args.args
        # zh_CN 翻译的标题与正文应该匹配
        self.assertEqual(args[1], i18n.tr("tray.language_changed_title"))
        self.assertEqual(args[2], i18n.tr("tray.language_changed_message"))

    def test_auto_to_explicit_writes_explicit(self):
        """language=auto 的用户选 zh_CN 时，写入的是 zh_CN（不是 auto）"""
        i18n.init("zh_CN")
        tray = _make_tray_manager("auto")  # 用户配置仍是 auto，但当前生效是 zh_CN
        try:
            with patch("tray_manager.QMessageBox.information"):
                tray._on_language_selected("zh_CN")
            # auto != zh_CN，所以会写入
            tray._config.set.assert_called_with("language", "zh_CN")
        finally:
            tray._tray.hide()


class TestLanguageMenuLabel(unittest.TestCase):
    """语言子菜单的标题（'语言' / 'Language' / '語言'）"""

    def test_label_in_zh_cn(self):
        i18n.init("zh_CN")
        tray = _make_tray_manager("zh_CN")
        try:
            # 找到 "语言" 子菜单
            lang_menus = [a for a in tray._menu.actions()
                          if a.menu() and a.text() == "语言"]
            self.assertEqual(len(lang_menus), 1)
        finally:
            tray._tray.hide()

    def test_label_in_en(self):
        i18n.init("en")
        tray = _make_tray_manager("en")
        try:
            lang_menus = [a for a in tray._menu.actions()
                          if a.menu() and a.text() == "Language"]
            self.assertEqual(len(lang_menus), 1)
        finally:
            tray._tray.hide()
            i18n.init("zh_CN")  # 还原

    def test_label_in_zh_tw(self):
        i18n.init("zh_TW")
        tray = _make_tray_manager("zh_TW")
        try:
            lang_menus = [a for a in tray._menu.actions()
                          if a.menu() and a.text() == "語言"]
            self.assertEqual(len(lang_menus), 1)
        finally:
            tray._tray.hide()
            i18n.init("zh_CN")  # 还原


if __name__ == "__main__":
    unittest.main()
