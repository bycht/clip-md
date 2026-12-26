<div align="center">

# 📎 clip-md

### *复制值得留下的内容，一键保存为 Markdown。*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-安装)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-安装)
[![Local Processing](https://img.shields.io/badge/Processing-local-0D9488)](#-隐私与安全)

<br>

<table>
<tr><td align="left">

💬 &nbsp;复制了一段有用的 AI 回复，转眼却淹没在标签页和剪贴板历史里？<br>
📝 &nbsp;每次保存都要打开编辑器、新建文件、选择目录、手动命名，觉得太繁琐？<br>
🧠 &nbsp;想把研究笔记、技术解释和实用片段随手收好，同时保持专注？

</td></tr>
</table>

### ✨ clip-md 将复制的文本整理为本地 Markdown 归档，并自动生成易识别的文件名。

AI 回复 · 研究笔记 · 代码解释 · 任何值得留下的文本

**复制 → 出现 `M↓` → 点击 → 智能命名 → 保存为 `.md`**

<br>

[📣 最新动态](#-最新动态) · [⚡ 安装](#-安装) · [🚀 使用](#-使用) · [✨ 演示](#-演示) · [🧠 命名](#-智能文件名) · [🔧 功能](#-功能) · [📂 结构](#-项目结构) · [📌 注意事项](#-注意事项)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 最新动态

### v1.2.0 — clip-md 现已支持三种语言

English · 简体中文 · 繁體中文

- 语言设置为 `auto` 时，根据系统语言自动选择界面语言。
- 可在托盘菜单中切换语言，重启后生效。
- 通过 GitHub Actions 发布独立的 Windows 和 macOS 构建。

查看[最新版本](https://github.com/bycht/clip-md/releases/latest)。

---

## 🧩 适用于任何可复制的文本

clip-md 会在剪贴板层监听非空纯文本，因此可跨浏览器、AI 助手和大多数应用使用。为减少打扰，默认会抑制部分 Windows 编辑器进程。

| 内容 | 示例 | 保存结果 |
|------|------|----------|
| 💬 **AI 回复** | 从 ChatGPT、Claude、DeepSeek 或其他应用复制的文本 | UTF-8 `.md` 文件 |
| 🔬 **研究笔记** | 摘录、访谈笔记、阅读重点 | UTF-8 `.md` 文件 |
| 💻 **技术内容** | 代码解释、列表、Markdown 文本 | UTF-8 `.md` 文件 |
| 📝 **纯文本** | 任何值得保留的非空剪贴板文本 | UTF-8 `.md` 文件 |

剪贴板原文会直接写入磁盘，不进行 HTML 转换、图片提取或云端处理。

---

## ⚡ 安装

下载最新的独立构建：

| 平台 | 下载 | 首次启动 |
|------|------|----------|
| Windows x86-64 | [**下载 Windows 版本**](https://github.com/bycht/clip-md/releases/latest) | 下载 Windows 可执行文件后双击运行；SmartScreen 可能显示未签名应用警告 |
| macOS Apple Silicon | [**下载 macOS 版本**](https://github.com/bycht/clip-md/releases/latest) | 下载 macOS 二进制文件并授予执行权限；Gatekeeper 可能提示或阻止运行 |

预构建文件是独立可执行程序，无需安装 Python。

下载 macOS 构建后，请在下载目录打开终端，通过 `chmod +x` 为该文件授予执行权限，再启动程序。

> 当前 macOS Release 文件采用 ad-hoc 签名，尚未经过公证，并缺少部分项目自有图标和翻译资源。如需完整的仓库资源，请从源码运行。

<details>
<summary><b>🛠 从源码运行</b></summary>

<br>

克隆当前仓库：

```bash
git clone https://github.com/bycht/clip-md.git
cd clip-md
```

### Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py main.py
```

### macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "PyQt6>=6.6" "keyboard>=0.13" "jieba>=0.42"
python main.py
```

</details>

---

## 🚀 使用

核心流程保持极简：

```text
复制 → 出现 M↓ → 点击 → ✓ → Markdown 已保存
```

| 操作 | 结果 |
|------|------|
| 复制非空文本 | 光标旁出现 `M↓` 气泡 |
| 左键点击 `M↓` | 将剪贴板文本保存为本地 `.md` 文件 |
| 左键点击绿色 `✓` | 成功气泡仍显示时，打开已保存文件 |
| 右键点击气泡 | 立即关闭气泡 |
| 将鼠标悬停在气泡上 | 暂停自动关闭计时 |
| 等待 3 秒 | 气泡自动淡出 |
| 按 `Ctrl+Alt+M` | 快捷键可用时，强制保存当前剪贴板内容 |

首次启动时，可选择保存目录，也可保留应用在「文档」目录中创建的默认子目录。

### 系统托盘

| 托盘操作 | 功能 |
|----------|------|
| 左键点击托盘图标 | 打开保存目录 |
| 设置 / 打开保存目录 | 更改或打开目标目录 |
| 最近未保存 | 当前会话中最多保留 5 条最近检测到的内容 |
| 暂停 / 恢复 | 停止或恢复由剪贴板触发的气泡 |
| 开机自启 | 切换当前用户的启动项 |
| 语言 | 重启后切换 English / 简体中文 / 繁體中文 |
| 退出 | 关闭 clip-md 并注销全局快捷键 |

---

## ✨ 演示

假设你从浏览器或 AI 助手中复制了这段文本：

```markdown
# Retrieval-Augmented Generation

RAG combines retrieval, context assembly, and generation to ground model output.
```

clip-md 用极简流程完成保存：

```text
Clipboard  ❯ Retrieval-Augmented Generation...
clip-md    ❯ M↓
Click      ❯ ✓
Saved      ❯ a smart-named .md file in your chosen folder
```

这个示例生成的文件名为：

```text
Retrieval_Generation_Augmented_RAG.md
```

具体用词取决于复制的文本。已有文件会被保留；重名文件依次添加 `_1`、`_2` 等后缀。

---

## 🧠 智能文件名

clip-md 使用三级回退链：

| 优先级 | 策略 | 示例 |
|--------|------|------|
| 1 | 从前 500 个字符中提取最多 4 个中英文关键词 | `检索_RAG_架构_分析.md` |
| 2 | 使用清洗后的正文前 10 个字符 | `RetrievalA.md` |
| 3 | 使用时间戳 | `20260404_143022.md` |

提取关键词时，clip-md 会过滤常见套话、URL、文件路径、Emoji、Markdown 语法、停用词和常见代码关键词。

选定文件名后，还会统一：

- 移除 Windows 文件名中的非法字符
- 合并连续下划线，并将名称限制在 50 个字符内
- 遇到重名时依次添加 `_1`、`_2` 等后缀，保留已有文件

---

## 🔧 功能

| 核心流程 | 保持专注 | 桌面原生体验 |
|----------|----------|--------------|
| 鼠标旁保存气泡 | 事件驱动的剪贴板监听 | Windows 和 macOS 构建 |
| 一键保存 UTF-8 Markdown | 针对部分编辑器进程的智能抑制 | 系统托盘控制 |
| 智能关键词文件名 | 重复内容保护 | 跟随系统深色 / 浅色主题 |
| 三级文件名回退 | 仅限当前会话的最近记录 | 高 DPI 定位 |
| 可用时启用全局快捷键 | 暂停 / 恢复监听 | 开机自启 |
| 重名保护 | 异步文件写入 | 三种界面语言 |

### 🔒 隐私与安全

| 项目 | 行为 |
|------|------|
| 剪贴板处理 | 在本地运行；不使用外部 API、遥测、上传或自动更新客户端 |
| 保存 | 点击气泡、选择最近未保存项目或主动使用快捷键后执行 |
| 文件内容 | 将剪贴板原文写为无 BOM 的 UTF-8 文件 |
| 已有文件 | 不会覆盖；重名文件会添加数字后缀 |
| 最近记录 | 最多在内存中保留 5 条，应用退出后清空 |
| 日志 | 记录操作和文件名，不记录剪贴板正文 |
| 配置 | 存储在操作系统标准的当前用户应用数据目录中 |

---

## 📂 项目结构

```text
clip-md/
├── main.py                     # application entry point
├── clipboard_monitor.py        # event-driven clipboard watcher
├── bubble_widget.py            # cursor-side save bubble
├── file_saver.py               # asynchronous UTF-8 writer
├── filename_generator.py       # filename fallback chain
├── keyword_extractor.py        # Chinese and English keyword extraction
├── tray_manager.py             # tray menu and global hotkey
├── config_manager.py           # local settings
├── platform_utils.py           # Windows / macOS integrations
├── signal_bus.py               # shared Qt signals
├── i18n.py                     # language routing
├── translations/               # en / zh_CN / zh_TW
├── assets/                     # tray and state icons
├── test_*.py                   # automated tests
└── .github/workflows/          # tagged release builds
```

各模块通过 Qt 信号总线通信，让剪贴板监听、界面、文件写入和托盘行为可以独立测试。

---

## 🏗 从源码构建

### Windows

```powershell
py -m pip install -r requirements.txt pyinstaller
$spec = Get-ChildItem -Filter *.spec | Select-Object -First 1
py -m PyInstaller $spec.FullName --clean -y
```

### macOS

```bash
python -m pip install "PyQt6>=6.6" "keyboard>=0.13" "jieba>=0.42" pyinstaller
python -m PyInstaller --onefile --noconsole --collect-data jieba \
  --add-data "assets:assets" \
  --add-data "translations:translations" \
  --name clip-md main.py
```

构建产物会写入 `dist/`。推送版本标签后，仓库会触发 Windows 和 macOS 发布工作流。

---

## 📌 注意事项

- 当前发布目标为 Windows 和 macOS Apple Silicon。
- 剪贴板处理覆盖纯文本。图片、文件、HTML 转 Markdown 和富文本提取暂不在当前范围内。
- 默认抑制名单使用 VS Code、Typora、Obsidian 和 MarkText 的 Windows 进程名；macOS 上的行为会有所不同。
- macOS 上的全局快捷键可能需要辅助功能权限。快捷键注册失败时，应用仍会继续运行。
- Windows 可执行文件未签名。macOS 构建采用 ad-hoc 签名，尚未经过公证。SmartScreen 或 Gatekeeper 可能要求确认。
- 当前 Release 工作流和 v1.2.0 macOS 安装包尚未包含部分项目自有图标和翻译资源；源码模式包含完整的仓库资源。

---

## 🗓 版本记录

| 版本 | 日期 | 主要更新 |
|------|------|----------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | English、简体中文、繁體中文，系统语言检测，托盘语言切换 |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | macOS 平台层与双平台发布工作流 |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | 智能关键词文件名、去噪、清洗和重名处理 |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | 剪贴板监听、鼠标旁气泡、托盘菜单和全局快捷键 |

在 [Releases 页面](https://github.com/bycht/clip-md/releases)查看所有已发布版本。

---

<div align="center">

**为值得留下的想法而做。**

<br>

**MIT License** © [bycht](https://github.com/bycht)

</div>
