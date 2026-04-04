"""bubble_widget.py 测试 — Issue #005 缩小气泡 + 核心交互行为"""

import sys
import unittest
from unittest.mock import patch, MagicMock

from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QMouseEvent
from PyQt6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

from bubble_widget import BubbleWidget, _State
from signal_bus import get_signal_bus


# ====================================================================
# Issue #005：尺寸常量验证
# ====================================================================

class TestSizeConstants(unittest.TestCase):
    """验证缩小后的尺寸常量"""

    def test_visual_24(self):
        self.assertEqual(BubbleWidget._BASE_VISUAL, 24)

    def test_hotzone_34(self):
        self.assertEqual(BubbleWidget._BASE_HOTZONE, 34)

    def test_hotzone_larger_than_visual(self):
        """热区必须大于视觉区域"""
        self.assertGreater(BubbleWidget._BASE_HOTZONE, BubbleWidget._BASE_VISUAL)

    def test_margin_per_side(self):
        """每侧间距 = (hotzone - visual) / 2 = 5px"""
        margin = (BubbleWidget._BASE_HOTZONE - BubbleWidget._BASE_VISUAL) // 2
        self.assertEqual(margin, 5)


# ====================================================================
# 窗口属性
# ====================================================================

class TestWindowFlags(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()

    def tearDown(self):
        self.b.hide()
        self.b.deleteLater()

    def test_frameless(self):
        self.assertTrue(self.b.windowFlags() & Qt.WindowType.FramelessWindowHint)

    def test_stays_on_top(self):
        self.assertTrue(self.b.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)

    def test_tool(self):
        self.assertTrue(self.b.windowFlags() & Qt.WindowType.Tool)

    def test_no_focus(self):
        self.assertTrue(self.b.windowFlags() & Qt.WindowType.WindowDoesNotAcceptFocus)

    def test_translucent(self):
        self.assertTrue(self.b.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground))

    def test_show_without_activating(self):
        self.assertTrue(self.b.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating))


# ====================================================================
# 初始状态
# ====================================================================

