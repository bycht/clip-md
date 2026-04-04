"""文件名生成模块 - 纯函数，输入文本输出完整文件名字符串

调用 keyword_extractor 提取关键词，封装三级 fallback 和文件名清洗。
不依赖 file_saver，不涉及 IO 操作。
"""

import logging
import re
from datetime import datetime

from keyword_extractor import extract_keywords

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 清洗用正则
# ---------------------------------------------------------------------------

# 文件名非法字符（Windows）
RE_ILLEGAL_CHARS = re.compile(r'[\\/:*?"<>|]')

# Emoji（Unicode 补充平面）
RE_EMOJI = re.compile(
    "["
    "\U00010000-\U0010ffff"
    "\u200d"
    "\ufe0f"
    "\u2600-\u27bf"
    "]+",
    re.UNICODE,
)

# Markdown 符号（用于 fallback 提取前 10 字时去除）
RE_MD_SYMBOLS = re.compile(
    r"```[\s\S]*?```"
    r"|`[^`]*`"
    r"|!\[[^\]]*\]\([^)]*\)"
    r"|\[[^\]]*\]\([^)]*\)"
    r"|^#{1,6}\s+"
    r"|[*_~`>{}\[\]()!|]"
    r"|\-{3,}"
    r"|^\s*[-+*]\s+"
    r"|^\s*\d+\.\s+",
    re.MULTILINE,
)

# 非文件名有效字符（只保留中文、英文、数字、下划线、连字符）
RE_NON_FILENAME_CHARS = re.compile(r"[^\u4e00-\u9fff\w\-]", re.UNICODE)

# 连续下划线
RE_MULTI_UNDERSCORES = re.compile(r"_{2,}")


# ---------------------------------------------------------------------------
# 文件名清洗
# ---------------------------------------------------------------------------

def clean_filename(name: str) -> str:
    """清洗文件名

    - 移除非法字符（\\ / : * ? " < > |）
    - 移除 emoji
    - 空格替换为下划线
    - 连续下划线合并为单个
    - 总长度限制 50 字符（超出截断）
    - 截断后去掉末尾下划线
    """
    # 移除非法字符
    name = RE_ILLEGAL_CHARS.sub("", name)
    # 移除 emoji
    name = RE_EMOJI.sub("", name)
    # 空格替换为下划线（在移除符号之前，保留空格转换的下划线）
    name = name.replace(" ", "_")
    # 移除换行符和制表符
    name = name.replace("\n", "").replace("\r", "").replace("\t", "")
    # 移除其他对文件名无意义的符号（只保留中文、英文、数字、下划线、连字符）
    name = RE_NON_FILENAME_CHARS.sub("", name)
    # 连续下划线合并为单个
    name = RE_MULTI_UNDERSCORES.sub("_", name)
    # 去掉首尾下划线和连字符
    name = name.strip("_-")
    # 总长度限制 50 字符
    if len(name) > 50:
        name = name[:50]
    # 截断后去掉末尾下划线和连字符
    name = name.rstrip("_-")
    return name


# ---------------------------------------------------------------------------
# Fallback 辅助函数
# ---------------------------------------------------------------------------

def _extract_first_10_chars(text: str) -> str:
    """提取正文前 10 个字（去掉 Markdown 符号、换行、emoji）"""
    cleaned = RE_MD_SYMBOLS.sub("", text)
    cleaned = RE_EMOJI.sub("", cleaned)
    # 去掉多余空白，合并为单个空格
    cleaned = " ".join(cleaned.split())
    return cleaned[:10]


def _timestamp_filename() -> str:
    """生成时间戳文件名：20260404_143022"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _is_valid_name(name: str) -> bool:
    """校验清洗后的文件名是否有效（非空且不仅是下划线）"""
    return bool(name) and name.strip("_") != ""


# ---------------------------------------------------------------------------
# 公开接口
# ---------------------------------------------------------------------------

def generate_filename(text: str) -> str:
    """根据文本内容生成完整文件名（含 .md 后缀）

    三级 fallback：
    1. 关键词拼接：关键词1_关键词2.md
    2. 正文前 10 字.md
    3. 时间戳 20260404_143022.md

    Args:
        text: 输入文本

    Returns:
        完整文件名字符串，如 "RAG架构_BM25检索.md"
    """
    # --- 第 1 级：关键词提取 ---
    keywords = extract_keywords(text, 2)
    if keywords:
        raw_name = "_".join(keywords)
        cleaned = clean_filename(raw_name)
        if _is_valid_name(cleaned):
            return f"{cleaned}.md"

    # --- 第 2 级：正文前 10 字 ---
    first_10 = _extract_first_10_chars(text)
    cleaned = clean_filename(first_10)
    if _is_valid_name(cleaned):
        return f"{cleaned}.md"

    # --- 第 3 级：时间戳 ---
    return f"{_timestamp_filename()}.md"
