"""关键词提取模块 - 纯函数，输入文本输出关键词列表

使用 jieba 中文分词 + 空格英文分词，去噪去停用词后按词频返回关键词。
jieba 作为内部实现细节被封装，外部只看到 extract_keywords() 和 warmup() 两个接口。
"""

import logging
import re
from collections import Counter

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 去噪用正则
# ---------------------------------------------------------------------------

# Markdown 符号：#、**、```、- 、> 、[]()、![]() 等
RE_MD_SYMBOLS = re.compile(
    r"```[\s\S]*?```"    # 代码块整体移除
    r"|`[^`]*`"          # 行内代码
    r"|!\[[^\]]*\]\([^)]*\)"  # 图片 ![]()
    r"|\[[^\]]*\]\([^)]*\)"   # 链接 []()
    r"|^#{1,6}\s+"       # 标题标记
    r"|[*_~`>{}\[\]()!|]"     # 剩余单个 Markdown 符号
    r"|\-{3,}"           # 水平线 ---
    r"|^\s*[-+*]\s+"     # 无序列表标记
    r"|^\s*\d+\.\s+",    # 有序列表标记
    re.MULTILINE,
)

# URL（http/https/ftp）
RE_URL = re.compile(r"https?://[^\s<>\"')\]]+|ftp://[^\s<>\"')\]]+")

# 文件路径（Windows 和 Unix 风格）
RE_FILE_PATH = re.compile(
    r"[A-Za-z]:\\[\w\\.\-]+"       # Windows: C:\Users\foo
    r"|/(?:usr|home|etc|var|tmp|opt|bin|mnt|dev|proc|sys)[\w/.\-]*"  # Unix 绝对路径
)

# Emoji（Unicode 补充平面）
RE_EMOJI = re.compile(
    "["
    "\U00010000-\U0010ffff"  # 补充平面（绝大多数 emoji）
    "\u200d"                 # ZWJ
    "\ufe0f"                 # VS16
    "\u2600-\u27bf"          # 杂项符号
    "]+",
    re.UNICODE,
)

# ---------------------------------------------------------------------------
# 中文对话废话前缀
# ---------------------------------------------------------------------------
CN_FILLER_PREFIXES = [
    "好的", "以下是", "当然可以", "我来帮你", "没问题",
    "当然了", "好呀", "可以的", "以下内容", "下面是",
    "我帮你", "首先", "让我来",
]

# 英文对话废话前缀
EN_FILLER_PREFIXES = [
    "Sure", "Here's", "Here is", "Let me", "Of course",
    "Certainly", "Absolutely", "I'll", "I will", "I can",
]

# ---------------------------------------------------------------------------
# 停用词表（硬编码 Python set）
# ---------------------------------------------------------------------------

# 中文停用词
CN_STOPWORDS: set[str] = {
    "的", "是", "在", "了", "和", "与", "对", "个", "一", "不",
    "会", "可以", "这", "那", "就", "也", "都", "要", "我", "你",
    "他", "她", "它", "们", "有", "到", "说", "被", "从", "给",
    "把", "让", "用", "但", "而", "又", "或", "去", "来", "做",
    "为", "上", "下", "中", "大", "小", "多", "少", "很", "比",
    "最", "更", "非常", "什么", "怎么", "如何", "这个", "那个",
    "这些", "那些", "这里", "那里", "还", "再", "已", "已经",
    "之", "所", "所以", "因为", "如果", "虽然", "但是", "只",
    "过", "着", "得", "地", "后", "前", "能", "会", "应该",
    "需要", "可能", "没有", "没", "并", "以", "及", "等",
    "关于", "通过", "使用", "进行", "其", "其中", "当", "时",
    "里", "种", "些", "每", "各", "该", "吗", "呢", "吧",
    "啊", "嗯", "哦", "呀", "啦", "么",
    "一个", "一种", "一些", "一下", "这样", "那样", "怎样", "自己",
    "其他", "以及", "或者", "而且", "不是", "就是", "还是",
    "我来", "下面", "以下", "上面", "里面", "外面", "之间",
}

# 英文停用词
EN_STOPWORDS: set[str] = {
    "the", "is", "a", "an", "in", "on", "at", "to", "for", "of",
    "and", "or", "but", "this", "that", "it", "be", "are", "was",
    "were", "been", "being", "have", "has", "had", "do", "does",
    "did", "will", "would", "could", "should", "may", "might",
    "can", "shall", "not", "no", "with", "from", "by", "as",
    "its", "his", "her", "their", "our", "your", "my", "we",
    "you", "they", "he", "she", "me", "him", "them", "us",
    "who", "what", "which", "when", "where", "how", "why",
    "all", "each", "every", "both", "few", "more", "most",
    "other", "some", "such", "than", "too", "very", "just",
    "about", "also", "then", "so", "if", "up", "out", "into",
    "over", "after", "before", "between", "under", "again",
    "there", "here", "any", "own", "same", "one", "two",
}

# 代码关键词（默认过滤）
CODE_KEYWORDS: set[str] = {
    "import", "from", "def", "class", "return", "function",
    "const", "let", "var", "if", "else", "for", "while",
    "print", "self", "none", "true", "false", "try", "except",
    "finally", "raise", "with", "as", "yield", "async", "await",
    "export", "default", "new", "null", "undefined", "void",
    "static", "public", "private", "protected", "interface",
    "type", "enum", "struct", "impl", "fn", "mut", "pub",
    "elif", "pass", "break", "continue", "lambda", "del",
    "main", "args", "argv", "init", "str", "int", "float",
    "list", "dict", "set", "bool", "len", "range", "super",
    "sys", "end", "val", "key", "err", "obj", "run", "get",
}

