"""平台抽象层 — 封装所有操作系统差异，供其他模块统一调用

支持 Windows / macOS / Linux，其他模块不应直接调用平台专属 API。
"""

import logging
import os
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"
IS_LINUX = sys.platform.startswith("linux")

APP_NAME = "ClipMD"


# ---------------------------------------------------------------------------
# 路径
# ---------------------------------------------------------------------------

def get_config_dir() -> Path:
    """应用配置目录"""
    if IS_WINDOWS:
        base = Path(os.environ.get("APPDATA", Path.home()))
    elif IS_MACOS:
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / APP_NAME


def get_log_dir() -> Path:
    """应用日志目录"""
    if IS_WINDOWS:
        return get_config_dir()
    elif IS_MACOS:
        return Path.home() / "Library" / "Logs" / APP_NAME
    else:
        data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        return data_home / APP_NAME / "logs"


def get_default_save_dir() -> Path:
    """默认保存目录"""
    return Path.home() / "Documents" / APP_NAME


# ---------------------------------------------------------------------------
# 打开文件/文件夹
# ---------------------------------------------------------------------------

def open_file(path: str | Path) -> None:
    """用系统默认程序打开文件或文件夹"""
    path = str(path)
    try:
        if IS_WINDOWS:
            os.startfile(path)
        elif IS_MACOS:
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        logger.error("打开文件失败: %s", e)


# ---------------------------------------------------------------------------
# 单实例守护
# ---------------------------------------------------------------------------

# 全局引用，防止被垃圾回收
_single_instance_lock = None


def ensure_single_instance() -> bool:
    """检测是否为首个实例，返回 True 表示可以继续启动"""
    global _single_instance_lock

    if IS_WINDOWS:
        try:
            import ctypes
            mutex = ctypes.windll.kernel32.CreateMutexW(
                None, False, f"{APP_NAME}_SingleInstance_Mutex"
            )
            ERROR_ALREADY_EXISTS = 183
            if ctypes.windll.kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
                return False
            return True
        except Exception:
            return True
    else:
        # macOS / Linux：文件锁
        lock_path = get_config_dir() / f"{APP_NAME}.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            import fcntl
            _single_instance_lock = open(lock_path, "w")
            fcntl.flock(_single_instance_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _single_instance_lock.write(str(os.getpid()))
            _single_instance_lock.flush()
            return True
        except (IOError, OSError):
            return False
        except Exception:
            return True


# ---------------------------------------------------------------------------
# 前台窗口进程名（智能抑制用）
# ---------------------------------------------------------------------------

def get_foreground_process_name() -> str:
    """获取当前前台窗口的进程名（如 Code.exe），失败时返回空字符串"""
    if IS_WINDOWS:
        return _get_foreground_process_windows()
    elif IS_MACOS:
        return _get_foreground_process_macos()
    else:
        return ""


def _get_foreground_process_windows() -> str:
    """Windows：通过 Win32 API 获取前台窗口进程名"""
    try:
        import ctypes
        import ctypes.wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return ""
        pid = ctypes.wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == 0:
            return ""
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        handle = kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value
        )
        if not handle:
            return ""
        try:
            buf = ctypes.create_unicode_buffer(260)
            size = ctypes.wintypes.DWORD(260)
            if kernel32.QueryFullProcessImageNameW(
                handle, 0, buf, ctypes.byref(size)
            ):
                return buf.value.rsplit("\\", 1)[-1]
            return ""
        finally:
            kernel32.CloseHandle(handle)
    except Exception:
        return ""


def _get_foreground_process_macos() -> str:
    """macOS：通过 osascript 获取前台应用名"""
    try:
        result = subprocess.run(
            [
                "osascript", "-e",
                'tell application "System Events" to get name of first '
                'application process whose frontmost is true',
            ],
            capture_output=True, text=True, timeout=1,
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return ""
    except Exception:
        return ""


# ---------------------------------------------------------------------------
# 系统主题检测
# ---------------------------------------------------------------------------

def is_dark_theme() -> bool:
    """检测系统是否为深色主题"""
    if IS_WINDOWS:
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            winreg.CloseKey(key)
            return value == 0
        except Exception:
            return True
    elif IS_MACOS:
        try:
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True, text=True, timeout=1,
            )
            return result.stdout.strip().lower() == "dark"
        except Exception:
            return False
    else:
        # Linux：默认深色
        return True


def is_light_taskbar() -> bool:
    """检测任务栏/菜单栏是否为浅色主题"""
    if IS_WINDOWS:
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
                0, winreg.KEY_READ,
            )
            try:
                value, _ = winreg.QueryValueEx(key, "SystemUsesLightTheme")
                return value == 1
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False
    elif IS_MACOS:
        # macOS 菜单栏跟随系统主题
        return not is_dark_theme()
    else:
        return False


# ---------------------------------------------------------------------------
# 毛玻璃 / Mica 效果
# ---------------------------------------------------------------------------

def get_windows_build() -> int:
    """获取 Windows 构建号（非 Windows 返回 0）"""
    if not IS_WINDOWS:
        return 0
    try:
        import platform as _platform
        return int(_platform.version().split(".")[-1])
    except Exception:
        return 0


def apply_blur(hwnd: int, dark: bool) -> bool:
    """启用窗口毛玻璃效果。非 Windows 平台降级返回 False"""
    if not IS_WINDOWS:
        return False
    try:
        import ctypes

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

        gradient = 0x80000000 if dark else 0x80FFFFFF
        accent = ACCENT_POLICY()
        accent.AccentState = 4
        accent.AccentFlags = 2
        accent.GradientColor = gradient
        accent.AnimationId = 0

        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19
        data.Data = ctypes.pointer(accent)
        data.SizeOfData = ctypes.sizeof(accent)

        result = ctypes.windll.user32.SetWindowCompositionAttribute(
            hwnd, ctypes.byref(data)
        )
        return bool(result)
    except Exception:
        return False


