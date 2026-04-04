"""keyword_extractor 单元测试"""

import unittest
from unittest.mock import patch

from keyword_extractor import extract_keywords, warmup


class TestExtractKeywords(unittest.TestCase):
    """extract_keywords 功能测试"""

    def test_chinese_markdown(self):
        """典型中文 Markdown 文本 → 提取出有意义的关键词"""
        text = """# RAG 架构详解

在 RAG 架构中，BM25 检索和稠密向量检索是两种主要的检索方式。
BM25 基于词频统计，而稠密向量检索利用深度学习模型生成语义嵌入。
RAG 架构将检索和生成结合起来，大幅提升了问答系统的准确率。
"""
        result = extract_keywords(text)
        self.assertTrue(1 <= len(result) <= 4, f"关键词数量异常: {len(result)}")
        # 应提取出有意义的词，不应是停用词
        for kw in result:
            self.assertTrue(len(kw) >= 2, f"关键词太短: {kw}")

    def test_english_markdown(self):
        """典型英文 Markdown 文本 → 提取出有意义的关键词"""
        text = """# OAuth 2.0 Implementation Guide

OAuth provides authorization framework for applications.
The OAuth protocol allows third-party applications to obtain limited access.
OAuth tokens are used to authenticate API requests securely.
"""
        result = extract_keywords(text)
        self.assertTrue(1 <= len(result) <= 4, f"关键词数量异常: {len(result)}")
        for kw in result:
            self.assertTrue(len(kw) >= 3, f"英文关键词太短: {kw}")

    def test_mixed_text(self):
        """中英混合文本 → 关键词统一按词频排序"""
        text = """Python 爬虫实战教程
使用 Python 的 requests 库来编写爬虫。
Python 爬虫需要处理反爬机制，requests 库提供了 Session 管理。
爬虫开发中 requests 是最常用的 HTTP 库。
"""
        result = extract_keywords(text)
        self.assertTrue(1 <= len(result) <= 4, f"关键词数量异常: {len(result)}")
        # 高频词应被提取出来
        all_lower = [kw.lower() for kw in result]
        # requests 和 爬虫/Python 应该在里面
        self.assertTrue(
            any(kw in all_lower for kw in ["requests", "python"])
            or any("爬虫" in kw for kw in result),
            f"期望包含高频词，实际: {result}",
        )

    def test_pure_code_snippet(self):
        """纯代码片段 → 代码关键词被过滤，验证 fallback"""
        text = """import os
import sys
def main():
    for i in range(10):
        if i > 5:
            print(i)
    return None
"""
        result = extract_keywords(text)
        # 代码关键词 import/def/for/if/print/return 应该被过滤
        code_words = {"import", "def", "for", "if", "print", "return", "class", "self"}
        for kw in result:
            self.assertNotIn(kw.lower(), code_words, f"不应出现代码关键词: {kw}")

    def test_pure_numbers_and_symbols(self):
        """纯数字/纯符号 → 验证 fallback 返回空列表"""
        result1 = extract_keywords("12345 67890 111 222")
        self.assertEqual(result1, [])

        result2 = extract_keywords("!@#$%^&*()_+-=[]{}|;':\",./<>?")
        self.assertEqual(result2, [])

    def test_emoji_removed(self):
        """含 emoji 文本 → emoji 被清除，不出现在关键词中"""
        text = "机器学习 🤖 深度学习 🧠 神经网络 🔥 机器学习模型 深度学习算法"
        result = extract_keywords(text)
        for kw in result:
            # 确认没有 emoji 字符
            import re
            self.assertFalse(
                bool(re.search(r"[\U00010000-\U0010ffff]", kw)),
                f"关键词中包含 emoji: {kw}",
            )
        self.assertTrue(len(result) > 0, "应该能提取出关键词")

    def test_filler_prefix_skipped(self):
        """对话废话开头的文本 → 确认废话被跳过"""
        text_cn = "好的，我来帮你写一个关于数据库索引优化的教程。数据库索引是提高查询性能的关键技术。索引优化需要考虑查询模式。"
        result_cn = extract_keywords(text_cn)
        # "好的" 等废话不应出现在关键词中
        for kw in result_cn:
            self.assertNotIn(kw, ["好的", "我来帮你"])

        text_en = "Sure, let me explain how Docker containers work. Docker containers provide isolation for applications. Docker uses namespaces and cgroups."
        result_en = extract_keywords(text_en)
        for kw in result_en:
            self.assertNotIn(kw.lower(), ["sure", "let"])

    def test_all_stopwords(self):
        """全是停用词/特殊字符的文本 → 返回空列表"""
        text = "的 是 在 了 和 与 对 个 一 不 会 可以 这 那 就 也 都 要"
        result = extract_keywords(text)
        self.assertEqual(result, [])

    def test_no_duplicate_keywords(self):
        """同一个词重复出现 → 不返回重复关键词"""
        text = "Python Python Python Python 机器学习 机器学习 机器学习 深度学习"
        result = extract_keywords(text)
        # 确认无重复
        self.assertEqual(len(result), len(set(r.lower() for r in result)),
                         f"存在重复关键词: {result}")

    def test_long_text_truncation(self):
        """超长文本(>500字) → 确认只处理前 500 字，不超时"""
        import time
        # 构建一个远超 500 字的文本
        long_text = "自然语言处理是人工智能的重要分支。" * 200  # 约 3400 字
        start = time.time()
        result = extract_keywords(long_text)
        elapsed = time.time() - start
        # 应该很快完成（5秒内）
        self.assertLess(elapsed, 5.0, f"处理耗时过长: {elapsed:.2f}s")
        # 应该能提取出关键词
        self.assertIsInstance(result, list)

    def test_jieba_exception_fallback(self):
        """mock jieba.cut 抛异常 → 捕获异常返回空列表"""
        import keyword_extractor
        original_tokenize = keyword_extractor._tokenize

        def broken_tokenize(text):
            raise RuntimeError("jieba 崩溃模拟")

        keyword_extractor._tokenize = broken_tokenize
        try:
            result = extract_keywords("这是一段正常的中文文本用于测试")
            self.assertEqual(result, [], "jieba 异常时应返回空列表")
        finally:
            keyword_extractor._tokenize = original_tokenize


class TestWarmup(unittest.TestCase):
    """warmup 功能测试"""

    def test_warmup_success(self):
        """warmup 正常调用不抛异常"""
        # 不应抛异常
        warmup()

    def test_warmup_failure_no_crash(self):
        """warmup 失败时不崩溃"""
        import jieba
        original_init = jieba.initialize
        jieba.initialize = lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("词典加载失败"))
        try:
            # 不应抛异常
            warmup()
        finally:
            jieba.initialize = original_init


if __name__ == "__main__":
    unittest.main()
