"""file_saver 单元测试"""

import shutil
import sys
import tempfile
from datetime import date
from pathlib import Path

import pytest
from PyQt6.QtWidgets import QApplication

from file_saver import (
    FileSaver,
    SaveWorker,
    extract_title,
    _resolve_duplicate,
    _sanitize_filename,
    build_save_path,
)
from signal_bus import get_signal_bus

TODAY = date.today().isoformat()


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance() or QApplication(sys.argv)
    return app


@pytest.fixture()
def tmp_dir():
    d = Path(tempfile.mkdtemp())
    yield d
    shutil.rmtree(d)


# --- 标题提取 ---

class TestExtractTitle:
    def test_with_heading(self):
        assert extract_title("# 关于RAG架构的详细说明\n内容") == "关于RAG架构的详细"

    def test_h2(self):
        assert extract_title("## 二级标题内容说明\n正文") == "二级标题内容说明"

    def test_no_heading_strips_symbols(self):
        title = extract_title("**加粗** 和一些文本内容描述")
        assert "*" not in title
        assert len(title) <= 10

    def test_plain_text(self):
        title = extract_title("这是一段普通文本的前十个字还有更多")
        assert len(title) <= 10

    def test_multiline(self):
        title = extract_title("第一行\n第二行\n第三行")
        assert "\n" not in title

    def test_empty_text(self):
        assert extract_title("") == ""


# --- 文件名清洗 ---

class TestSanitizeFilename:
    def test_removes_illegal_chars(self):
        assert _sanitize_filename('a/b:c*d?e"f<g>h|i') == "abcdefghi"

    def test_spaces_to_underscores(self):
        assert _sanitize_filename("hello world") == "hello_world"

    def test_empty_becomes_untitled(self):
        assert _sanitize_filename("") == "untitled"

    def test_only_illegal_chars_becomes_untitled(self):
        assert _sanitize_filename("***???") == "untitled"

    def test_strips_edge_underscores(self):
        assert _sanitize_filename(" hello ") == "hello"

    def test_chinese_preserved(self):
        assert _sanitize_filename("关于RAG架构") == "关于RAG架构"


# --- 重复处理 ---

class TestResolveDuplicate:
    def test_no_conflict(self, tmp_dir):
        p = tmp_dir / "test.md"
        assert _resolve_duplicate(p) == p

    def test_first_conflict(self, tmp_dir):
        p = tmp_dir / "test.md"
        p.write_text("x")
        assert _resolve_duplicate(p).name == "test_1.md"

    def test_multiple_conflicts(self, tmp_dir):
        p = tmp_dir / "test.md"
        p.write_text("x")
        (tmp_dir / "test_1.md").write_text("x")
        (tmp_dir / "test_2.md").write_text("x")
        assert _resolve_duplicate(p).name == "test_3.md"


# --- 路径构建（统一 .md 到根目录）---

class TestBuildSavePath:
    def test_saves_to_root_as_md(self, tmp_dir):
        p = build_save_path(tmp_dir, "# 标题\n内容")
        assert p.parent == tmp_dir
        assert p.suffix == ".md"
        assert TODAY in p.name

    def test_plain_text_also_md(self, tmp_dir):
        p = build_save_path(tmp_dir, "普通文本")
        assert p.parent == tmp_dir
        assert p.suffix == ".md"

    def test_duplicate_resolved(self, tmp_dir):
        p1 = build_save_path(tmp_dir, "# 同标题\n内容")
        p1.parent.mkdir(parents=True, exist_ok=True)
        p1.write_text("x")
        p2 = build_save_path(tmp_dir, "# 同标题\n内容")
        assert p2 != p1
        assert "_1" in p2.stem


# --- 异步写入 ---

class TestSaveWorker:
    def test_write_success(self, qapp, tmp_dir):
        path = tmp_dir / "test.md"
        worker = SaveWorker(path, "# 内容")
        results = []
        worker.finished.connect(lambda p: results.append(("ok", p)))
        worker.failed.connect(lambda e: results.append(("fail", e)))
        worker.start()
        worker.wait()
        qapp.processEvents()
        assert results[0][0] == "ok"
        assert path.exists()

    def test_utf8_no_bom(self, qapp, tmp_dir):
        path = tmp_dir / "test.md"
        SaveWorker(path, "内容").run()
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf")

    def test_content_preserved(self, qapp, tmp_dir):
        content = "# 标题\n\n**加粗** 和 *斜体*\n\n```python\nprint('hi')\n```"
        path = tmp_dir / "test.md"
        SaveWorker(path, content).run()
        assert path.read_text(encoding="utf-8") == content

    def test_creates_parent_dirs(self, qapp, tmp_dir):
        path = tmp_dir / "subdir" / "test.md"
        worker = SaveWorker(path, "内容")
        worker.start()
        worker.wait()
        qapp.processEvents()
        assert path.exists()


# --- FileSaver 集成 ---

class TestFileSaverIntegration:
    def test_save_requested_to_completed(self, qapp, tmp_dir):
        class Cfg:
            def get(self, k, d=None):
                return str(tmp_dir) if k == "save_path" else d

        bus = get_signal_bus()
        saver = FileSaver(Cfg())
        completed = []
        bus.save_completed.connect(lambda p: completed.append(p))

        bus.save_requested.emit("# 集成测试\n内容")
        qapp.processEvents()
        if saver._worker:
            saver._worker.wait()
        qapp.processEvents()

        assert len(completed) >= 1
        saved = Path(completed[-1])
        assert saved.exists()
        assert saved.suffix == ".md"

    def test_no_save_path_emits_failed(self, qapp):
        class Cfg:
            def get(self, k, d=None):
                return "" if k == "save_path" else d

        bus = get_signal_bus()
        saver = FileSaver(Cfg())
        failed = []
        bus.save_failed.connect(lambda e: failed.append(e))

        bus.save_requested.emit("内容")
        qapp.processEvents()
        assert len(failed) >= 1