def enable_mica(hwnd: int, dark: bool) -> bool:
    """启用 Mica 材质（仅 Win11 22000+）。非 Windows 平台降级返回 False"""
    if not IS_WINDOWS:
        return False
    try:
        import ctypes
        dwmapi = ctypes.windll.dwmapi

        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        use_dark = ctypes.c_int(1 if dark else 0)
        dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(use_dark), ctypes.sizeof(use_dark),
        )

        DWMWA_SYSTEMBACKDROP_TYPE = 38
        backdrop_type = ctypes.c_int(2)
        result = dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_SYSTEMBACKDROP_TYPE,
            ctypes.byref(backdrop_type), ctypes.sizeof(backdrop_type),
        )
        return result == 0
    except Exception:
        return False


# ---------------------------------------------------------------------------
# 全局快捷键
# ---------------------------------------------------------------------------

_hotkey_registered = False


def register_hotkey(combo: str, callback) -> bool:
    """注册全局快捷键。失败时（如 macOS 无权限）返回 False，不崩溃"""
    global _hotkey_registered
    try:
        import keyboard as _kb
        _kb.add_hotkey(combo, callback, suppress=False)
        _hotkey_registered = True
        logger.info("全局快捷键已注册: %s", combo)
        return True
    except ImportError:
        logger.warning("keyboard 库不可用，全局快捷键已禁用")
        return False
    except Exception as e:
        logger.warning("全局快捷键注册失败: %s", e)
        return False


def unregister_hotkeys() -> None:
    """注销所有全局快捷键"""
    global _hotkey_registered
    if not _hotkey_registered:
        return
    try:
        import keyboard as _kb
        _kb.unhook_all_hotkeys()
        _hotkey_registered = False
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 开机自启
# ---------------------------------------------------------------------------

def is_autostart_enabled() -> bool:
    """检查是否已设置开机自启"""
    if IS_WINDOWS:
        return _is_autostart_windows()
    elif IS_MACOS:
        return _get_launchagent_path().exists()
    else:
        return _get_linux_autostart_path().exists()


def set_autostart() -> None:
    """启用开机自启"""
    if IS_WINDOWS:
        _set_autostart_windows()
    elif IS_MACOS:
        _set_autostart_macos()
    else:
        _set_autostart_linux()
    logger.info("已启用开机自启")


def remove_autostart() -> None:
    """禁用开机自启"""
    if IS_WINDOWS:
        _remove_autostart_windows()
    elif IS_MACOS:
        path = _get_launchagent_path()
        if path.exists():
            path.unlink()
    else:
        path = _get_linux_autostart_path()
        if path.exists():
            path.unlink()
    logger.info("已禁用开机自启")


def _get_app_command() -> str:
    """获取应用启动命令"""
    exe_path = sys.executable
    if getattr(sys, "frozen", False):
        return f'"{exe_path}"'
    else:
        script = Path(__file__).parent / "main.py"
        return f'"{exe_path}" "{script}"'


# --- Windows 注册表 ---

def _is_autostart_windows() -> bool:
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_READ,
        )
        try:
            winreg.QueryValueEx(key, APP_NAME)
            return True
        except FileNotFoundError:
            return False
        finally:
            winreg.CloseKey(key)
    except Exception:
        return False


def _set_autostart_windows() -> None:
    try:
        import winreg
        cmd = _get_app_command()
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE,
        )
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
        winreg.CloseKey(key)
    except Exception as e:
        logger.error("设置开机自启失败: %s", e)


def _remove_autostart_windows() -> None:
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE,
        )
        winreg.DeleteValue(key, APP_NAME)
        winreg.CloseKey(key)
    except FileNotFoundError:
        pass
    except Exception as e:
        logger.error("移除开机自启失败: %s", e)


# --- macOS LaunchAgent ---

def _get_launchagent_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"com.{APP_NAME.lower()}.plist"


def _set_autostart_macos() -> None:
    plist_path = _get_launchagent_path()
    plist_path.parent.mkdir(parents=True, exist_ok=True)

    if getattr(sys, "frozen", False):
        program_args = f"    <string>{sys.executable}</string>"
    else:
        script = Path(__file__).parent / "main.py"
        program_args = (
            f"    <string>{sys.executable}</string>\n"
            f"    <string>{script}</string>"
        )

    plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.{APP_NAME.lower()}</string>
  <key>ProgramArguments</key>
  <array>
{program_args}
  </array>
  <key>RunAtLoad</key>
  <true/>
</dict>
</plist>
"""
    plist_path.write_text(plist_content, encoding="utf-8")


# --- Linux .desktop ---

def _get_linux_autostart_path() -> Path:
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return config_home / "autostart" / f"{APP_NAME.lower()}.desktop"


def _set_autostart_linux() -> None:
    desktop_path = _get_linux_autostart_path()
    desktop_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = _get_app_command()
    desktop_content = f"""[Desktop Entry]
Type=Application
Name={APP_NAME}
Exec={cmd}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
"""
    desktop_path.write_text(desktop_content, encoding="utf-8")


# ---------------------------------------------------------------------------
# 托盘图标路径
# ---------------------------------------------------------------------------

def get_tray_icon_ext() -> str:
    """托盘图标文件扩展名"""
    return ".ico" if IS_WINDOWS else ".png"
