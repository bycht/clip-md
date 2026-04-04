"""file_saver 单元测试"""

import shutil
import sys
import tempfile
from pathlib import Path

import pytest
from PyQt6.QtWidgets import QApplication

from file_saver import (
    FileSaver,
    SaveWorker,
    _resolve_duplicate,
    build_save_path,
)
from signal_bus import get_signal_bus


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance() or QApplication(sys.argv)
    return app


@pytest.fixture()
def tmp_dir():
    d = Path(tempfile.mkdtemp())
    yield d
    shutil.rmtree(d)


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
        p = build_save_path(tmp_dir, "# 关于RAG架构的详细说明\n内容很多很多")
        assert p.parent == tmp_dir
        assert p.suffix == ".md"
        # 新文件名不含日期前缀，由 filename_generator 生成关键词文件名
        assert len(p.stem) > 0

    def test_plain_text_also_md(self, tmp_dir):
        p = build_save_path(tmp_dir, "普通文本内容用于测试文件保存功能")
        assert p.parent == tmp_dir
        assert p.suffix == ".md"

    def test_duplicate_resolved(self, tmp_dir):
        p1 = build_save_path(tmp_dir, "# 同标题内容\n重复保存测试")
        p1.parent.mkdir(parents=True, exist_ok=True)
        p1.write_text("x")
        p2 = build_save_path(tmp_dir, "# 同标题内容\n重复保存测试")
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
