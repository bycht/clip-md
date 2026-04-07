"""i18n 单元测试 - 覆盖 key 解析、回退、format、语言文件一致性"""

import json
from pathlib import Path

import pytest

import i18n


PROJECT_DIR = Path(__file__).parent
TRANSLATIONS_DIR = PROJECT_DIR / "translations"


@pytest.fixture(autouse=True)
def _isolate_i18n_state():
    """保存/恢复 i18n 模块状态，避免测试间互相污染（也避免影响其他测试文件）"""
    saved_lang = i18n._current_lang
    saved_translations = dict(i18n._translations)
    yield
    i18n._current_lang = saved_lang
    i18n._translations = saved_translations


# ---------------------------------------------------------------------------
# 翻译文件本身的完整性
# ---------------------------------------------------------------------------

class TestTranslationFiles:
    """检查 translations/*.json 自身的合法性与一致性"""

    def test_all_supported_languages_have_files(self):
        for code, _ in i18n.SUPPORTED_LANGUAGES:
            path = TRANSLATIONS_DIR / f"{code}.json"
            assert path.exists(), f"缺少语言文件: {path}"

    def test_all_files_are_valid_json(self):
        for code, _ in i18n.SUPPORTED_LANGUAGES:
            path = TRANSLATIONS_DIR / f"{code}.json"
            text = path.read_text(encoding="utf-8")
            data = json.loads(text)  # 不该抛
            assert isinstance(data, dict)

    def test_all_languages_have_same_keys(self):
        """所有语言文件必须有完全相同的 key 集合，确保翻译完整"""

        def flatten(d: dict, prefix: str = "") -> set:
            keys: set = set()
            for k, v in d.items():
                full = f"{prefix}.{k}" if prefix else k
                if isinstance(v, dict):
                    keys |= flatten(v, full)
                else:
                    keys.add(full)
            return keys

        all_keys: dict[str, set] = {}
        for code, _ in i18n.SUPPORTED_LANGUAGES:
            path = TRANSLATIONS_DIR / f"{code}.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            all_keys[code] = flatten(data)

        # 以英文为基线
        baseline = all_keys["en"]
        for code, keys in all_keys.items():
            missing = baseline - keys
            extra = keys - baseline
            assert not missing, f"{code} 缺少 key: {missing}"
            assert not extra, f"{code} 多出 key: {extra}"

    def test_format_placeholders_consistent(self):
        """带 {placeholder} 的字符串在所有语言里必须有相同的占位符"""
        import re
        ph_re = re.compile(r"\{(\w+)\}")

        def collect(d: dict, prefix: str = "") -> dict[str, set]:
            result: dict[str, set] = {}
            for k, v in d.items():
                full = f"{prefix}.{k}" if prefix else k
                if isinstance(v, dict):
                    result.update(collect(v, full))
                elif isinstance(v, str):
                    result[full] = set(ph_re.findall(v))
            return result

        per_lang: dict[str, dict[str, set]] = {}
        for code, _ in i18n.SUPPORTED_LANGUAGES:
            path = TRANSLATIONS_DIR / f"{code}.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            per_lang[code] = collect(data)

        baseline = per_lang["en"]
        for code, keys in per_lang.items():
            for key, placeholders in keys.items():
                base_ph = baseline.get(key, set())
                assert placeholders == base_ph, (
                    f"{code} 的 {key} 占位符与 en 不一致: "
                    f"{placeholders} vs {base_ph}"
                )


# ---------------------------------------------------------------------------
# init 与 detect_system_language
# ---------------------------------------------------------------------------

class TestInit:
    def test_explicit_language(self):
        i18n.init("en")
        assert i18n.get_current_language() == "en"

    def test_explicit_zh_cn(self):
        i18n.init("zh_CN")
        assert i18n.get_current_language() == "zh_CN"

    def test_explicit_zh_tw(self):
        i18n.init("zh_TW")
        assert i18n.get_current_language() == "zh_TW"

    def test_unsupported_language_falls_back(self):
        i18n.init("fr_FR")
        assert i18n.get_current_language() == i18n.FALLBACK_LANGUAGE

    def test_none_triggers_auto_detect(self):
        i18n.init(None)
        # 不论检测到啥，都必须是 supported 之一
        codes = {c for c, _ in i18n.SUPPORTED_LANGUAGES}
        assert i18n.get_current_language() in codes

    def test_auto_string_triggers_detect(self):
        i18n.init("auto")
        codes = {c for c, _ in i18n.SUPPORTED_LANGUAGES}
        assert i18n.get_current_language() in codes


# ---------------------------------------------------------------------------
# tr() 翻译函数
# ---------------------------------------------------------------------------

class TestTr:
    def test_basic_lookup_en(self):
        i18n.init("en")
        assert i18n.tr("tray.menu_exit") == "Exit"

    def test_basic_lookup_zh_cn(self):
        i18n.init("zh_CN")
        assert i18n.tr("tray.menu_exit") == "退出"

    def test_basic_lookup_zh_tw(self):
        i18n.init("zh_TW")
        # 繁中由 OpenCC 生成
        assert i18n.tr("tray.menu_exit") == "退出"

    def test_format_placeholder(self):
        i18n.init("en")
        result = i18n.tr("tray.tooltip_monitoring", count=5)
        assert "5" in result

    def test_format_placeholder_zh(self):
        i18n.init("zh_CN")
        result = i18n.tr("tray.tooltip_monitoring", count=7)
        assert "7" in result

    def test_missing_key_returns_marker(self):
        i18n.init("en")
        result = i18n.tr("nonexistent.key")
        assert result.startswith("[tr:")
        assert "nonexistent.key" in result

    def test_format_failure_returns_raw(self):
        """format 失败时返回未替换的原文，不抛异常"""
        i18n.init("en")
        # tooltip_monitoring 期望 count，故意不传
        result = i18n.tr("tray.tooltip_monitoring")
        # 应该返回原始字符串（含 {count}），不抛
        assert isinstance(result, str)

    def test_fallback_to_english(self):
        """当前语言缺 key 时回退到英文"""
        # 手动构造一个缺 key 的语言数据
        i18n.init("zh_CN")
        # 模拟 zh_CN 缺一个 key（直接修改内部字典）
        i18n._translations["zh_CN"].pop("tray", None)
        # tr 应该回退到 en
        result = i18n.tr("tray.menu_exit")
        assert result == "Exit"


# ---------------------------------------------------------------------------
# 嵌套 dotted key 解析
# ---------------------------------------------------------------------------

class TestResolve:
    def test_nested_dict(self):
        d = {"a": {"b": {"c": "leaf"}}}
        assert i18n._resolve(d, "a.b.c") == "leaf"

    def test_missing_intermediate(self):
        d = {"a": {"b": "leaf"}}
        assert i18n._resolve(d, "a.x.c") is None

    def test_missing_top(self):
        d = {"a": "leaf"}
        assert i18n._resolve(d, "x") is None

    def test_value_is_not_dict_at_intermediate(self):
        d = {"a": "leaf"}
        assert i18n._resolve(d, "a.b") is None
