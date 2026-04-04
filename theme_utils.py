"""主题检测与毛玻璃效果工具函数 — 供所有 UI 模块共享

跨平台：实际实现委托给 platform_utils，本模块保持原有接口不变。
"""

from platform_utils import (
    apply_blur as enable_acrylic,
    enable_mica,
    get_windows_build,
    is_dark_theme,
)

__all__ = ["is_dark_theme", "get_windows_build", "enable_acrylic", "enable_mica"]
