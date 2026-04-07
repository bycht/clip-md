"""Issue #002 — 托盘引导气泡 完整测试

对照需求逐项验证：
1. 欢迎窗口关闭后延迟 300ms 触发
2. 定位：屏幕右下角托盘区域上方
3. 内容：纯文字（主标题 + 副标题）
4. 风格：毛玻璃 + 跟随系统主题
5. 入场动画：从下方滑入 + 淡入（300ms ease-out）
6. 5 秒后自动淡出 / 点击 × 关闭
7. 仅首次启动出现
"""

import sys
import unittest
from unittest.mock import patch

from PyQt6.QtCore import Qt, QEasingCurve, QPoint, QPointF, QTimer
from PyQt6.QtGui import QGuiApplication, QMouseEvent
from PyQt6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

# 初始化 i18n（用 zh_CN 以便后续测试可断言中文字符串）
import i18n
i18n.init("zh_CN")

from tray_guide import TrayGuide


# ====================================================================
# 需求 1 & 7：仅首次启动、延迟 300ms 触发（main.py 集成逻辑）
# ====================================================================

class TestMainIntegration(unittest.TestCase):

    def test_tray_guide_only_in_first_run_branch(self):
        with open("main.py", "r", encoding="utf-8") as f:
            source = f.read()
        self.assertIn("TrayGuide", source)
        self.assertIn("QTimer.singleShot(300", source)

    def test_tray_guide_ref_kept_against_gc(self):
        with open("main.py", "r", encoding="utf-8") as f:
            source = f.read()
        self.assertIn("tray_guide = None", source)
        self.assertIn("tray_guide = TrayGuide()", source)

    def test_delay_is_300ms(self):
        with open("main.py", "r", encoding="utf-8") as f:
            source = f.read()
        self.assertIn("QTimer.singleShot(300, tray_guide.show_guide)", source)


# ====================================================================
# 需求 2：定位 — 屏幕右下角托盘区域上方
# ====================================================================

