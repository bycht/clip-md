"""filename_generator 单元测试"""

import re
import unittest

from filename_generator import generate_filename, clean_filename

# 文件名非法字符
RE_ILLEGAL_CHARS = re.compile(r'[\\/:*?"<>|]')


class TestGenerateFilename(unittest.TestCase):
    """generate_filename 功能测试"""

    def test_chinese_text(self):
        """输入正常中文文本 → 返回关键词1_关键词2.md"""
        text = """# RAG 架构详解

在 RAG 架构中，BM25 检索和稠密向量检索是两种主要的检索方式。
BM25 基于词频统计，而稠密向量检索利用深度学习模型生成语义嵌入。
RAG 架构将检索和生成结合起来，大幅提升了问答系统的准确率。
"""
        result = generate_filename(text)
        # 必须以 .md 结尾
        self.assertTrue(result.endswith(".md"), f"文件名应以 .md 结尾: {result}")
        # 去掉后缀后应该包含下划线（两个关键词拼接）
        stem = result[:-3]
        self.assertIn("_", stem, f"关键词应以下划线连接: {result}")
        # 不应包含非法字符
        self.assertFalse(RE_ILLEGAL_CHARS.search(stem), f"包含非法字符: {result}")

    def test_english_text(self):
        """输入正常英文文本 → 返回合理文件名"""
        text = """OAuth provides authorization framework for applications.
The OAuth protocol allows third-party applications to obtain limited access.
OAuth tokens are used to authenticate API requests securely.
"""
        result = generate_filename(text)
        self.assertTrue(result.endswith(".md"))
        stem = result[:-3]
        # 文件名应包含有意义的英文词
        self.assertTrue(len(stem) > 0, f"文件名为空: {result}")
        self.assertFalse(RE_ILLEGAL_CHARS.search(stem))

    def test_pure_symbols_timestamp_fallback(self):
        """输入纯符号 → 走到时间戳 fallback"""
        text = "!@#$%^&*()_+-=[]{}|;':\",./<>?"
        result = generate_filename(text)
        self.assertTrue(result.endswith(".md"))
        stem = result[:-3]
        # 时间戳格式：20260404_143022
        self.assertRegex(stem, r"^\d{8}_\d{6}$",
                         f"纯符号应走时间戳 fallback: {result}")

    def test_illegal_chars_cleaned(self):
        """输入含非法字符的文本 → 文件名干净无非法字符"""
        text = '关于 C:\\Users\\test 路径和 "特殊字符" 处理的说明文档，包含 <HTML> 标签和管道符|的测试'
        result = generate_filename(text)
        stem = result[:-3]
        self.assertFalse(RE_ILLEGAL_CHARS.search(stem),
                         f"文件名包含非法字符: {result}")
        # 不应包含 emoji
        self.assertFalse(bool(re.search(r"[\U00010000-\U0010ffff]", stem)))

    def test_long_text_truncation(self):
        """输入超长文本 → 文件名 ≤ 50 字符（不含后缀），末尾不是下划线"""
        text = "自然语言处理与深度学习在计算机视觉和语音识别领域的应用研究综述" * 20
        result = generate_filename(text)
        stem = result[:-3]
        self.assertLessEqual(len(stem), 50,
                             f"文件名超过 50 字符: {len(stem)} - {result}")
        self.assertFalse(stem.endswith("_"),
                         f"文件名末尾不应是下划线: {result}")

    def test_empty_keywords_fallback(self):
        """mock keyword_extractor 返回空 → 正确走 fallback 到前 10 字"""
        import filename_generator
        import keyword_extractor
        original = keyword_extractor.extract_keywords

        # 让 extract_keywords 总是返回空列表
        keyword_extractor.extract_keywords = lambda text, count=2: []
        try:
            text = "这是一段有意义的中文文本用来测试前十个字的提取效果"
            result = generate_filename(text)
            self.assertTrue(result.endswith(".md"))
            stem = result[:-3]
            # 应该是前 10 字清洗后的内容，不应是时间戳
            self.assertFalse(
                re.match(r"^\d{8}_\d{6}$", stem),
                f"有文字时不应走到时间戳 fallback: {result}",
            )
            self.assertTrue(len(stem) > 0)
        finally:
            keyword_extractor.extract_keywords = original


class TestCleanFilename(unittest.TestCase):
    """clean_filename 辅助函数测试"""

    def test_illegal_chars_removed(self):
        """非法字符被移除"""
        self.assertEqual(clean_filename('foo\\bar/baz:qux*'), "foobarbazqux")

    def test_emoji_removed(self):
        """emoji 被移除"""
        result = clean_filename("测试🔥内容🤖文件")
        self.assertFalse(bool(re.search(r"[\U00010000-\U0010ffff]", result)))
        self.assertIn("测试", result)

    def test_spaces_to_underscores(self):
        """空格替换为下划线"""
        self.assertEqual(clean_filename("foo bar baz"), "foo_bar_baz")

    def test_consecutive_underscores_merged(self):
        """连续下划线合并为单个"""
        self.assertEqual(clean_filename("foo___bar__baz"), "foo_bar_baz")

    def test_max_50_chars(self):
        """总长度限制 50 字符"""
        long_name = "a" * 100
        result = clean_filename(long_name)
        self.assertLessEqual(len(result), 50)

    def test_trailing_underscore_after_truncation(self):
        """截断后去掉末尾下划线"""
        # 构造一个刚好在 50 字符处截断后末尾是下划线的情况
        name = "a" * 49 + "_bbb"  # 53 字符，截断到 50 → "aaa...a_b"? 不一定
        # 更精确：49 个 a + _，截断后第 50 个字符是 _
        name = "a" * 49 + "_x"  # 51 字符，截断到 50 → 49个a + _，应去掉末尾 _
        result = clean_filename(name)
        self.assertFalse(result.endswith("_"),
                         f"截断后末尾不应是下划线: {result}")

    def test_empty_after_clean(self):
        """清洗后为空返回空字符串"""
        result = clean_filename("!@#$%^&*()")
        self.assertEqual(result, "")

    def test_only_underscores(self):
        """仅下划线被清洗为空"""
        result = clean_filename("___")
        self.assertEqual(result, "")


if __name__ == "__main__":
    unittest.main()
