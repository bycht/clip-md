<div align="center">

# 📎 clip-md

### *중요한 내용을 복사하고, 한 번의 클릭으로 Markdown으로 저장하세요.*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-설치)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-설치)
[![Local Processing](https://img.shields.io/badge/Processing-local-0D9488)](#-개인정보-보호와-안전)

<br>

<table>
<tr><td align="left">

💬 &nbsp;유용한 AI 답변을 복사한 뒤 탭과 클립보드 기록 사이에서 잃어버린 적이 있나요?<br>
📝 &nbsp;매번 편집기를 열고 파일을 만들고 폴더를 고르고 이름을 붙이는 과정이 번거로운가요?<br>
🧠 &nbsp;집중을 흐트러뜨리지 않으면서 조사 노트, 기술 설명, 유용한 코드 조각을 정리해 두고 싶나요?

</td></tr>
</table>

### ✨ clip-md는 복사한 텍스트를 똑똑한 파일 이름을 가진 로컬 Markdown 보관함으로 바꿔 줍니다.

AI 답변 · 조사 노트 · 코드 설명 · 보관할 가치가 있는 모든 텍스트

**복사 → `M↓` 표시 → 클릭 → 스마트 파일 이름 → `.md` 저장**

<br>

[📣 새로운 소식](#-새로운-소식) · [⚡ 설치](#-설치) · [🚀 사용법](#-사용법) · [✨ 데모](#-데모) · [🧠 파일 이름](#-스마트-파일-이름) · [🔧 기능](#-기능) · [📂 구조](#-프로젝트-구조) · [📌 참고 사항](#-참고-사항)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 새로운 소식

### v1.2.0 — clip-md가 세 가지 언어를 지원합니다

English · 简体中文 · 繁體中文

- 언어 설정이 `auto`일 때 시스템 언어를 감지합니다.
- 트레이 메뉴에서 언어를 바꾸며, 재시작 후 적용됩니다.
- GitHub Actions에서 Windows와 macOS용 독립 실행형 빌드를 배포합니다.

[최신 릴리스](https://github.com/bycht/clip-md/releases/latest)를 확인하세요.

---

## 🧩 복사할 수 있는 모든 텍스트와 함께 사용

clip-md는 클립보드의 비어 있지 않은 일반 텍스트를 감지하므로 브라우저, AI 어시스턴트, 대부분의 앱에서 작동합니다. 작업 방해를 줄이기 위해 일부 Windows 편집기 프로세스는 기본적으로 감지 대상에서 제외됩니다.

| 콘텐츠 | 예시 | 저장 결과 |
|--------|------|-----------|
| 💬 **AI 답변** | ChatGPT, Claude, DeepSeek 또는 다른 앱에서 복사한 텍스트 | UTF-8 `.md` 파일 |
| 🔬 **조사 노트** | 발췌문, 인터뷰 노트, 읽은 내용의 하이라이트 | UTF-8 `.md` 파일 |
| 💻 **기술 콘텐츠** | 코드 설명, 목록, Markdown 텍스트 | UTF-8 `.md` 파일 |
| 📝 **일반 텍스트** | 보관할 가치가 있는 비어 있지 않은 클립보드 텍스트 | UTF-8 `.md` 파일 |

HTML 변환, 이미지 추출, 클라우드 처리 없이 원본 클립보드 텍스트를 그대로 디스크에 기록합니다.

---

## ⚡ 설치

최신 독립 실행형 빌드를 다운로드하세요.

| 플랫폼 | 다운로드 | 첫 실행 |
|--------|----------|---------|
| Windows x86-64 | [**Windows 다운로드**](https://github.com/bycht/clip-md/releases/latest) | Windows 실행 파일을 다운로드하고 더블 클릭하세요. SmartScreen에서 서명되지 않은 앱 경고를 표시할 수 있습니다 |
| macOS Apple Silicon | [**macOS 다운로드**](https://github.com/bycht/clip-md/releases/latest) | macOS 바이너리를 다운로드하고 실행 권한을 부여하세요. Gatekeeper에서 경고하거나 실행을 차단할 수 있습니다 |

사전 빌드 파일은 독립 실행형 파일이며 Python이 필요하지 않습니다.

macOS 빌드를 다운로드한 뒤 다운로드 폴더에서 터미널을 열고 `chmod +x`로 실행 권한을 부여한 다음 실행하세요.

> 현재 macOS 릴리스 파일에는 애드혹 서명이 적용되어 있고 공증되지 않았으며, 프로젝트 소유의 일부 아이콘과 번역 애셋이 포함되지 않습니다. 저장소의 전체 애셋이 필요하면 소스에서 실행하세요.

<details>
<summary><b>🛠 소스에서 실행</b></summary>

<br>

현재 저장소를 복제하세요.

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

## 🚀 사용법

핵심 흐름은 간단합니다.

```text
복사 → M↓ 표시 → 클릭 → ✓ → Markdown 저장
```

| 동작 | 결과 |
|------|------|
| 비어 있지 않은 텍스트 복사 | 커서 옆에 `M↓` 말풍선이 나타납니다 |
| `M↓` 왼쪽 클릭 | 클립보드 텍스트를 로컬 `.md` 파일로 저장합니다 |
| 초록색 `✓` 왼쪽 클릭 | 성공 말풍선이 표시되는 동안 저장된 파일을 엽니다 |
| 말풍선 오른쪽 클릭 | 즉시 닫습니다 |
| 말풍선 위에 마우스 올리기 | 자동 닫기 타이머를 일시 중지합니다 |
| 3초 기다리기 | 말풍선이 자동으로 사라집니다 |
| `Ctrl+Alt+M` 누르기 | 단축키를 사용할 수 있을 때 현재 클립보드를 강제로 저장합니다 |

처음 실행할 때 저장 폴더를 선택하거나 Documents 디렉터리에 생성되는 기본 하위 폴더를 사용하세요.

### 시스템 트레이

| 트레이 동작 | 수행 내용 |
|-------------|-----------|
| 트레이 아이콘 왼쪽 클릭 | 저장 폴더를 엽니다 |
| 저장 폴더 설정／열기 | 저장 위치를 변경하거나 엽니다 |
| 최근 미저장 항목 | 현재 세션에서 최근 감지된 항목을 최대 5개 유지합니다 |
| 일시 중지／재개 | 클립보드로 작동하는 말풍선을 중지하거나 다시 시작합니다 |
| 시작할 때 실행 | 현재 사용자의 시작 프로그램 등록을 전환합니다 |
| 언어 | 재시작 후 English／简体中文／繁體中文으로 전환합니다 |
| 종료 | clip-md를 닫고 단축키 등록을 해제합니다 |

---

## ✨ 데모

브라우저나 AI 어시스턴트에서 다음 텍스트를 복사한다고 가정해 보세요.

```markdown
# Retrieval-Augmented Generation

RAG combines retrieval, context assembly, and generation to ground model output.
```

clip-md는 상호작용을 간결하게 유지합니다.

```text
Clipboard  ❯ Retrieval-Augmented Generation...
clip-md    ❯ M↓
Click      ❯ ✓
Saved      ❯ 선택한 폴더에 스마트 파일 이름의 .md 파일
```

이 예시에서 생성되는 파일 이름은 다음과 같습니다.

```text
Retrieval_Generation_Augmented_RAG.md
```

정확한 단어는 복사한 텍스트에 따라 달라집니다. 기존 파일은 유지되며, 이름이 중복되면 `_1`, `_2`와 같은 번호가 붙습니다.

---

## 🧠 스마트 파일 이름

clip-md는 세 단계의 대체 방식을 사용합니다.

| 우선순위 | 방식 | 예시 |
|----------|------|------|
| 1 | 처음 500자에서 중국어 또는 영어 키워드를 최대 4개 추출 | `检索_RAG_架构_分析.md` |
| 2 | 정리한 본문의 처음 10자 사용 | `RetrievalA.md` |
| 3 | 타임스탬프 사용 | `20260404_143022.md` |

키워드를 추출할 때 일반적인 군더더기 표현, URL, 파일 경로, 이모지, Markdown 문법, 불용어, 일반적인 코드 키워드를 제외합니다.

선택된 모든 파일 이름은 다음과 같이 정리됩니다.

- Windows 파일 이름에서 사용할 수 없는 문자 제거
- 반복된 밑줄을 합치고 이름을 50자로 제한
- 기존 파일을 덮어쓰지 않고 `_1`, `_2`와 이후 번호 추가

---

## 🔧 기능

| 핵심 흐름 | 집중 유지 | 데스크톱 네이티브 |
|-----------|-----------|-------------------|
| 커서 옆 저장 말풍선 | 이벤트 기반 클립보드 감지 | Windows와 macOS 빌드 |
| 한 번의 클릭으로 UTF-8 Markdown 저장 | 일부 편집기 프로세스 감지 제외 | 시스템 트레이 제어 |
| 스마트 키워드 파일 이름 | 중복 콘텐츠 보호 | 시스템 다크／라이트 테마 |
| 세 단계 파일 이름 대체 방식 | 세션에만 유지되는 최근 항목 목록 | 고해상도 화면 위치 조정 |
| 사용 가능할 때 전역 단축키 | 감지 일시 중지／재개 | 시작할 때 실행 |
| 중복 파일 이름 보호 | 비동기 파일 쓰기 | 세 가지 UI 언어 |

### 🔒 개인정보 보호와 안전

| 항목 | 동작 |
|------|------|
| 클립보드 처리 | 로컬에서 실행되며 외부 API, 텔레메트리, 업로드, 자동 업데이트 클라이언트를 사용하지 않습니다 |
| 저장 | 말풍선 클릭, 최근 항목 선택 또는 명시적인 단축키 동작 후에 실행됩니다 |
| 파일 내용 | 원본 클립보드 텍스트를 BOM 없는 UTF-8로 기록합니다 |
| 기존 파일 | 덮어쓰지 않으며 이름이 중복되면 숫자 접미사를 붙입니다 |
| 최근 항목 | 최대 5개를 메모리에 유지하고 앱 종료 시 삭제합니다 |
| 로그 | 클립보드 텍스트를 기록하지 않고 동작과 파일 이름을 기록합니다 |
| 설정 | 운영 체제의 표준 사용자별 애플리케이션 데이터 위치에 저장됩니다 |

---

## 📂 프로젝트 구조

```text
clip-md/
├── main.py                     # 애플리케이션 진입점
├── clipboard_monitor.py        # 이벤트 기반 클립보드 감시기
├── bubble_widget.py            # 커서 옆 저장 말풍선
├── file_saver.py               # 비동기 UTF-8 작성기
├── filename_generator.py       # 파일 이름 대체 방식
├── keyword_extractor.py        # 중국어와 영어 키워드 추출
├── tray_manager.py             # 트레이 메뉴와 전역 단축키
├── config_manager.py           # 로컬 설정
├── platform_utils.py           # Windows／macOS 연동
├── signal_bus.py               # 공유 Qt 신호
├── i18n.py                     # 언어 라우팅
├── translations/               # en／zh_CN／zh_TW
├── assets/                     # 트레이와 상태 아이콘
├── test_*.py                   # 자동화 테스트
└── .github/workflows/          # 태그 릴리스 빌드
```

모듈은 Qt 신호 버스를 통해 통신하므로 클립보드 감지, UI, 파일 쓰기, 트레이 동작을 각각 독립적으로 테스트할 수 있습니다.

---

## 🏗 소스에서 빌드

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

빌드 결과는 `dist/`에 기록됩니다. 태그가 지정된 push는 저장소의 Windows 및 macOS 릴리스 워크플로를 실행합니다.

---

## 📌 참고 사항

- 현재 배포 대상은 Windows와 macOS Apple Silicon입니다.
- 클립보드 처리는 일반 텍스트를 대상으로 합니다. 이미지, 파일, HTML에서 Markdown으로의 변환, 서식 있는 텍스트 추출은 현재 범위에 포함되지 않습니다.
- 기본 제외 목록은 VS Code, Typora, Obsidian, MarkText의 Windows 프로세스 이름을 사용합니다. macOS에서는 동작이 다릅니다.
- macOS에서는 전역 단축키에 손쉬운 사용 권한이 필요할 수 있습니다. 단축키 등록에 실패해도 앱은 계속 실행됩니다.
- Windows 실행 파일은 서명되지 않았습니다. macOS 빌드는 애드혹 서명이 적용되어 있고 공증되지 않았습니다. SmartScreen 또는 Gatekeeper에서 확인을 요청할 수 있습니다.
- 현재 릴리스 워크플로와 v1.2.0 macOS 패키지에는 프로젝트 소유의 일부 아이콘과 번역 애셋이 포함되지 않습니다. 소스 모드에서는 저장소의 전체 애셋을 사용할 수 있습니다.

---

## 🗓 변경 기록

| 버전 | 날짜 | 주요 내용 |
|------|------|-----------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | English, 중국어 간체, 중국어 번체, 시스템 언어 감지, 트레이 언어 전환 |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | macOS 플랫폼 계층과 두 플랫폼용 릴리스 워크플로 |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | 스마트 키워드 파일 이름, 노이즈 제거, 정리, 중복 처리 |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | 클립보드 감지, 커서 옆 말풍선, 트레이 메뉴, 전역 단축키 |

배포된 모든 빌드는 [Releases 페이지](https://github.com/bycht/clip-md/releases)에서 확인할 수 있습니다.

---

<div align="center">

**보관할 가치가 있는 아이디어를 위해.**

<br>

**MIT License** © [bycht](https://github.com/bycht)

</div>
