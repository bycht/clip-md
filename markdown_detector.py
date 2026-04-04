"""Markdown 内容识别 - 对文本进行特征打分，判定是否为 Markdown"""

import re
from dataclasses import dataclass

# --- 正则表达式预编译 ---

# 标题：行首 1-6 个 # 后跟空格
RE_HEADING = re.compile(r"^#{1,6} ", re.MULTILINE)

# 代码块：行首 ``` （可带语言标识）
RE_CODE_FENCE = re.compile(r"^```", re.MULTILINE)

# 加粗：**text** 或 __text__
RE_BOLD = re.compile(r"\*\*[^*]+\*\*|__[^_]+__")

# 斜体：*text* 或 _text_（排除加粗的 ** 和 __）
RE_ITALIC = re.compile(r"(?<!\*)\*(?!\*)[^*]+(?<!\*)\*(?!\*)|(?<!_)_(?!_)[^_]+(?<!_)_(?!_)")

# 列表项：行首可选空格后 - / * / 数字. 后跟空格
RE_LIST_ITEM = re.compile(r"^[ \t]*(?:[-*]|\d+\.) ", re.MULTILINE)

# 链接：[text](url)，排除图片 ![
RE_LINK = re.compile(r"(?<!!)\[[^\]]+\]\([^)]+\)")

# 图片：![alt](url)
RE_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")

# 引用块：行首 >
RE_BLOCKQUOTE = re.compile(r"^> ", re.MULTILINE)

# 分割线：行首三个及以上 - 或 * 组成的行
RE_HR = re.compile(r"^(?:---+|\*\*\*+)[ \t]*$", re.MULTILINE)


@dataclass
class ScoreResult:
    """打分结果"""
    score: int
    is_markdown: bool
    # 各特征是否命中（用于防误触判断）
    has_heading: bool = False
    has_code_fence: bool = False
    has_bold: bool = False
    has_italic: bool = False
    has_list: bool = False
    has_link: bool = False
    has_image: bool = False
    has_blockquote: bool = False
    has_hr: bool = False


def score_markdown(text: str, threshold: int = 4) -> ScoreResult:
    """对文本进行 Markdown 特征打分

    Args:
        text: 待检测文本
        threshold: 判定为 Markdown 的分数阈值，默认 4

    Returns:
        ScoreResult 包含总分和是否为 Markdown
    """
    total = 0
    result = ScoreResult(score=0, is_markdown=False)

    # 标题 +3
    if RE_HEADING.search(text):
        total += 3
        result.has_heading = True

    # 代码块 +3（成对出现才计分）
    fence_count = len(RE_CODE_FENCE.findall(text))
    if fence_count >= 2:
        total += 3
        result.has_code_fence = True

    # 加粗 +2
    if RE_BOLD.search(text):
        total += 2
        result.has_bold = True

    # 斜体 +1（在去掉加粗标记后检测，避免 **text** 被误判为斜体）
    text_no_bold = RE_BOLD.sub("", text)
    if RE_ITALIC.search(text_no_bold):
        total += 1
        result.has_italic = True

    # 列表 +1（连续 2 行及以上才计分）
    if _has_consecutive_list_items(text):
        total += 1
        result.has_list = True

    # 链接 +2
    if RE_LINK.search(text):
        total += 2
        result.has_link = True

    # 图片 +2
    if RE_IMAGE.search(text):
        total += 2
        result.has_image = True

    # 引用块 +1
    if RE_BLOCKQUOTE.search(text):
        total += 1
        result.has_blockquote = True

    # 分割线 +1
    if RE_HR.search(text):
        total += 1
        result.has_hr = True

    # 长文本 +1
    if len(text) > 200:
        total += 1

    result.score = total
    result.is_markdown = total >= threshold
    return result


def is_code_only(result: ScoreResult) -> bool:
    """判断是否为纯代码片段（只有代码块，没有标题/列表/加粗等其他 MD 特征）"""
    if not result.has_code_fence:
        return False
    has_other = (
        result.has_heading or result.has_bold or result.has_italic
        or result.has_list or result.has_link or result.has_image
        or result.has_blockquote or result.has_hr
    )
    return not has_other


def _has_consecutive_list_items(text: str) -> bool:
    """检测是否存在连续 2 行及以上的列表项"""
    lines = text.splitlines()
    consecutive = 0
    for line in lines:
        if RE_LIST_ITEM.match(line):
            consecutive += 1
            if consecutive >= 2:
                return True
        else:
            consecutive = 0
    return False
