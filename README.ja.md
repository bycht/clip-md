<div align="center">

# 📎 clip-md

### *大切なものをコピー。ワンクリックでMarkdownとして保存。*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-インストール)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-インストール)
[![Local Processing](https://img.shields.io/badge/Processing-local-0D9488)](#-プライバシーと安全性)

<br>

<table>
<tr><td align="left">

💬 &nbsp;役立つAIの回答をコピーしたのに、タブやクリップボード履歴の中で見失っていませんか？<br>
📝 &nbsp;毎回エディターを開き、ファイルを作成し、フォルダーを選び、名前を付ける作業に疲れていませんか？<br>
🧠 &nbsp;集中を途切れさせずに、調査メモ、技術解説、役立つスニペットを整理して残したくありませんか？

</td></tr>
</table>

### ✨ clip-mdは、コピーしたテキストをスマートなファイル名のローカルMarkdownアーカイブに変換します。

AIの回答 · 調査メモ · コード解説 · 保存しておきたいあらゆるテキスト

**コピー → `M↓`が表示 → クリック → スマートなファイル名 → `.md`として保存**

<br>

[📣 新着情報](#-新着情報) · [⚡ インストール](#-インストール) · [🚀 使い方](#-使い方) · [✨ デモ](#-デモ) · [🧠 ファイル名](#-スマートなファイル名) · [🔧 機能](#-機能) · [📂 構成](#-プロジェクト構成) · [📌 注意事項](#-注意事項)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 新着情報

### v1.2.0 — clip-mdが3言語に対応

English · 简体中文 · 繁體中文

- 言語設定が`auto`のとき、システム言語を検出します。
- トレイメニューから言語を切り替え、再起動後に反映します。
- GitHub ActionsからWindows版とmacOS版のスタンドアロンビルドを公開します。

[最新リリース](https://github.com/bycht/clip-md/releases/latest)をご覧ください。

---

## 🧩 コピーできるあらゆるテキストに対応

clip-mdはクリップボード上の空ではないプレーンテキストを監視するため、ブラウザー、AIアシスタント、ほとんどのアプリで動作します。操作を妨げにくくするため、一部のWindowsエディタープロセスは初期設定で抑制されます。

| 内容 | 例 | 保存結果 |
|------|----|----------|
| 💬 **AIの回答** | ChatGPT、Claude、DeepSeek、その他のアプリからコピーしたテキスト | UTF-8の`.md`ファイル |
| 🔬 **調査メモ** | 抜粋、インタビューメモ、読書のハイライト | UTF-8の`.md`ファイル |
| 💻 **技術コンテンツ** | コード解説、リスト、Markdownテキスト | UTF-8の`.md`ファイル |
| 📝 **プレーンテキスト** | 保存しておきたい空ではないクリップボードテキスト | UTF-8の`.md`ファイル |

元のクリップボードテキストは、HTML変換、画像抽出、クラウド処理を行わず、そのままディスクへ書き込まれます。

---

## ⚡ インストール

最新のスタンドアロンビルドをダウンロードしてください。

| プラットフォーム | ダウンロード | 初回起動 |
|------------------|--------------|----------|
| Windows x86-64 | [**Windows版をダウンロード**](https://github.com/bycht/clip-md/releases/latest) | Windows実行ファイルをダウンロードしてダブルクリックします。SmartScreenに未署名アプリの警告が表示される場合があります |
| macOS Apple Silicon | [**macOS版をダウンロード**](https://github.com/bycht/clip-md/releases/latest) | macOSバイナリをダウンロードし、実行権限を付与します。Gatekeeperが警告またはブロックする場合があります |

ビルド済みファイルはスタンドアロン実行ファイルで、Pythonは不要です。

macOS版をダウンロードしたら、ダウンロードフォルダーでターミナルを開き、`chmod +x`で実行権限を付与してから起動してください。

> 現在のmacOSリリースファイルはアドホック署名で、公証されておらず、プロジェクト独自のアイコンと翻訳アセットの一部が含まれていません。リポジトリ内の全アセットが必要な場合は、ソースから実行してください。

<details>
<summary><b>🛠 ソースから実行</b></summary>

<br>

現在のリポジトリをクローンします。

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

## 🚀 使い方

基本の流れはシンプルです。

```text
コピー → M↓が表示 → クリック → ✓ → Markdownとして保存
```

| 操作 | 結果 |
|------|------|
| 空ではないテキストをコピー | カーソルのそばに`M↓`バブルが表示されます |
| `M↓`を左クリック | クリップボードのテキストをローカルの`.md`ファイルとして保存します |
| 緑色の`✓`を左クリック | 成功バブルが表示されている間に、保存したファイルを開きます |
| バブルを右クリック | すぐに閉じます |
| バブルにカーソルを合わせる | 自動非表示タイマーを一時停止します |
| 3秒待つ | バブルが自動的にフェードアウトします |
| `Ctrl+Alt+M`を押す | ホットキーが使用可能な場合、現在のクリップボードを強制保存します |

初回起動時に保存フォルダーを選ぶか、Documentsディレクトリ内に作成される初期設定のサブフォルダーを使用します。

### システムトレイ

| トレイ操作 | 動作 |
|------------|------|
| トレイアイコンを左クリック | 保存フォルダーを開きます |
| 保存フォルダーを設定／開く | 保存先を変更または開きます |
| 最近の未保存項目 | 現在のセッションで直近に検出した項目を最大5件保持します |
| 一時停止／再開 | クリップボードをきっかけとするバブルを停止または再開します |
| スタートアップ時に起動 | 現在のユーザーのスタートアップ登録を切り替えます |
| 言語 | 再起動後にEnglish／简体中文／繁體中文へ切り替えます |
| 終了 | clip-mdを閉じ、ホットキーの登録を解除します |

---

## ✨ デモ

ブラウザーやAIアシスタントから次のテキストをコピーする場面を想像してください。

```markdown
# Retrieval-Augmented Generation

RAG combines retrieval, context assembly, and generation to ground model output.
```

clip-mdなら操作は簡潔です。

```text
Clipboard  ❯ Retrieval-Augmented Generation...
clip-md    ❯ M↓
Click      ❯ ✓
Saved      ❯ 選択したフォルダーにスマートなファイル名の.mdファイル
```

この例で生成されるファイル名は次のようになります。

```text
Retrieval_Generation_Augmented_RAG.md
```

実際の単語はコピーしたテキストによって変わります。既存ファイルは保持され、同名の場合は`_1`、`_2`のように連番が付きます。

---

## 🧠 スマートなファイル名

clip-mdは3段階のフォールバックを使用します。

| 優先度 | 方法 | 例 |
|--------|------|----|
| 1 | 先頭500文字から中国語または英語のキーワードを最大4個抽出 | `检索_RAG_架构_分析.md` |
| 2 | 整形した本文の先頭10文字を使用 | `RetrievalA.md` |
| 3 | タイムスタンプを使用 | `20260404_143022.md` |

キーワード抽出では、一般的なつなぎ表現、URL、ファイルパス、絵文字、Markdown構文、ストップワード、一般的なコードキーワードを除外します。

選択されたすべてのファイル名には、次の整形が適用されます。

- Windowsのファイル名で使用できない文字を削除
- 連続するアンダースコアをまとめ、名前を50文字以内に制限
- 既存ファイルを上書きせず、`_1`、`_2`以降の番号を追加

---

## 🔧 機能

| 基本の流れ | 集中を維持 | デスクトップネイティブ |
|------------|------------|------------------------|
| カーソルそばの保存バブル | イベント駆動のクリップボード監視 | Windows版とmacOS版 |
| ワンクリックでUTF-8 Markdown保存 | 一部のエディタープロセスを抑制 | システムトレイ操作 |
| スマートなキーワードファイル名 | 重複コンテンツの保護 | システムのダーク／ライトテーマ |
| 3段階のファイル名フォールバック | セッション内だけの最近の項目キュー | 高DPI対応の配置 |
| 利用可能な場合のグローバルホットキー | 監視の一時停止／再開 | スタートアップ時に起動 |
| 同名ファイルの保護 | 非同期ファイル書き込み | 3つのUI言語 |

### 🔒 プライバシーと安全性

| 項目 | 動作 |
|------|------|
| クリップボード処理 | ローカルで実行され、外部API、テレメトリー、アップロード、自動更新クライアントは使用しません |
| 保存 | バブルのクリック、最近の項目の選択、または明示的なホットキー操作の後に実行されます |
| ファイル内容 | 元のクリップボードテキストをBOMなしUTF-8で書き込みます |
| 既存ファイル | 上書きせず、同名の場合は数字の接尾辞を付けます |
| 最近の項目 | 最大5件をメモリに保持し、アプリ終了時に消去します |
| ログ | クリップボードテキストを記録せず、操作とファイル名を記録します |
| 設定 | OS標準のユーザー別アプリケーションデータ保存場所に格納されます |

---

## 📂 プロジェクト構成

```text
clip-md/
├── main.py                     # アプリケーションのエントリーポイント
├── clipboard_monitor.py        # イベント駆動のクリップボード監視
├── bubble_widget.py            # カーソルそばの保存バブル
├── file_saver.py               # 非同期UTF-8ライター
├── filename_generator.py       # ファイル名のフォールバック
├── keyword_extractor.py        # 中国語と英語のキーワード抽出
├── tray_manager.py             # トレイメニューとグローバルホットキー
├── config_manager.py           # ローカル設定
├── platform_utils.py           # Windows／macOS連携
├── signal_bus.py               # 共有Qtシグナル
├── i18n.py                     # 言語ルーティング
├── translations/               # en／zh_CN／zh_TW
├── assets/                     # トレイアイコンと状態アイコン
├── test_*.py                   # 自動テスト
└── .github/workflows/          # タグ付きリリースのビルド
```

各モジュールはQtシグナルバスを介して連携し、クリップボード監視、UI、ファイル書き込み、トレイ動作を個別にテストできます。

---

## 🏗 ソースからビルド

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

ビルド出力は`dist/`に書き込まれます。タグを付けたpushにより、リポジトリのWindows版とmacOS版のリリースワークフローが実行されます。

---

## 📌 注意事項

- 現在公開されている対象はWindowsとmacOS Apple Siliconです。
- クリップボード処理の対象はプレーンテキストです。画像、ファイル、HTMLからMarkdownへの変換、リッチテキスト抽出は現在の対象外です。
- 初期設定の抑制リストには、VS Code、Typora、Obsidian、MarkTextのWindowsプロセス名が使われています。macOSでは動作が異なります。
- macOSではグローバルホットキーにアクセシビリティ権限が必要な場合があります。ホットキーの登録に失敗してもアプリは動作を続けます。
- Windows実行ファイルは未署名です。macOSビルドはアドホック署名で、公証されていません。SmartScreenまたはGatekeeperが確認を求める場合があります。
- 現在のリリースワークフローとv1.2.0のmacOSパッケージには、プロジェクト独自のアイコンと翻訳アセットの一部が含まれていません。ソース実行ではリポジトリ内の全アセットを利用できます。

---

## 🗓 変更履歴

| バージョン | 日付 | 主な内容 |
|------------|------|----------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | English、簡体字中国語、繁体字中国語、システム言語の検出、トレイの言語切り替え |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | macOSプラットフォーム層と2プラットフォーム向けリリースワークフロー |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | スマートなキーワードファイル名、ノイズ除去、整形、重複処理 |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | クリップボード監視、カーソルそばのバブル、トレイメニュー、グローバルホットキー |

公開済みの全ビルドは[Releasesページ](https://github.com/bycht/clip-md/releases)で確認できます。

---

<div align="center">

**残しておく価値のあるアイデアのために。**

<br>

**MIT License** © [bycht](https://github.com/bycht)

</div>