class TestInitialState(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()

    def tearDown(self):
        self.b.deleteLater()

    def test_state_idle(self):
        self.assertEqual(self.b._state, _State.IDLE)

    def test_not_visible(self):
        self.assertFalse(self.b.isVisible())

    def test_opacity_zero(self):
        self.assertEqual(self.b._opacity, 0.0)

    def test_dpr_default(self):
        self.assertEqual(self.b._dpr, 1.0)


# ====================================================================
# DPI 缩放逻辑
# ====================================================================

class TestDPIScaling(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()

    def tearDown(self):
        self.b.deleteLater()

    def test_scaled_at_1x(self):
        self.b._dpr = 1.0
        self.assertEqual(self.b._scaled(24), 24)

    def test_scaled_at_1_5x(self):
        self.b._dpr = 1.5
        self.assertEqual(self.b._scaled(24), 36)

    def test_scaled_at_2x(self):
        self.b._dpr = 2.0
        self.assertEqual(self.b._scaled(24), 48)

    def test_size_hint_uses_hotzone(self):
        self.b._dpr = 1.0
        hint = self.b.sizeHint()
        self.assertEqual(hint.width(), 34)
        self.assertEqual(hint.height(), 34)


# ====================================================================
# paintEvent 绘制验证
# ====================================================================

class TestPaintEvent(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()
        self.b._dpr = 1.0

    def tearDown(self):
        self.b.hide()
        self.b.deleteLater()

    def test_paint_idle_no_crash(self):
        self.b._state = _State.IDLE
        self.b.setFixedSize(34, 34)
        self.b.show()
        self.b.repaint()

    def test_paint_success_no_crash(self):
        self.b._state = _State.SUCCESS
        self.b.setFixedSize(34, 34)
        self.b.show()
        self.b.repaint()

    def test_paint_failed_no_crash(self):
        self.b._state = _State.FAILED
        self.b.setFixedSize(34, 34)
        self.b.show()
        self.b.repaint()

    def test_margin_calculation(self):
        """margin = (hotzone - visual) / 2 保证图标居中"""
        hotzone = self.b._scaled(self.b._BASE_HOTZONE)
        visual = self.b._scaled(self.b._BASE_VISUAL)
        margin = (hotzone - visual) // 2
        self.assertEqual(margin, 5)
        # visual + 2*margin 应 <= hotzone
        self.assertLessEqual(visual + 2 * margin, hotzone)


# ====================================================================
# 阴影参数
# ====================================================================

class TestShadow(unittest.TestCase):

    def test_shadow_layers_count(self):
        """阴影层数为 2（等比缩小后）"""
        import inspect
        source = inspect.getsource(BubbleWidget.paintEvent)
        # 检查 shadow_layers 定义中有 2 个元组
        self.assertIn("(2, QColor(0, 0, 0, 12))", source)
        self.assertIn("(1, QColor(0, 0, 0, 25))", source)

    def test_shadow_y_offset_scaled_1(self):
        """阴影 y 偏移为 _scaled(1)"""
        import inspect
        source = inspect.getsource(BubbleWidget.paintEvent)
        self.assertIn("self._scaled(1)", source)

    def test_corner_radius_6(self):
        """圆角半径为 _scaled(6)"""
        import inspect
        source = inspect.getsource(BubbleWidget.paintEvent)
        self.assertIn("self._scaled(6)", source)


# ====================================================================
# 字体尺寸
# ====================================================================

class TestFontSizes(unittest.TestCase):

    def test_idle_font_10(self):
        import inspect
        source = inspect.getsource(BubbleWidget.paintEvent)
        # M↓ 字号
        self.assertIn("self._scaled(10)", source)

    def test_success_font_14(self):
        import inspect
        source = inspect.getsource(BubbleWidget.paintEvent)
        # ✓ 字号
        self.assertIn("self._scaled(14)", source)

    def test_failed_font_12(self):
        import inspect
        source = inspect.getsource(BubbleWidget.paintEvent)
        # ⚠ 字号
        self.assertIn("self._scaled(12)", source)


# ====================================================================
# 气泡弹出（content_detected 信号）
# ====================================================================

class TestContentDetected(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()
        self.bus = get_signal_bus()

    def tearDown(self):
        self.b._close_immediately()
        self.b.deleteLater()

    def test_show_on_signal(self):
        self.bus.content_detected.emit("test")
        self.assertTrue(self.b.isVisible())

    def test_state_is_idle(self):
        self.bus.content_detected.emit("test")
        self.assertEqual(self.b._state, _State.IDLE)

    def test_timeout_timer_started(self):
        self.bus.content_detected.emit("test")
        self.assertTrue(self.b._timeout_timer.isActive())
        self.assertEqual(self.b._timeout_timer.interval(), 3000)

    def test_old_bubble_closed_on_new(self):
        """新内容到来时关闭旧气泡"""
        self.bus.content_detected.emit("first")
        self.assertTrue(self.b.isVisible())
        self.bus.content_detected.emit("second")
        # 仍可见（新气泡替代旧气泡）
        self.assertTrue(self.b.isVisible())
        self.assertEqual(self.b._text, "second")

    def test_size_set_to_hotzone(self):
        self.bus.content_detected.emit("test")
        expected = self.b._scaled(self.b._BASE_HOTZONE)
        self.assertEqual(self.b.width(), expected)
        self.assertEqual(self.b.height(), expected)


# ====================================================================
# 点击交互
# ====================================================================

class TestClickBehavior(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()
        self.bus = get_signal_bus()
        self.bus.content_detected.emit("test click")

    def tearDown(self):
        self.b._close_immediately()
        self.b.deleteLater()

    def _click(self, button=Qt.MouseButton.LeftButton):
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(17, 17), QPointF(17, 17),
            button, button,
            Qt.KeyboardModifier.NoModifier,
        )
        self.b.mousePressEvent(event)

    def test_left_click_switches_to_success(self):
        self._click()
        self.assertEqual(self.b._state, _State.SUCCESS)

    def test_left_click_emits_save_requested(self):
        signals = []
        self.bus.save_requested.connect(lambda t: signals.append(t))
        self._click()
        self.assertEqual(signals, ["test click"])

    def test_left_click_stops_timeout(self):
        self._click()
        self.assertFalse(self.b._timeout_timer.isActive())

    def test_right_click_closes(self):
        self._click(Qt.MouseButton.RightButton)
        self.assertEqual(self.b._state, _State.CLOSING)

    def test_success_click_opens_file(self):
        """成功状态 + 有文件路径 → 再次点击打开文件"""
        self._click()  # → SUCCESS
        self.b._saved_path = "/tmp/test.md"
        with patch("bubble_widget.os.startfile") as mock_open:
            self._click()
            mock_open.assert_called_once_with("/tmp/test.md")


# ====================================================================
# 悬停暂停
# ====================================================================

class TestHover(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()
        get_signal_bus().content_detected.emit("hover test")

    def tearDown(self):
        self.b._close_immediately()
        self.b.deleteLater()

    def test_enter_pauses_timer(self):
        self.b.enterEvent(None)
        self.assertTrue(self.b._hovered)
        self.assertFalse(self.b._timeout_timer.isActive())

    def test_leave_resumes_timer(self):
        self.b.enterEvent(None)
        self.b.leaveEvent(None)
        self.assertFalse(self.b._hovered)
        self.assertTrue(self.b._timeout_timer.isActive())


# ====================================================================
# 保存回调
# ====================================================================

class TestSaveCallbacks(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()
        self.bus = get_signal_bus()
        self.bus.content_detected.emit("callback test")

    def tearDown(self):
        self.b._close_immediately()
        self.b.deleteLater()

    def test_save_completed_records_path(self):
        self.b._state = _State.SUCCESS
        self.b._on_save_completed("/tmp/saved.md")
        self.assertEqual(self.b._saved_path, "/tmp/saved.md")

    def test_save_failed_switches_to_failed(self):
        self.b._state = _State.SUCCESS
        self.b._on_save_failed("disk full")
        self.assertEqual(self.b._state, _State.FAILED)

    def test_save_failed_stops_timers(self):
        self.b._state = _State.SUCCESS
        self.b._on_save_failed("error")
        self.assertFalse(self.b._timeout_timer.isActive())
        self.assertFalse(self.b._success_timer.isActive())


# ====================================================================
# 淡出 / 关闭
# ====================================================================

class TestFadeAndClose(unittest.TestCase):

    def setUp(self):
        self.b = BubbleWidget()
        get_signal_bus().content_detected.emit("fade test")

    def tearDown(self):
        self.b.hide()
        self.b.deleteLater()

    def test_fade_out_sets_closing(self):
        self.b._fade_out()
        self.assertEqual(self.b._state, _State.CLOSING)

    def test_close_immediately_hides(self):
        self.b._close_immediately()
        self.assertFalse(self.b.isVisible())
        self.assertEqual(self.b._state, _State.CLOSING)

    def test_opacity_zero_hides(self):
        self.b._state = _State.CLOSING
        self.b.opacity_value = 0.0
        self.assertFalse(self.b.isVisible())

    def test_double_fade_out_safe(self):
        self.b._fade_out()
        self.b._fade_out()  # 第二次被 CLOSING 状态拦截


if __name__ == "__main__":
    unittest.main()