# 全部停用词合并（英文统一小写比较）
ALL_STOPWORDS: set[str] = CN_STOPWORDS | EN_STOPWORDS | CODE_KEYWORDS

# ---------------------------------------------------------------------------
# 判断是否中文字符
# ---------------------------------------------------------------------------
RE_CHINESE_CHAR = re.compile(r"[\u4e00-\u9fff]")
RE_ENGLISH_WORD = re.compile(r"[a-zA-Z]")


def _is_chinese_word(word: str) -> bool:
    """判断一个词是否包含中文字符"""
    return bool(RE_CHINESE_CHAR.search(word))


def _is_english_word(word: str) -> bool:
    """判断一个词是否为英文词"""
    return bool(RE_ENGLISH_WORD.search(word)) and not RE_CHINESE_CHAR.search(word)


# ---------------------------------------------------------------------------
# 去噪
# ---------------------------------------------------------------------------

def _remove_filler_prefix(text: str) -> str:
    """去掉对话废话开头（多轮匹配，直到没有废话前缀为止）"""
    stripped = text.lstrip()
    changed = True
    while changed:
        changed = False
        # 中文废话
        for filler in CN_FILLER_PREFIXES:
            if stripped.startswith(filler):
                stripped = stripped[len(filler):]
                stripped = stripped.lstrip("，,：: \t\n")
                changed = True
                break
        # 英文废话（不区分大小写）
        stripped_lower = stripped.lower()
        for filler in EN_FILLER_PREFIXES:
            if stripped_lower.startswith(filler.lower()):
                stripped = stripped[len(filler):]
                stripped = stripped.lstrip(",:; \t\n")
                changed = True
                break
    return stripped


def _denoise(text: str) -> str:
    """去噪处理：去 Markdown 符号、废话前缀、URL、路径、emoji"""
    text = _remove_filler_prefix(text)
    text = RE_URL.sub(" ", text)
    text = RE_FILE_PATH.sub(" ", text)
    text = RE_MD_SYMBOLS.sub(" ", text)
    text = RE_EMOJI.sub("", text)
    return text


# ---------------------------------------------------------------------------
# 分词
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> list[str]:
    """混合分词：中文用 jieba，英文按空格分词，合并结果"""
    import jieba
    tokens: list[str] = []

    # jieba 对混合文本也能处理，但为了更好的英文分词效果，
    # 先用 jieba 切分（它会保留英文单词），然后统一处理
    segments = jieba.cut(text)
    for seg in segments:
        seg = seg.strip()
        if not seg:
            continue
        # 如果是纯英文片段，可能包含标点，再按非字母分割
        if _is_english_word(seg):
            # 提取纯英文单词
            eng_words = re.findall(r"[a-zA-Z]+", seg)
            tokens.extend(eng_words)
        elif _is_chinese_word(seg):
            tokens.append(seg)
        else:
            # 混合或数字等，尝试提取
            cn_parts = re.findall(r"[\u4e00-\u9fff]+", seg)
            en_parts = re.findall(r"[a-zA-Z]+", seg)
            tokens.extend(cn_parts)
            tokens.extend(en_parts)

    return tokens


# ---------------------------------------------------------------------------
# 过滤
# ---------------------------------------------------------------------------

def _filter_tokens(tokens: list[str]) -> list[str]:
    """过滤停用词和短词"""
    result: list[str] = []
    for token in tokens:
        # 停用词比较：英文转小写
        token_lower = token.lower()
        if token_lower in ALL_STOPWORDS:
            continue
        # 过滤短词：中文 < 2，英文 < 3
        if _is_chinese_word(token) and len(token) < 2:
            continue
        if _is_english_word(token) and len(token) < 3:
            continue
        # 过滤纯数字
        if token.isdigit():
            continue
        result.append(token)
    return result


# ---------------------------------------------------------------------------
# 公开接口
# ---------------------------------------------------------------------------

def warmup() -> None:
    """预热 jieba 分词（加载词典），供 main.py 启动时在子线程调用。

    预热失败不崩溃，仅 log warning。后续首次保存时 jieba 会重试自动加载。
    """
    try:
        import jieba
        jieba.initialize()
        logger.info("jieba 词典预热完成")
    except Exception as e:
        logger.warning("jieba 预热失败（不影响运行）: %s", e)


def extract_keywords(text: str, count: int = 4) -> list[str]:
    """从文本中提取关键词

    Args:
        text: 输入文本
        count: 返回的关键词数量，默认 2

    Returns:
        关键词列表，提取失败时返回空列表
    """
    try:
        # 输入截断：只取前 500 字
        text = text[:500]

        # 去噪
        cleaned = _denoise(text)

        # 分词
        tokens = _tokenize(cleaned)

        # 过滤停用词和短词
        filtered = _filter_tokens(tokens)

        if not filtered:
            return []

        # 按词频（TF）排序，保留原始大小写（用小写统计频率）
        # 统计时用小写，但返回时用首次出现的原始形式
        first_seen: dict[str, str] = {}
        freq: Counter[str] = Counter()
        for token in filtered:
            key = token.lower()
            freq[key] += 1
            if key not in first_seen:
                first_seen[key] = token

        # 按频率降序排序
        sorted_keywords = sorted(freq.keys(), key=lambda k: freq[k], reverse=True)

        # 去重取前 count 个（Counter 已天然去重）
        result: list[str] = []
        for key in sorted_keywords:
            if len(result) >= count:
                break
            result.append(first_seen[key])

        return result

    except Exception as e:
        logger.warning("关键词提取异常（将走 fallback）: %s", e)
        return []
