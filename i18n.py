"""i18n - 极简翻译模块，零依赖

工作方式：
- main.py 启动时调用 init() 加载用户语言（或自动检测系统 locale）
- 其他模块导入 tr() 函数，使用 dotted key 取翻译字符串
- 缺 key 时回退到英文（FALLBACK_LANGUAGE），仍缺则返回 key 本身（开发期 fail-loud）

语言文件位于 translations/<lang>.json，开发时为项目根目录，
打包后由 PyInstaller 解包到 sys._MEIPASS。
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 支持的语言（顺序即菜单显示顺序）
# 第二项是该语言的 native name，无论当前语言是什么都按 native name 展示
# ---------------------------------------------------------------------------
SUPPORTED_LANGUAGES: list[tuple[str, str]] = [
    ("en", "English"),
    ("zh_CN", "简体中文"),
    ("zh_TW", "繁體中文"),
]

# 缺 key 时的兜底语言（必须保证 en.json 存在所有 key）
FALLBACK_LANGUAGE = "en"

# 已加载的翻译字典，key=语言代码，value=嵌套字典
_translations: dict[str, dict] = {}
_current_lang: str = FALLBACK_LANGUAGE


def _get_translations_dir() -> Path:
    """翻译文件目录：开发期为项目根，打包后为 _MEIPASS/translations"""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / "translations"


def _load_language(lang: str) -> dict:
    """加载某语言的 JSON 文件，失败时返回空字典并记录"""
    if lang in _translations:
        return _translations[lang]
    path = _get_translations_dir() / f"{lang}.json"
    try:
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)
        _translations[lang] = data
        logger.info("语言文件已加载: %s", path)
        return data
    except FileNotFoundError:
        logger.error("语言文件不存在: %s", path)
    except json.JSONDecodeError as e:
        logger.error("语言文件 JSON 解析失败 %s: %s", path, e)
    except OSError as e:
        logger.error("语言文件读取失败 %s: %s", path, e)
    _translations[lang] = {}
    return {}


def detect_system_language() -> str:
    """根据系统 locale 检测语言。返回 SUPPORTED_LANGUAGES 中的代码"""
    try:
        from PyQt6.QtCore import QLocale
        locale_name = QLocale.system().name()  # 例如 "zh_CN" / "en_US" / "zh_TW"
    except Exception as e:
        logger.warning("系统语言检测失败: %s", e)
        return FALLBACK_LANGUAGE

    supported_codes = {code for code, _ in SUPPORTED_LANGUAGES}

    # 1. 精确匹配
    if locale_name in supported_codes:
        return locale_name

    # 2. 中文按地区细分
    parts = locale_name.split("_")
    prefix = parts[0].lower() if parts else ""
    if prefix == "zh":
        country = parts[1].upper() if len(parts) > 1 else ""
        if country in {"TW", "HK", "MO"}:
            return "zh_TW"
        return "zh_CN"

    # 3. 英文前缀
    if prefix == "en":
        return "en"

    # 4. 其他全部回退到英文
    return FALLBACK_LANGUAGE


def init(lang: str | None = None) -> None:
    """初始化 i18n 系统

    Args:
        lang: 语言代码或 "auto"。"auto" 或 None 时自动检测系统语言。
              不支持的语言代码会回退到英文。
    """
    global _current_lang
    if not lang or lang == "auto":
        lang = detect_system_language()

    supported_codes = {code for code, _ in SUPPORTED_LANGUAGES}
    if lang not in supported_codes:
        logger.warning("不支持的语言 %s，回退到 %s", lang, FALLBACK_LANGUAGE)
        lang = FALLBACK_LANGUAGE

    _current_lang = lang
    _load_language(lang)
    if lang != FALLBACK_LANGUAGE:
        _load_language(FALLBACK_LANGUAGE)
    logger.info("i18n 已初始化，当前语言: %s", lang)


def get_current_language() -> str:
    """返回当前生效的语言代码"""
    return _current_lang


def _resolve(data: dict, dotted_key: str) -> Any:
    """按 dotted key 在嵌套字典中取值，缺则返回 None"""
    parts = dotted_key.split(".")
    cur: Any = data
    for part in parts:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
        if cur is None:
            return None
    return cur


def tr(key: str, **kwargs: Any) -> str:
    """翻译函数：按 key 返回当前语言的字符串

    Args:
        key: 点号分隔的 key（如 "tray.menu_exit"）
        **kwargs: 用于 str.format 占位符替换（如 tr("tray.tooltip", count=3)）

    Returns:
        翻译后的字符串。缺 key 时回退到英文，仍缺则返回 key 本身（带 [tr]: 前缀以便发现）。
    """
    # 主语言查找
    value = _resolve(_translations.get(_current_lang, {}), key)
    # 回退到英文
    if value is None and _current_lang != FALLBACK_LANGUAGE:
        value = _resolve(_translations.get(FALLBACK_LANGUAGE, {}), key)
    # 仍缺：返回带前缀的 key（开发期立即可见）
    if value is None:
        logger.warning("缺翻译 key: %s (lang=%s)", key, _current_lang)
        return f"[tr:{key}]"
    if not isinstance(value, str):
        logger.warning("翻译 key 类型错误（非 string）: %s", key)
        return f"[tr:{key}]"
    if kwargs:
        try:
            return value.format(**kwargs)
        except (KeyError, IndexError, ValueError) as e:
            logger.warning("翻译 format 失败 %s: %s", key, e)
            return value
    return value
