"""文件保存 - 文件命名、清洗、异步写入、MD/TXT 分流"""

import logging
import re
from datetime import date
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal

from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)

# 文件名非法字符
RE_ILLEGAL_CHARS = re.compile(r'[\\/:*?"<>|]')

# Markdown 符号（用于从正文提取标题时去除）
RE_MD_SYMBOLS = re.compile(r"[#*_`>\[\]()!~\-]")

# 第一个 # 标题行
RE_FIRST_HEADING = re.compile(r"^#{1,6}\s+(.+)", re.MULTILINE)


def _extract_title(text: str, is_markdown: bool) -> str:
    """提取文件名用的标题

    MD 内容：优先取第一个 # 标题行，否则取正文前 10 字（去 MD 符号）
    非 MD 内容：取正文前 10 字
    """
    if is_markdown:
        m = RE_FIRST_HEADING.search(text)
        if m:
            title = m.group(1).strip()
            return title[:10]
        # 无标题，取正文前 10 字，去掉 Markdown 符号
        cleaned = RE_MD_SYMBOLS.sub("", text)
        cleaned = " ".join(cleaned.split())  # 合并换行和多余空格
        return cleaned[:10]
    else:
        # 非 MD：合并换行和多余空格后取前 10 字
        cleaned = " ".join(text.split())
        return cleaned[:10]


def _sanitize_filename(name: str) -> str:
    """清洗文件名：移除非法字符，空格替换为下划线"""
    name = RE_ILLEGAL_CHARS.sub("", name)
    name = name.replace(" ", "_")
    # 去掉首尾下划线
    name = name.strip("_")
    return name or "untitled"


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


def build_save_path(
    save_root: str | Path, text: str, is_markdown: bool
) -> Path:
    """根据内容和类型构建完整的保存路径

    MD → 根目录/.md，非 MD → clipboard/ 子目录/.txt
    """
    root = Path(save_root)
    title = _extract_title(text, is_markdown)
    title = _sanitize_filename(title)
    today = date.today().isoformat()

    if is_markdown:
        filename = f"{today}_{title}.md"
        file_path = root / filename
    else:
        clip_dir = root / "clipboard"
        filename = f"{today}_{title}.txt"
        file_path = clip_dir / filename

    return _resolve_duplicate(file_path)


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
            # 确保目录存在（含 clipboard/ 子目录自动创建）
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

    def _on_save_requested(self, text: str, is_markdown: bool) -> None:
        """收到保存请求，构建路径并启动异步写入"""
        save_root = self._config.get("save_path", "")
        if not save_root:
            self._bus.save_failed.emit("保存路径未设置")
            return

        file_path = build_save_path(save_root, text, is_markdown)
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
