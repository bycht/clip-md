# ClipMD

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-lightgrey) [![Release](https://img.shields.io/github/v/release/fluten/ClipMD)](https://github.com/fluten/ClipMD/releases) [![License](https://img.shields.io/badge/License-MIT-green)](./LICENSE)

跨平臺系統托盤工具，自動檢測剪貼簿內容，滑鼠旁彈出氣泡一鍵儲存為 `.md` 檔案。支援 Windows 和 macOS。

**[English](README.md) · [简体中文](README.zh-CN.md)**

## 功能

- **剪貼簿監聽** — 事件驅動，零輪詢，不佔 CPU
- **滑鼠旁氣泡** — 檢測到內容後在滑鼠旁彈出 `M↓` 小圖示，左鍵點選即儲存
- **智慧檔名** — 基於 jieba 分詞自動提取 4 個關鍵詞作為檔名（如 `檢索_RAG_架構_分析.md`）
- **智慧抑制** — 在 VS Code / Typora / Obsidian 等編輯器中複製時不彈氣泡
- **全域快捷鍵** — `Ctrl+Alt+M` 強制儲存當前剪貼簿為 Markdown
- **系統托盤** — 右鍵選單管理儲存路徑、暫停監聽、開機自啟等
- **高 DPI 適配** — 支援 4K 螢幕和各種縮放比例
- **深色/淺色主題** — 自動跟隨系統主題（Windows / macOS）

## 安裝

### 方式一：下載可執行檔案（推薦）

從 [Releases](https://github.com/fluten/ClipMD/releases) 頁面下載：

| 平臺 | 檔案 | 說明 |
|------|------|------|
| Windows | `ClipMD.exe` | 雙擊執行 |
| macOS | `ClipMD-macOS` | 下載後執行 `chmod +x ClipMD-macOS`，然後雙擊或終端執行 |

### 方式二：從原始碼執行

```bash
git clone https://github.com/fluten/ClipMD.git
cd ClipMD
pip install -r requirements.txt
python main.py
```

> macOS 使用者無需安裝 `pywin32`，其餘依賴相同。

## 使用

1. 首次啟動會彈出歡迎視窗，選擇檔案儲存路徑
2. 複製任意文字後，滑鼠旁會彈出 `M↓` 小圖示
3. **左鍵點選** 圖示即儲存為 `.md` 檔案，圖示變綠色 `✓` 表示成功
4. **右鍵點選** 圖示或 **3 秒不操作** 則忽略
5. 右鍵系統托盤圖示可以：
   - 設定/開啟儲存資料夾
   - 檢視最近未儲存的內容
   - 暫停/恢復監聽
   - 設定開機自啟

### 檔案命名

儲存的檔案使用關鍵詞自動命名，三級 fallback 保障：

1. 提取 4 個關鍵詞拼接：`檢索_RAG_架構_分析.md`
2. 提取不出關鍵詞時退化為正文前 10 字
3. 前 10 字也為空時退化為時間戳：`20260404_143022.md`

### 快捷鍵

| 快捷鍵 | 功能 |
|--------|------|
| `Ctrl+Alt+M` | 強制儲存當前剪貼簿為 .md |

> macOS 上全域快捷鍵需要在系統偏好設定中授予輔助功能權限。

## 從原始碼打包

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

生成的可執行檔案在 `dist/` 目錄下。

## 系統要求

| 平臺 | 要求 |
|------|------|
| Windows | Windows 10 / 11 |
| macOS | macOS 12 Monterey 及以上 |

下載可執行檔案無需安裝 Python，已包含所有執行時。

## 技術棧

- Python 3.10+ / PyQt6 / jieba
- 平臺專屬：pywin32（Windows）、fcntl（macOS/Linux）
- GitHub Actions 自動構建雙平臺
- PyInstaller 打包

## 版本記錄

### v1.2.0 (2026-04-07)
- i18n 國際化：新增英文 / 簡體中文 / 繁體中文三語支援
- 首次啟動自動跟隨系統語言
- 托盤選單 Language 子選單可手動切換（重啟後生效）
- 新增 `README.zh-TW.md` 繁體中文文件

### v1.1.0 (2026-04-04)
- 新增 macOS 支援，新增 `platform_utils` 平臺抽象層
- GitHub Actions CI 推 tag 自動構建 Windows + macOS 雙平臺
- README 國際化：英文版作為預設，中文版移至 `README.zh-CN.md`

### v1.0.1 (2026-04-04)
- 智慧關鍵詞檔名：基於 jieba 分詞自動提取 4 個關鍵詞拼接
- 三級 fallback：關鍵詞 → 正文前 10 字 → 時間戳
- 自動去噪：過濾 Markdown 符號、對話廢話字首、URL、emoji
- 檔名清洗：移除非法字元、50 字元截斷、連續下劃線合併

### v1.0.0 (2026-04-04)
- 剪貼簿監聽，滑鼠旁彈出氣泡一鍵儲存為 `.md`
- 智慧抑制：在 VS Code / Typora / Obsidian 等編輯器中複製時不彈氣泡
- 全域快捷鍵 `Ctrl+Alt+M` 強制儲存
- 系統托盤常駐，右鍵選單管理設定
- 深色 / 淺色主題自動跟隨系統、高 DPI 適配、開機自啟
