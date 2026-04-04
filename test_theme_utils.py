"""theme_utils.py 共享模块测试"""

import unittest

from theme_utils import enable_acrylic, enable_mica, get_windows_build, is_dark_theme


class TestIsDarkTheme(unittest.TestCase):

    def test_returns_bool(self):
        self.assertIsInstance(is_dark_theme(), bool)


class TestGetWindowsBuild(unittest.TestCase):

    def test_returns_int(self):
        self.assertIsInstance(get_windows_build(), int)

    def test_returns_positive(self):
        self.assertGreater(get_windows_build(), 0)


class TestEnableAcrylic(unittest.TestCase):

    def test_invalid_hwnd_returns_false(self):
        """无效窗口句柄不崩溃，返回 False"""
        self.assertFalse(enable_acrylic(0, True))
        self.assertFalse(enable_acrylic(0, False))

    def test_accepts_dark_and_light(self):
        """dark 参数 True/False 都不崩溃"""
        enable_acrylic(0, True)
        enable_acrylic(0, False)


class TestEnableMica(unittest.TestCase):

    def test_invalid_hwnd_returns_false(self):
        self.assertFalse(enable_mica(0, True))
        self.assertFalse(enable_mica(0, False))


if __name__ == "__main__":
    unittest.main()
