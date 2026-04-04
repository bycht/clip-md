"""markdown_detector 单元测试"""

import pytest
from markdown_detector import score_markdown, is_code_only


class TestHeading:
    """标题检测 +3"""

    def test_h1(self):
        r = score_markdown("# 标题")
        assert r.has_heading and r.score >= 3

    def test_h3(self):
        r = score_markdown("### 三级标题")
        assert r.has_heading

    def test_no_space_after_hash(self):
        """# 后没有空格不算标题"""
        r = score_markdown("#没有空格")
        assert not r.has_heading

    def test_mid_line_hash(self):
        """不在行首的 # 不算"""
        r = score_markdown("这是 # 不是标题")
        assert not r.has_heading


class TestCodeFence:
    """代码块检测 +3"""

    def test_paired_fences(self):
        text = "```python\nprint('hi')\n```"
        r = score_markdown(text)
        assert r.has_code_fence and r.score >= 3

    def test_single_fence_no_score(self):
        """只有一个 ``` 不计分"""
        r = score_markdown("```\n一些内容")
        assert not r.has_code_fence

    def test_multiple_pairs(self):
        """多对代码块仍只加一次 3 分"""
        text = "```\ncode1\n```\n\n```\ncode2\n```"
        r = score_markdown(text)
        assert r.has_code_fence
        assert r.score == 3


class TestBoldAndItalic:
    """加粗 +2 / 斜体 +1"""

    def test_bold_asterisk(self):
        r = score_markdown("这是**加粗**文本")
        assert r.has_bold and not r.has_italic

    def test_bold_underscore(self):
        r = score_markdown("这是__加粗__文本")
        assert r.has_bold

    def test_italic_asterisk(self):
        r = score_markdown("这是*斜体*文本")
        assert r.has_italic and not r.has_bold

    def test_italic_underscore(self):
        r = score_markdown("这是_斜体_文本")
        assert r.has_italic

    def test_bold_not_counted_as_italic(self):
        """加粗不应被误判为斜体"""
        r = score_markdown("**加粗**")
        assert r.has_bold and not r.has_italic

    def test_bold_and_italic_coexist(self):
        r = score_markdown("**加粗** 和 *斜体*")
        assert r.has_bold and r.has_italic


class TestList:
    """列表检测 +1（连续 2 行以上）"""

    def test_dash_list(self):
        r = score_markdown("- 项目一\n- 项目二")
        assert r.has_list

    def test_asterisk_list(self):
        r = score_markdown("* 项目一\n* 项目二")
        assert r.has_list

    def test_ordered_list(self):
        r = score_markdown("1. 第一\n2. 第二")
        assert r.has_list

    def test_single_item_no_score(self):
        """单行列表项不计分"""
        r = score_markdown("- 只有一项")
        assert not r.has_list

    def test_non_consecutive_no_score(self):
        """不连续的列表项不计分"""
        r = score_markdown("- 第一项\n普通文本\n- 第二项")
        assert not r.has_list


class TestLink:
    """链接 +2"""

    def test_link(self):
        r = score_markdown("参考 [文档](https://example.com)")
        assert r.has_link

    def test_image_not_counted_as_link(self):
        """图片语法不应被当作链接"""
        r = score_markdown("![图片](https://example.com/img.png)")
        assert r.has_image and not r.has_link


class TestImage:
    """图片 +2"""

    def test_image(self):
        r = score_markdown("![alt](https://example.com/img.png)")
        assert r.has_image


class TestBlockquote:
    """引用块 +1"""

    def test_blockquote(self):
        r = score_markdown("> 这是引用")
        assert r.has_blockquote

    def test_no_space_no_match(self):
        """大于号后没有空格不算引用"""
        r = score_markdown(">没有空格")
        assert not r.has_blockquote


class TestHorizontalRule:
    """分割线 +1"""

    def test_dashes(self):
        r = score_markdown("---")
        assert r.has_hr

    def test_asterisks(self):
        r = score_markdown("***")
        assert r.has_hr

    def test_long_dashes(self):
        r = score_markdown("----------")
        assert r.has_hr


class TestLongText:
    """长文本 +1"""

    def test_long_text(self):
        r = score_markdown("a" * 201)
        assert r.score >= 1

    def test_short_text(self):
        r = score_markdown("a" * 200)
        # 200 字符刚好不超过阈值
        assert r.score == 0


class TestThreshold:
    """阈值判定"""

    def test_typical_markdown(self):
        """典型 Markdown：标题 + 列表 = 4 分，刚好达标"""
        text = "# 标题\n\n- 第一\n- 第二"
        r = score_markdown(text)
        assert r.is_markdown and r.score >= 4

    def test_rich_markdown(self):
        """丰富的 Markdown 文本"""
        text = "# 标题\n\n**加粗** 和 *斜体*\n\n- 项目一\n- 项目二\n\n[链接](http://example.com)\n\n> 引用"
        r = score_markdown(text)
        assert r.is_markdown and r.score >= 10

    def test_plain_text_below_threshold(self):
        """普通文本达不到阈值"""
        r = score_markdown("这是一段普通的文本，没有任何 Markdown 语法。")
        assert not r.is_markdown and r.score < 4

    def test_custom_threshold(self):
        """自定义阈值"""
        text = "# 标题"  # 3 分
        assert not score_markdown(text, threshold=4).is_markdown
        assert score_markdown(text, threshold=3).is_markdown


class TestCodeOnly:
    """纯代码片段防误触"""

    def test_code_only(self):
        """只有代码块，没有其他 MD 特征"""
        text = "```python\ndef foo():\n    pass\n```"
        r = score_markdown(text)
        assert is_code_only(r)

    def test_code_with_heading(self):
        """代码块 + 标题不算纯代码"""
        text = "# 说明\n\n```python\ndef foo():\n    pass\n```"
        r = score_markdown(text)
        assert not is_code_only(r)

    def test_no_code_fence(self):
        """没有代码块就不是纯代码"""
        r = score_markdown("普通文本")
        assert not is_code_only(r)


class TestEdgeCases:
    """边界情况"""

    def test_empty_string(self):
        r = score_markdown("")
        assert r.score == 0 and not r.is_markdown

    def test_whitespace_only(self):
        r = score_markdown("   \n\n  \t  ")
        assert r.score == 0

    def test_chatgpt_style_response(self):
        """模拟 ChatGPT 典型回复：标题 + 代码块 + 列表"""
        text = (
            "# 如何使用 Python 读取文件\n\n"
            "以下是几种常见方法：\n\n"
            "1. 使用 open() 函数\n"
            "2. 使用 pathlib\n\n"
            "```python\n"
            "with open('file.txt', 'r') as f:\n"
            "    content = f.read()\n"
            "```\n\n"
            "**注意**：记得关闭文件句柄。"
        )
        r = score_markdown(text)
        assert r.is_markdown
        # 标题(3) + 代码块(3) + 列表(1) + 加粗(2) = 9
        assert r.score >= 9
