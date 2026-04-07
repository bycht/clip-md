"""welcome_dialog.py 测试 — 覆盖毛玻璃、拖动、样式表、paintEvent"""

import sys
import unittest
from unittest.mock import patch, MagicMock

from PyQt6.QtCore import QPoint, QPointF, Qt
from PyQt6.QtGui import QColor, QMouseEvent
from PyQt6.QtWidgets import QApplication, QFrame, QPushButton

app = QApplication.instance() or QApplication(sys.argv)

# 初始化 i18n（用 zh_CN 以便后续测试可断言中文字符串）
import i18n
i18n.init("zh_CN")

from welcome_dialog import WelcomeDialog, _DARK_STYLE, _LIGHT_STYLE


def _make_config_mock():
    m = MagicMock()
    m.get.return_value = None
    return m


# ====================================================================
# 窗口属性
# ====================================================================

class TestWindowProperties(unittest.TestCase):

    def setUp(self):
        self.dlg = WelcomeDialog(_make_config_mock())

    def tearDown(self):
        self.dlg.close()
        self.dlg.deleteLater()

    def test_frameless(self):
        self.assertTrue(self.dlg.windowFlags() & Qt.WindowType.FramelessWindowHint)

    def test_translucent_background(self):
        self.assertTrue(self.dlg.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground))

    def test_fixed_size(self):
        self.assertEqual(self.dlg.width(), 400)
        self.assertEqual(self.dlg.height(), 200)


# ====================================================================
# 主题跟随
# ====================================================================

class TestTheme(unittest.TestCase):

    @patch("welcome_dialog.is_dark_theme", return_value=True)
    def test_dark_theme_applied(self, _):
        dlg = WelcomeDialog(_make_config_mock())
        self.assertTrue(dlg._dark)
        self.assertIn("background: transparent", dlg.styleSheet())
        dlg.close()
        dlg.deleteLater()

    @patch("welcome_dialog.is_dark_theme", return_value=False)
    def test_light_theme_applied(self, _):
        dlg = WelcomeDialog(_make_config_mock())
        self.assertFalse(dlg._dark)
        self.assertIn("background: transparent", dlg.styleSheet())
        dlg.close()
        dlg.deleteLater()


# ====================================================================
# 样式表：子控件透明背景
# ====================================================================

class TestStylesheet(unittest.TestCase):

    def test_dark_style_has_transparent_wildcard(self):
        """深色样式表包含 * { background: transparent; } 防止容器渲染伪影"""
        self.assertIn("* {", _DARK_STYLE)
        self.assertIn("background: transparent", _DARK_STYLE)

    def test_light_style_has_transparent_wildcard(self):
        self.assertIn("* {", _LIGHT_STYLE)
        self.assertIn("background: transparent", _LIGHT_STYLE)

    def test_button_background_still_defined(self):
        """QPushButton 的背景样式不被通配符覆盖（更高优先级）"""
        self.assertIn("QPushButton", _DARK_STYLE)
        self.assertIn("background-color:", _DARK_STYLE)
        self.assertIn("QPushButton", _LIGHT_STYLE)
        self.assertIn("background-color:", _LIGHT_STYLE)


# ====================================================================
# 毛玻璃（Acrylic）逻辑
# ====================================================================

class TestBlur(unittest.TestCase):

    def setUp(self):
        self.dlg = WelcomeDialog(_make_config_mock())

    def tearDown(self):
        self.dlg.close()
        self.dlg.deleteLater()

    def test_initial_blur_not_active(self):
        self.assertFalse(self.dlg._blur_active)
        self.assertFalse(self.dlg._blur_enabled)

    def test_apply_blur_skips_mica(self):
        """_apply_blur 不调用 enable_mica，只用 enable_acrylic"""
        import inspect
        source = inspect.getsource(WelcomeDialog._apply_blur)
        self.assertNotIn("enable_mica", source)
        self.assertIn("enable_acrylic", source)

    def test_blur_active_set_on_success(self):
        """enable_acrylic 成功时 _blur_active 为 True"""
        with patch("welcome_dialog.enable_acrylic", return_value=True):
            self.dlg._apply_blur()
            self.assertTrue(self.dlg._blur_active)

    def test_blur_active_false_on_failure(self):
        """enable_acrylic 失败时 _blur_active 保持 False"""
        with patch("welcome_dialog.enable_acrylic", return_value=False):
            self.dlg._apply_blur()
            self.assertFalse(self.dlg._blur_active)


# ====================================================================
# paintEvent：毛玻璃 vs fallback
# ====================================================================

