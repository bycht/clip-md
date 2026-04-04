"""主题检测与毛玻璃效果工具函数 — 供所有 UI 模块共享"""

import ctypes
import platform
import winreg


def is_dark_theme() -> bool:
    """检测 Windows 系统是否为深色主题"""
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return value == 0
    except Exception:
        return True


def get_windows_build() -> int:
    """获取 Windows 构建号"""
    try:
        return int(platform.version().split(".")[-1])
    except Exception:
        return 0


def enable_acrylic(hwnd: int, dark: bool) -> bool:
    """通过 SetWindowCompositionAttribute 启用 Acrylic Blur（Win10 1803+）"""
    try:
        class ACCENT_POLICY(ctypes.Structure):
            _fields_ = [
                ("AccentState", ctypes.c_int),
                ("AccentFlags", ctypes.c_int),
                ("GradientColor", ctypes.c_uint),
                ("AnimationId", ctypes.c_int),
            ]

        class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
            _fields_ = [
                ("Attribute", ctypes.c_int),
                ("Data", ctypes.POINTER(ACCENT_POLICY)),
                ("SizeOfData", ctypes.c_size_t),
            ]

        # GradientColor: ABGR 格式，纯白/纯黑 + 适中透明度
        if dark:
            gradient = 0x80000000  # rgba(0,0,0,0.50) 纯黑半透明
        else:
            gradient = 0x80FFFFFF  # rgba(255,255,255,0.50) 纯白半透明

        accent = ACCENT_POLICY()
        accent.AccentState = 4  # ACCENT_ENABLE_ACRYLICBLURBEHIND
        accent.AccentFlags = 2  # ACCENT_FLAG_DRAW_ALL_BORDERS
        accent.GradientColor = gradient
        accent.AnimationId = 0

        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19  # WCA_ACCENT_POLICY
        data.Data = ctypes.pointer(accent)
        data.SizeOfData = ctypes.sizeof(accent)

        result = ctypes.windll.user32.SetWindowCompositionAttribute(
            hwnd, ctypes.byref(data)
        )
        return bool(result)
    except Exception:
        return False


def enable_mica(hwnd: int, dark: bool) -> bool:
    """通过 DwmSetWindowAttribute 启用 Mica 材质（Win11 22000+）"""
    try:
        dwmapi = ctypes.windll.dwmapi

        # 设置深色/浅色模式
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        use_dark = ctypes.c_int(1 if dark else 0)
        dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(use_dark), ctypes.sizeof(use_dark),
        )

        # 启用 Mica 背景
        DWMWA_SYSTEMBACKDROP_TYPE = 38
        backdrop_type = ctypes.c_int(2)  # DWMSBT_MAINWINDOW (Mica)
        result = dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_SYSTEMBACKDROP_TYPE,
            ctypes.byref(backdrop_type), ctypes.sizeof(backdrop_type),
        )
        return result == 0
    except Exception:
        return False
