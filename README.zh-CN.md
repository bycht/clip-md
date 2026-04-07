# ClipMD

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-lightgrey) [![Release](https://img.shields.io/github/v/release/fluten/ClipMD)](https://github.com/fluten/ClipMD/releases) [![License](https://img.shields.io/badge/License-MIT-green)](./LICENSE)

跨平台系统托盘工具，自动检测剪贴板内容，鼠标旁弹出气泡一键保存为 `.md` 文件。支持 Windows 和 macOS。

**[English](README.md) · [繁體中文](README.zh-TW.md)**

## 功能

- **剪贴板监听** — 事件驱动，零轮询，不占 CPU
- **鼠标旁气泡** — 检测到内容后在鼠标旁弹出 `M↓` 小图标，左键点击即保存
- **智能文件名** — 基于 jieba 分词自动提取 4 个关键词作为文件名（如 `检索_RAG_架构_分析.md`）
- **智能抑制** — 在 VS Code / Typora / Obsidian 等编辑器中复制时不弹气泡
- **全局快捷键** — `Ctrl+Alt+M` 强制保存当前剪贴板为 Markdown
- **系统托盘** — 右键菜单管理保存路径、暂停监听、开机自启等
- **高 DPI 适配** — 支持 4K 屏幕和各种缩放比例
- **深色/浅色主题** — 自动跟随系统主题（Windows / macOS）

## 安装

### 方式一：下载可执行文件（推荐）

从 [Releases](https://github.com/fluten/ClipMD/releases) 页面下载：

| 平台 | 文件 | 说明 |
|------|------|------|
| Windows | `ClipMD.exe` | 双击运行 |
| macOS | `ClipMD-macOS` | 下载后执行 `chmod +x ClipMD-macOS`，然后双击或终端运行 |

### 方式二：从源码运行

```bash
git clone https://github.com/fluten/ClipMD.git
cd ClipMD
pip install -r requirements.txt
python main.py
```

> macOS 用户无需安装 `pywin32`，其余依赖相同。

## 使用

1. 首次启动会弹出欢迎窗口，选择文件保存路径
2. 复制任意文本后，鼠标旁会弹出 `M↓` 小图标
3. **左键点击** 图标即保存为 `.md` 文件，图标变绿色 `✓` 表示成功
4. **右键点击** 图标或 **3 秒不操作** 则忽略
5. 右键系统托盘图标可以：
   - 设置/打开保存文件夹
   - 查看最近未保存的内容
   - 暂停/恢复监听
   - 设置开机自启

### 文件命名

保存的文件使用关键词自动命名，三级 fallback 保障：

1. 提取 4 个关键词拼接：`检索_RAG_架构_分析.md`
2. 提取不出关键词时退化为正文前 10 字
3. 前 10 字也为空时退化为时间戳：`20260404_143022.md`

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl+Alt+M` | 强制保存当前剪贴板为 .md |

> macOS 上全局快捷键需要在系统偏好设置中授予辅助功能权限。

## 从源码打包

**Windows：**
```bash
pip install pyinstaller
pyinstaller ClipMD.spec --clean -y
```

**macOS：**
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --collect-data jieba --name ClipMD main.py
```

生成的可执行文件在 `dist/` 目录下。

## 系统要求

| 平台 | 要求 |
|------|------|
| Windows | Windows 10 / 11 |
| macOS | macOS 12 Monterey 及以上 |

下载可执行文件无需安装 Python，已包含所有运行时。

## 技术栈

- Python 3.10+ / PyQt6 / jieba
- 平台专属：pywin32（Windows）、fcntl（macOS/Linux）
- GitHub Actions 自动构建双平台
- PyInstaller 打包

## 版本记录

### v1.2.0 (2026-04-07)
- i18n 国际化：新增英文 / 简体中文 / 繁体中文三语支持
- 首次启动自动跟随系统语言
- 托盘菜单 Language 子菜单可手动切换（重启后生效）
- 新增 `README.zh-TW.md` 繁体中文文档

### v1.1.0 (2026-04-04)
- 新增 macOS 支持，新增 `platform_utils` 平台抽象层
- GitHub Actions CI 推 tag 自动构建 Windows + macOS 双平台
- README 国际化：英文版作为默认，中文版移至 `README.zh-CN.md`

### v1.0.1 (2026-04-04)
- 智能关键词文件名：基于 jieba 分词自动提取 4 个关键词拼接
- 三级 fallback：关键词 → 正文前 10 字 → 时间戳
- 自动去噪：过滤 Markdown 符号、对话废话前缀、URL、emoji
- 文件名清洗：移除非法字符、50 字符截断、连续下划线合并

### v1.0.0 (2026-04-04)
- 剪贴板监听，鼠标旁弹出气泡一键保存为 `.md`
- 智能抑制：在 VS Code / Typora / Obsidian 等编辑器中复制时不弹气泡
- 全局快捷键 `Ctrl+Alt+M` 强制保存
- 系统托盘常驻，右键菜单管理设置
- 深色 / 浅色主题自动跟随系统、高 DPI 适配、开机自启