class TestPaintEvent(unittest.TestCase):

    def setUp(self):
        self.dlg = WelcomeDialog(_make_config_mock())

    def tearDown(self):
        self.dlg.close()
        self.dlg.deleteLater()

    def test_paint_no_crash(self):
        """paintEvent 不崩溃"""
        self.dlg.repaint()

    def test_paint_blur_active_uses_minimal_alpha(self):
        """毛玻璃生效时 paintEvent 用 alpha=1（不遮挡 Acrylic）"""
        import inspect
        source = inspect.getsource(WelcomeDialog.paintEvent)
        self.assertIn("QColor(0, 0, 0, 1)", source)

    def test_paint_fallback_uses_opaque(self):
        """毛玻璃失败时 paintEvent 用不透明背景"""
        import inspect
        source = inspect.getsource(WelcomeDialog.paintEvent)
        self.assertIn("_DARK_FALLBACK_BG", source)
        self.assertIn("_LIGHT_FALLBACK_BG", source)


# ====================================================================
# 拖动支持
# ====================================================================

class TestDrag(unittest.TestCase):

    def setUp(self):
        self.dlg = WelcomeDialog(_make_config_mock())
        self.dlg.move(100, 100)

    def tearDown(self):
        self.dlg.close()
        self.dlg.deleteLater()

    def test_initial_drag_pos_is_none(self):
        self.assertIsNone(self.dlg._drag_pos)

    def test_mouse_press_sets_drag_pos(self):
        """左键按下记录拖动起点"""
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(50, 50),
            self.dlg.mapToGlobal(QPoint(50, 50)).toPointF(),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.dlg.mousePressEvent(event)
        self.assertIsNotNone(self.dlg._drag_pos)

    def test_mouse_release_clears_drag_pos(self):
        """鼠标释放清除拖动状态"""
        self.dlg._drag_pos = QPoint(50, 50)
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonRelease,
            QPointF(60, 60),
            QPointF(160, 160),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.dlg.mouseReleaseEvent(event)
        self.assertIsNone(self.dlg._drag_pos)

    def test_right_click_does_not_set_drag(self):
        """右键不触发拖动"""
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(50, 50),
            QPointF(150, 150),
            Qt.MouseButton.RightButton,
            Qt.MouseButton.RightButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.dlg.mousePressEvent(event)
        self.assertIsNone(self.dlg._drag_pos)

    def test_drag_moves_window(self):
        """拖动实际改变窗口位置"""
        original_pos = self.dlg.pos()
        # 模拟按下
        press_global = self.dlg.mapToGlobal(QPoint(50, 50))
        press_event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(50, 50),
            press_global.toPointF(),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.dlg.mousePressEvent(press_event)

        # 模拟拖动（全局坐标偏移 30, 20）
        new_global = QPointF(press_global.x() + 30, press_global.y() + 20)
        move_event = QMouseEvent(
            QMouseEvent.Type.MouseMove,
            QPointF(80, 70),
            new_global,
            Qt.MouseButton.NoButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.dlg.mouseMoveEvent(move_event)

        new_pos = self.dlg.pos()
        self.assertNotEqual(original_pos, new_pos)


# ====================================================================
# UI 内容
# ====================================================================

class TestUIContent(unittest.TestCase):

    def setUp(self):
        self.dlg = WelcomeDialog(_make_config_mock())

    def tearDown(self):
        self.dlg.close()
        self.dlg.deleteLater()

    def test_has_two_buttons(self):
        """窗口包含两个按钮"""
        buttons = self.dlg.findChildren(QPushButton)
        self.assertEqual(len(buttons), 2)

    def test_button_texts(self):
        buttons = self.dlg.findChildren(QPushButton)
        texts = {b.text() for b in buttons}
        # i18n 已在模块顶部初始化为 zh_CN，断言对应的翻译值
        self.assertIn(i18n.tr("welcome.btn_default"), texts)
        self.assertIn(i18n.tr("welcome.btn_choose"), texts)

    def test_primary_button_has_object_name(self):
        buttons = self.dlg.findChildren(QPushButton)
        primary = [b for b in buttons if b.objectName() == "primary"]
        self.assertEqual(len(primary), 1)
        self.assertEqual(primary[0].text(), i18n.tr("welcome.btn_choose"))

    def test_no_extra_frames(self):
        """不应有多余的 QFrame（防止按钮间伪影）"""
        frames = self.dlg.findChildren(QFrame)
        # QLabel 继承 QFrame，只检查纯 QFrame 实例
        pure_frames = [f for f in frames if type(f) is QFrame]
        self.assertEqual(len(pure_frames), 0)


# ====================================================================
# 首次引导中断恢复
# ====================================================================

class TestInterruptRecovery(unittest.TestCase):

    def test_reject_does_not_write_config(self):
        """用户关闭/取消窗口不写入配置"""
        mock_cfg = _make_config_mock()
        dlg = WelcomeDialog(mock_cfg)
        dlg.reject()
        mock_cfg.save.assert_not_called()
        dlg.deleteLater()

    def test_accept_writes_config(self):
        """用户点击按钮后写入配置"""
        mock_cfg = _make_config_mock()
        dlg = WelcomeDialog(mock_cfg)
        dlg._accept_path("/tmp/test")
        mock_cfg.save.assert_called_once()
        dlg.deleteLater()


if __name__ == "__main__":
    unittest.main()
