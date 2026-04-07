"""配置管理 - 读写配置文件，原子写入（跨平台）"""

import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Any

from platform_utils import get_config_dir, get_default_save_dir
from signal_bus import get_signal_bus

logger = logging.getLogger(__name__)

# 配置文件目录和路径
CONFIG_DIR: Path = get_config_dir()
CONFIG_PATH: Path = CONFIG_DIR / "config.json"

# 默认配置
DEFAULT_CONFIG: dict[str, Any] = {
    "save_path": str(get_default_save_dir()),
    "auto_start": False,
    "paused": False,
    "bubble_timeout_sec": 3,
    "hotkey": "ctrl+alt+m",
    "suppress_processes": ["Code.exe", "Typora.exe", "Obsidian.exe", "MarkText.exe"],
    # 界面语言："auto" / "en" / "zh_CN" / "zh_TW"
    # auto 时根据系统 locale 自动检测，由 i18n 模块解析
    "language": "auto",
}


class ConfigManager:
    """配置管理器，负责读取、修改和持久化配置"""

    def __init__(self) -> None:
        self._bus = get_signal_bus()
        self._config: dict[str, Any] | None = None

    def load(self) -> dict[str, Any] | None:
        """读取配置文件。不存在时返回 None（触发首次引导流程）"""
        if not CONFIG_PATH.exists():
            logger.info("配置文件不存在，需要首次引导")
            return None
        try:
            text = CONFIG_PATH.read_text(encoding="utf-8")
            self._config = json.loads(text)
            logger.info("配置加载成功: %s", CONFIG_PATH)
            return self._config
        except (json.JSONDecodeError, OSError) as e:
            logger.error("配置文件读取失败: %s", e)
            return None

    def save(self, config: dict[str, Any]) -> None:
        """原子写入配置：先写临时文件，再 os.replace 覆盖"""
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        try:
            # 在同目录下创建临时文件，确保同一文件系统才能 os.replace
            fd, tmp_path = tempfile.mkstemp(
                suffix=".tmp", prefix="config_", dir=CONFIG_DIR
            )
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                os.replace(tmp_path, CONFIG_PATH)
            except BaseException:
                # 写入或替换失败时清理临时文件
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                raise
            self._config = config
            self._bus.config_changed.emit(config)
            logger.info("配置已保存: %s", CONFIG_PATH)
        except OSError as e:
            logger.error("配置保存失败: %s", e)
            raise

    def get(self, key: str, default: Any = None) -> Any:
        """获取单个配置项"""
        if self._config is None:
            return default
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """修改单个配置项并立即持久化"""
        if self._config is None:
            self._config = dict(DEFAULT_CONFIG)
        self._config[key] = value
        self.save(self._config)

    @property
    def config(self) -> dict[str, Any] | None:
        """当前内存中的完整配置"""
        return self._config
