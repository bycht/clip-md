<div align="center">

# 📎 clip-md

### *複製值得留下的內容，一鍵儲存為 Markdown。*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-安裝)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-安裝)
[![Local Processing](https://img.shields.io/badge/Processing-local-0D9488)](#-隱私與安全)

<br>

<table>
<tr><td align="left">

💬 &nbsp;複製了一段實用的 AI 回覆，後來卻淹沒在眾多分頁和剪貼簿紀錄中？<br>
📝 &nbsp;厭倦每次都要開啟編輯器、建立檔案、選擇資料夾，再替檔案命名？<br>
🧠 &nbsp;想整理研究筆記、技術說明與實用片段，同時保持專注？

</td></tr>
</table>

### ✨ clip-md 將複製的文字存成本機、智慧命名的 Markdown 檔案。

AI 回覆 · 研究筆記 · 程式碼說明 · 任何值得留下的文字

**複製 → 出現 `M↓` → 點擊 → 智慧檔名 → 儲存為 `.md`**

<br>

[📣 最新消息](#-最新消息) · [⚡ 安裝](#-安裝) · [🚀 使用方式](#-使用方式) · [✨ 示範](#-示範) · [🧠 智慧檔名](#-智慧檔名) · [🔧 功能](#-功能) · [📂 專案結構](#-專案結構) · [📌 注意事項](#-注意事項)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 最新消息

### v1.2.0 — clip-md 現已支援三種語言

English · 简体中文 · 繁體中文

- 語言設定為 `auto` 時，依照系統語言自動選擇介面語言。
- 可從系統匣選單切換語言，重新啟動後生效。
- 透過 GitHub Actions 發布獨立的 Windows 與 macOS 版本。

查看[最新版本](https://github.com/bycht/clip-md/releases/latest)。

---

## 🧩 適用於任何可複製的文字

clip-md 會在剪貼簿層級監聽非空白純文字，因此可跨瀏覽器、AI 助理與大多數應用程式使用。為減少干擾，預設會抑制部分 Windows 編輯器處理程序。

| 內容 | 範例 | 儲存結果 |
|------|------|----------|
| 💬 **AI 回覆** | 從 ChatGPT、Claude、DeepSeek 或其他應用程式複製的文字 | UTF-8 `.md` 檔案 |
| 🔬 **研究筆記** | 摘錄、訪談筆記、閱讀重點 | UTF-8 `.md` 檔案 |
| 💻 **技術內容** | 程式碼說明、清單、Markdown 文字 | UTF-8 `.md` 檔案 |
| 📝 **純文字** | 任何值得留下的非空白剪貼簿文字 | UTF-8 `.md` 檔案 |

原始剪貼簿文字會直接寫入磁碟，不進行 HTML 轉換、圖片擷取或雲端處理。

---

## ⚡ 安裝

下載最新的獨立版本：

| 平台 | 下載 | 首次啟動 |
|------|------|----------|
| Windows x86-64 | [**下載 Windows 版本**](https://github.com/bycht/clip-md/releases/latest) | 下載 Windows 執行檔後按兩下執行；SmartScreen 可能顯示未簽章應用程式警告 |
| macOS Apple Silicon | [**下載 macOS 版本**](https://github.com/bycht/clip-md/releases/latest) | 下載 macOS 二進位檔並授予執行權限；Gatekeeper 可能提示或阻擋執行 |

預先編譯版本為獨立執行檔，無需安裝 Python。

下載 macOS 版本後，請在下載資料夾開啟終端機，透過 `chmod +x` 為該檔案授予執行權限，再啟動程式。

> 目前的 macOS Release 檔案採用 ad-hoc 簽章，尚未通過 Apple 公證，並缺少部分專案自有圖示與翻譯資源。若需要完整的儲存庫資源，請從原始碼執行。

<details>
<summary><b>🛠 從原始碼執行</b></summary>

<br>

複製目前的儲存庫：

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

## 🚀 使用方式

核心流程刻意保持簡潔：

```text
複製 → 出現 M↓ → 點擊 → ✓ → Markdown 已儲存
```

| 操作 | 結果 |
|------|------|
| 複製非空白文字 | 游標旁出現 `M↓` 氣泡 |
| 左鍵點擊 `M↓` | 將剪貼簿文字儲存為本機 `.md` 檔案 |
| 左鍵點擊綠色 `✓` | 在成功氣泡仍顯示時開啟已儲存的檔案 |
| 右鍵點擊氣泡 | 立即關閉氣泡 |
| 將游標停在氣泡上 | 暫停自動關閉計時器 |
| 等待 3 秒 | 氣泡自動淡出 |
| 按下 `Ctrl+Alt+M` | 快捷鍵可用時，強制儲存目前的剪貼簿內容 |

首次啟動時，請選擇儲存資料夾，或沿用應用程式在「文件」資料夾中建立的預設子資料夾。

### 系統匣

| 系統匣操作 | 功能 |
|------------|------|
| 左鍵點擊系統匣圖示 | 開啟儲存資料夾 |
| 設定／開啟儲存資料夾 | 變更或開啟儲存位置 |
| 最近未儲存 | 在目前執行期間保留最近偵測到的最多 5 筆內容 |
| 暫停／繼續 | 停止或繼續顯示剪貼簿觸發的氣泡 |
| 登入時啟動 | 切換目前使用者的開機啟動項目 |
| 語言 | 重新啟動後切換 English／简体中文／繁體中文 |
| 結束 | 關閉 clip-md 並取消註冊快捷鍵 |

---

## ✨ 示範

假設你從瀏覽器或 AI 助理複製了以下文字：

```markdown
# Retrieval-Augmented Generation

RAG combines retrieval, context assembly, and generation to ground model output.
```

clip-md 讓整個操作維持精簡：

```text
Clipboard  ❯ Retrieval-Augmented Generation...
clip-md    ❯ M↓
Click      ❯ ✓
Saved      ❯ a smart-named .md file in your chosen folder
```

產生的檔名可能如下：

```text
Retrieval_Generation_Augmented_RAG.md
```

實際用詞取決於複製的文字。現有檔案會完整保留；檔名重複時會附加 `_1`、`_2`，依此類推。

---

## 🧠 智慧檔名

clip-md 採用三層備援流程：

| 優先順序 | 策略 | 範例 |
|----------|------|------|
| 1 | 從前 500 個字元擷取最多 4 個中英文關鍵字 | `檢索_RAG_架構_分析.md` |
| 2 | 使用清理後內容的前 10 個字元 | `RetrievalA.md` |
| 3 | 使用時間戳記 | `20260404_143022.md` |

擷取關鍵字時，clip-md 會過濾常見贅詞、網址、檔案路徑、表情符號、Markdown 語法、停用詞與常見程式碼關鍵字。

選定檔名後，還會統一：

- 移除 Windows 檔名禁止使用的字元
- 合併重複的底線，並將檔名限制在 50 個字元內
- 若檔案已存在，附加 `_1`、`_2` 與後續編號，同時保留原檔

---

## 🔧 功能

| 核心流程 | 保持專注 | 原生桌面體驗 |
|----------|----------|--------------|
| 游標旁儲存氣泡 | 事件驅動的剪貼簿監聽 | Windows 與 macOS 執行檔 |
| 一鍵儲存 UTF-8 Markdown | 抑制指定編輯器處理程序 | 系統匣控制項 |
| 智慧關鍵字檔名 | 避免重複內容 | 跟隨系統深色／淺色主題 |
| 三層檔名備援 | 僅限目前執行期間的最近項目 | 高 DPI 定位 |
| 全域快捷鍵可用時支援 | 暫停／繼續監聽 | 登入時啟動 |
| 避免覆寫同名檔案 | 非同步寫入檔案 | 三種介面語言 |

### 🔒 隱私與安全

| 項目 | 行為 |
|------|------|
| 剪貼簿處理 | 全程在本機執行；未使用外部 API、遙測、上傳或自動更新用戶端 |
| 儲存 | 點擊氣泡、選擇最近未儲存項目或明確使用快捷鍵後執行 |
| 檔案內容 | 以 UTF-8、無 BOM 格式寫入原始剪貼簿文字 |
| 現有檔案 | 保留原檔；檔名重複時附加數字後綴 |
| 最近項目 | 最多在記憶體中保留 5 筆，應用程式結束時清除 |
| 記錄 | 記錄操作與檔名，不記錄剪貼簿文字 |
| 設定 | 儲存在作業系統標準的使用者層級應用程式資料位置 |

---

## 📂 專案結構

```text
clip-md/
├── main.py                     # 應用程式進入點
├── clipboard_monitor.py        # 事件驅動的剪貼簿監聽器
├── bubble_widget.py            # 游標旁儲存氣泡
├── file_saver.py               # 非同步 UTF-8 寫入器
├── filename_generator.py       # 檔名備援流程
├── keyword_extractor.py        # 中英文關鍵字擷取
├── tray_manager.py             # 系統匣選單與全域快捷鍵
├── config_manager.py           # 本機設定
├── platform_utils.py           # Windows／macOS 整合
├── signal_bus.py               # 共用 Qt 訊號
├── i18n.py                     # 語言路由
├── translations/               # en／zh_CN／zh_TW
├── assets/                     # 系統匣與狀態圖示
├── test_*.py                   # 自動化測試
└── .github/workflows/          # 版本標籤觸發的發布建置
```

各模組透過 Qt 訊號匯流排通訊，讓剪貼簿監聽、介面、檔案寫入與系統匣行為都能獨立測試。

---

## 🏗 從原始碼建置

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

建置輸出會寫入 `dist/`。推送版本標籤時，會觸發儲存庫的 Windows 與 macOS 發布工作流程。

---

## 📌 注意事項

- 目前發布的目標為 Windows 與 macOS Apple Silicon。
- 剪貼簿處理涵蓋純文字。目前不支援圖片、檔案、HTML 轉 Markdown 與富文字擷取。
- 預設抑制清單使用 VS Code、Typora、Obsidian 與 MarkText 的 Windows 處理程序名稱；macOS 上的行為有所不同。
- macOS 上的全域快捷鍵可能需要「輔助使用」權限。快捷鍵註冊失敗時，應用程式仍會繼續執行。
- Windows 執行檔未簽章。macOS 版本採用 ad-hoc 簽章，尚未通過 Apple 公證。SmartScreen 或 Gatekeeper 可能提示或阻擋執行。
- 目前的 Release 工作流程與 v1.2.0 macOS 套件仍缺少部分專案自有圖示與翻譯資源；從原始碼執行可使用完整的儲存庫資源。

---

## 🗓 版本記錄

| 版本 | 日期 | 重點 |
|------|------|------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | 英文、簡體中文、繁體中文、系統語言偵測、系統匣語言切換 |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | macOS 平台層與雙平台發布工作流程 |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | 智慧關鍵字檔名、去除雜訊、字元清理、重複檔名處理 |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | 剪貼簿監聽、游標旁氣泡、系統匣選單、全域快捷鍵 |

在 [Releases 頁面](https://github.com/bycht/clip-md/releases)查看所有已發布的版本。

---

<div align="center">

**為值得留下的想法而生。**

<br>

**MIT License** © [bycht](https://github.com/bycht)

</div>
