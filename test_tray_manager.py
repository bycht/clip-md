"""tray_manager.py 测试 — Issue #007 图标美化 + 核心托盘功能"""

import sys
import struct
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from PyQt6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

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
        result = TrayManager._is_light_taskbar()
        self.assertIsInstance(result, bool)

    @patch("tray_manager.winreg")
    def test_light_theme(self, mock_winreg):
        """SystemUsesLightTheme=1 → 浅色任务栏"""
        mock_key = MagicMock()
        mock_winreg.OpenKey.return_value = mock_key
        mock_winreg.QueryValueEx.return_value = (1, None)
        mock_winreg.HKEY_CURRENT_USER = 0
        mock_winreg.KEY_READ = 0
        self.assertTrue(TrayManager._is_light_taskbar())

    @patch("tray_manager.winreg")
    def test_dark_theme(self, mock_winreg):
        """SystemUsesLightTheme=0 → 深色任务栏"""
        mock_key = MagicMock()
        mock_winreg.OpenKey.return_value = mock_key
        mock_winreg.QueryValueEx.return_value = (0, None)
        mock_winreg.HKEY_CURRENT_USER = 0
        mock_winreg.KEY_READ = 0
        self.assertFalse(TrayManager._is_light_taskbar())

    @patch("tray_manager.winreg")
    def test_registry_error_defaults_dark(self, mock_winreg):
        """注册表读取失败 → 默认深色任务栏"""
        mock_winreg.OpenKey.side_effect = OSError("not found")
        mock_winreg.HKEY_CURRENT_USER = 0
        mock_winreg.KEY_READ = 0
        self.assertFalse(TrayManager._is_light_taskbar())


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


if __name__ == "__main__":
    unittest.main()