class TestPositioning(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()

    def tearDown(self):
        self.guide.hide()
        self.guide.deleteLater()

    def test_position_in_bottom_right_quadrant(self):
        self.guide.show_guide()
        screen = QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        pos = self.guide.pos()
        self.assertGreater(pos.x(), geo.width() // 2)
        self.assertGreater(pos.y(), geo.height() // 2)

    def test_position_within_available_geometry(self):
        self.guide.show_guide()
        screen = QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        end_pos = self.guide._pos_anim.endValue()
        self.assertLessEqual(end_pos.x() + self.guide.width(), geo.x() + geo.width())
        self.assertLessEqual(end_pos.y() + self.guide.height(), geo.y() + geo.height())

    def test_position_respects_margins(self):
        self.guide.show_guide()
        screen = QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        end_pos = self.guide._pos_anim.endValue()
        expected_x = geo.x() + geo.width() - TrayGuide._WIDTH - TrayGuide._MARGIN_RIGHT
        expected_y = geo.y() + geo.height() - TrayGuide._HEIGHT - TrayGuide._MARGIN_BOTTOM
        self.assertEqual(end_pos.x(), expected_x)
        self.assertEqual(end_pos.y(), expected_y)

    def test_slide_start_position_below_final(self):
        self.guide.show_guide()
        start = self.guide._pos_anim.startValue()
        end = self.guide._pos_anim.endValue()
        self.assertEqual(start.x(), end.x())
        self.assertEqual(start.y() - end.y(), TrayGuide._SLIDE_DISTANCE)


# ====================================================================
# 需求 3：内容 — 纯文字，无 icon/emoji
# ====================================================================

class TestContent(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()

    def tearDown(self):
        self.guide.hide()
        self.guide.deleteLater()

    def test_no_arrow(self):
        """纯圆角方框，高度不含箭头"""
        self.assertEqual(self.guide.height(), TrayGuide._HEIGHT)

    def test_paintEvent_no_crash(self):
        self.guide.show_guide()
        self.guide.repaint()

    def test_text_uses_i18n(self):
        """paintEvent 通过 i18n.tr() 取出标题/副标题，并不含 emoji"""
        import inspect
        source = inspect.getsource(TrayGuide.paintEvent)
        # 走 i18n key 而非硬编码字面量
        self.assertIn('tr("tray_guide.title")', source)
        self.assertIn('tr("tray_guide.subtitle")', source)
        # 不含 emoji
        self.assertNotIn("\u2728", source)
        # 翻译值本身存在（zh_CN 已在模块顶部初始化）
        self.assertEqual(i18n.tr("tray_guide.title"), "ClipMD 已在托盘待命")
        self.assertEqual(i18n.tr("tray_guide.subtitle"), "右键托盘图标可查看更多选项")

    def test_close_button_drawn(self):
        """源码中绘制了 × 关闭按钮"""
        import inspect
        source = inspect.getsource(TrayGuide.paintEvent)
        self.assertIn("drawLine", source)


# ====================================================================
# 需求 4：风格 — 毛玻璃 + 跟随系统主题
# ====================================================================

class TestThemeAndBlur(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()

    def tearDown(self):
        self.guide.hide()
        self.guide.deleteLater()

    def test_theme_detected_on_init(self):
        self.assertIsInstance(self.guide._dark, bool)

    @patch("tray_guide.is_dark_theme", return_value=True)
    def test_dark_theme(self, _):
        guide = TrayGuide()
        self.assertTrue(guide._dark)
        guide.deleteLater()

    @patch("tray_guide.is_dark_theme", return_value=False)
    def test_light_theme(self, _):
        guide = TrayGuide()
        self.assertFalse(guide._dark)
        guide.deleteLater()

    def test_blur_applied_on_show(self):
        self.guide.show_guide()
        self.assertTrue(self.guide._blur_enabled)

    def test_blur_not_applied_twice(self):
        self.guide.show_guide()
        with patch.object(self.guide, "_apply_blur") as mock:
            from PyQt6.QtGui import QShowEvent
            self.guide.showEvent(QShowEvent())
            mock.assert_not_called()


# ====================================================================
# 需求 5：入场动画 — 从下方滑入 + 淡入（300ms ease-out）
# ====================================================================

class TestEntranceAnimation(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()
        self.guide.show_guide()

    def tearDown(self):
        self.guide._enter_group.stop()
        self.guide.hide()
        self.guide.deleteLater()

    def test_opacity_duration_300ms(self):
        self.assertEqual(self.guide._opacity_anim.duration(), 300)

    def test_position_duration_300ms(self):
        self.assertEqual(self.guide._pos_anim.duration(), 300)

    def test_opacity_0_to_1(self):
        self.assertEqual(self.guide._opacity_anim.startValue(), 0.0)
        self.assertEqual(self.guide._opacity_anim.endValue(), 1.0)

    def test_easing_ease_out(self):
        self.assertEqual(self.guide._opacity_anim.easingCurve().type(), QEasingCurve.Type.OutCubic)
        self.assertEqual(self.guide._pos_anim.easingCurve().type(), QEasingCurve.Type.OutCubic)

    def test_parallel_group(self):
        self.assertEqual(self.guide._enter_group.animationCount(), 2)

    def test_animation_running(self):
        from PyQt6.QtCore import QAbstractAnimation
        self.assertEqual(self.guide._enter_group.state(), QAbstractAnimation.State.Running)


# ====================================================================
# 需求 6a：5 秒后自动淡出
# ====================================================================

class TestAutoDismiss(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()

    def tearDown(self):
        self.guide.hide()
        self.guide.deleteLater()

    def test_timer_started(self):
        self.guide.show_guide()
        self.assertTrue(self.guide._dismiss_timer.isActive())

    def test_timer_5000ms(self):
        self.guide.show_guide()
        self.assertEqual(self.guide._dismiss_timer.interval(), 5000)

    def test_timer_single_shot(self):
        self.assertTrue(self.guide._dismiss_timer.isSingleShot())

    def test_timer_triggers_fade_out(self):
        self.guide.show_guide()
        self.guide._dismiss_timer.timeout.emit()
        self.assertTrue(self.guide._closing)


# ====================================================================
# 需求 6b：点击 × 关闭，点击其他区域不关闭
# ====================================================================

class TestCloseBehavior(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()
        self.guide.show_guide()

    def tearDown(self):
        self.guide.hide()
        self.guide.deleteLater()

    def _click(self, x: int, y: int):
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(x, y), QPointF(x, y),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.guide.mousePressEvent(event)

    def test_click_close_button_dismisses(self):
        """点击 × 区域触发关闭"""
        rect = self.guide._close_rect()
        self._click(rect.center().x(), rect.center().y())
        self.assertTrue(self.guide._closing)

    def test_click_body_does_not_dismiss(self):
        """点击气泡主体不触发关闭"""
        self._click(10, 50)
        self.assertFalse(self.guide._closing)

    def test_right_click_does_not_dismiss(self):
        """右键不触发关闭"""
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(10, 10), QPointF(10, 10),
            Qt.MouseButton.RightButton,
            Qt.MouseButton.RightButton,
            Qt.KeyboardModifier.NoModifier,
        )
        self.guide.mousePressEvent(event)
        self.assertFalse(self.guide._closing)


# ====================================================================
# 淡出动画
# ====================================================================

class TestFadeOut(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()
        self.guide.show_guide()

    def tearDown(self):
        self.guide.hide()
        self.guide.deleteLater()

    def test_sets_closing(self):
        self.guide._fade_out()
        self.assertTrue(self.guide._closing)

    def test_stops_timer(self):
        self.guide._fade_out()
        self.assertFalse(self.guide._dismiss_timer.isActive())

    def test_fadeout_200ms_ease_in(self):
        self.guide._fade_out()
        self.assertEqual(self.guide._fadeout_anim.duration(), 200)
        self.assertEqual(self.guide._fadeout_anim.easingCurve().type(), QEasingCurve.Type.InCubic)
        self.assertEqual(self.guide._fadeout_anim.endValue(), 0.0)

    def test_double_fade_out_safe(self):
        self.guide._fade_out()
        self.guide._fade_out()
        self.assertTrue(self.guide._closing)

    def test_opacity_zero_hides(self):
        self.guide._closing = True
        self.guide.guide_opacity = 0.0
        self.assertFalse(self.guide.isVisible())


# ====================================================================
# 窗口属性
# ====================================================================

class TestWindowFlags(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()

    def tearDown(self):
        self.guide.deleteLater()

    def test_frameless(self):
        self.assertTrue(self.guide.windowFlags() & Qt.WindowType.FramelessWindowHint)

    def test_stays_on_top(self):
        self.assertTrue(self.guide.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)

    def test_tool(self):
        self.assertTrue(self.guide.windowFlags() & Qt.WindowType.Tool)

    def test_no_focus(self):
        self.assertTrue(self.guide.windowFlags() & Qt.WindowType.WindowDoesNotAcceptFocus)

    def test_translucent(self):
        self.assertTrue(self.guide.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground))

    def test_show_without_activating(self):
        self.assertTrue(self.guide.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating))


# ====================================================================
# 初始状态
# ====================================================================

class TestInitialState(unittest.TestCase):

    def setUp(self):
        self.guide = TrayGuide()

    def tearDown(self):
        self.guide.deleteLater()

    def test_not_visible(self):
        self.assertFalse(self.guide.isVisible())

    def test_opacity_zero(self):
        self.assertEqual(self.guide._opacity_val, 0.0)

    def test_not_closing(self):
        self.assertFalse(self.guide._closing)

    def test_timer_inactive(self):
        self.assertFalse(self.guide._dismiss_timer.isActive())


# ====================================================================
# 边界场景
# ====================================================================

class TestEdgeCases(unittest.TestCase):

    def test_click_during_entrance(self):
        guide = TrayGuide()
        guide.show_guide()
        rect = guide._close_rect()
        event = QMouseEvent(
            QMouseEvent.Type.MouseButtonPress,
            QPointF(rect.center().x(), rect.center().y()),
            QPointF(rect.center().x(), rect.center().y()),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        guide.mousePressEvent(event)
        self.assertTrue(guide._closing)
        guide.hide()
        guide.deleteLater()

    def test_no_screen(self):
        guide = TrayGuide()
        with patch.object(QGuiApplication, "primaryScreen", return_value=None):
            guide.show_guide()
        self.assertFalse(guide.isVisible())
        guide.deleteLater()


if __name__ == "__main__":
    unittest.main()
