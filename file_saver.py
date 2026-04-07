"""文件保存 - 纯 IO 模块，拿文件名 → 解决重复 → 异步写入文件"""

import logging
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal

from filename_generator import generate_filename
from i18n import tr
from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)


def _resolve_duplicate(file_path: Path) -> Path:
    """同名文件存在时追加序号：_1、_2、_3..."""
    if not file_path.exists():
        return file_path
    stem = file_path.stem
    suffix = file_path.suffix
    parent = file_path.parent
    counter = 1
    while True:
        new_path = parent / f"{stem}_{counter}{suffix}"
        if not new_path.exists():
            return new_path
        counter += 1


def build_save_path(save_root: str | Path, text: str) -> Path:
    """根据内容构建完整的保存路径，统一存 .md 到根目录

    调用 filename_generator 获取文件名，处理重复序号后返回最终路径。
    """
    root = Path(save_root)
    filename = generate_filename(text)
    return _resolve_duplicate(root / filename)


class SaveWorker(QThread):
    """异步写入线程"""

    finished = pyqtSignal(str)   # 成功，参数为文件路径
    failed = pyqtSignal(str)     # 失败，参数为错误信息

    def __init__(self, file_path: Path, content: str) -> None:
        super().__init__()
        self._file_path = file_path
        self._content = content

    def run(self) -> None:
        try:
            # 确保目录存在
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            # UTF-8 无 BOM，写入原始文本
            self._file_path.write_text(self._content, encoding="utf-8")
            logger.info("文件已保存: %s", self._file_path)
            self.finished.emit(str(self._file_path))
        except Exception as e:
            logger.error("文件保存失败: %s", e)
            self.failed.emit(str(e))


class FileSaver:
    """文件保存管理器，监听 save_requested 信号，异步写入文件"""

    def __init__(self, config_manager) -> None:
        self._bus = get_signal_bus()
        self._config = config_manager
        self._worker: SaveWorker | None = None

        self._bus.save_requested.connect(self._on_save_requested)

    def _on_save_requested(self, text: str) -> None:
        """收到保存请求，构建路径并启动异步写入"""
        save_root = self._config.get("save_path", "")
        if not save_root:
            self._bus.save_failed.emit(tr("file_saver.error_no_save_path"))
            return

        file_path = build_save_path(save_root, text)
        logger.info("准备保存: %s", file_path.name)

        # 启动异步写入（保持引用防止被回收）
        self._worker = SaveWorker(file_path, text)
        self._worker.finished.connect(self._on_finished)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

    def _on_finished(self, file_path: str) -> None:
        """写入成功"""
        self._bus.save_completed.emit(file_path)

    def _on_failed(self, error: str) -> None:
        """写入失败"""
        self._bus.save_failed.emit(error)
