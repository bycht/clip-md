<div align="center">

# 📎 clip-md

### *Kopiere, was zählt. Speichere es mit einem Klick als Markdown.*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![Lizenz: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Sterne](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-installation)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-installation)
[![Lokale Verarbeitung](https://img.shields.io/badge/Processing-local-0D9488)](#-datenschutz-und-sicherheit)

<br>

<table>
<tr><td align="left">

💬 &nbsp;Eine nützliche KI-Antwort kopiert und dann zwischen Tabs und Zwischenablageverlauf verloren?<br>
📝 &nbsp;Keine Lust, jedes Mal einen Editor zu öffnen, eine Datei anzulegen, einen Ordner auszuwählen und einen Namen zu vergeben?<br>
🧠 &nbsp;Du möchtest Forschungsnotizen, technische Erklärungen und nützliche Ausschnitte geordnet ablegen, ohne deinen Arbeitsfluss zu unterbrechen?

</td></tr>
</table>

### ✨ clip-md macht aus kopiertem Text ein lokales Markdown-Archiv mit intelligenten Dateinamen.

KI-Antworten · Forschungsnotizen · Code-Erklärungen · jeder Text, den es sich aufzubewahren lohnt

**Kopieren → `M↓` erscheint → klicken → intelligenter Dateiname → als `.md` gespeichert**

<br>

[📣 Neuigkeiten](#-neuigkeiten) · [⚡ Installation](#-installation) · [🚀 Verwendung](#-verwendung) · [✨ Demo](#-demo) · [🧠 Benennung](#-intelligente-dateinamen) · [🔧 Funktionen](#-funktionen) · [📂 Struktur](#-projektstruktur) · [📌 Hinweise](#-hinweise)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 Neuigkeiten

### v1.2.0 — clip-md unterstützt jetzt drei Sprachen

English · 简体中文 · 繁體中文

- Erkennt die Systemsprache, solange die Spracheinstellung auf `auto` steht.
- Die Sprache lässt sich im Taskleistenmenü wechseln und wird nach einem Neustart angewendet.
- Veröffentlicht eigenständige Builds für Windows und macOS über GitHub Actions.

Sieh dir die [neueste Version](https://github.com/bycht/clip-md/releases/latest) an.

---

## 🧩 Funktioniert mit jedem kopierbaren Text

clip-md überwacht nicht leeren Klartext auf Ebene der Zwischenablage und funktioniert dadurch in Browsern, KI-Assistenten und den meisten Apps. Ausgewählte Windows-Editorprozesse werden standardmäßig unterdrückt, um Unterbrechungen zu reduzieren.

| Inhalt | Beispiele | Gespeichertes Ergebnis |
|--------|-----------|------------------------|
| 💬 **KI-Antworten** | Aus ChatGPT, Claude, DeepSeek oder einer anderen App kopierter Text | UTF-8-Datei im Format `.md` |
| 🔬 **Forschungsnotizen** | Auszüge, Interviewnotizen, Lesehervorhebungen | UTF-8-Datei im Format `.md` |
| 💻 **Technische Inhalte** | Code-Erklärungen, Listen, Markdown-Text | UTF-8-Datei im Format `.md` |
| 📝 **Klartext** | Jeder nicht leere Text aus der Zwischenablage, den es sich aufzubewahren lohnt | UTF-8-Datei im Format `.md` |

Der ursprüngliche Text aus der Zwischenablage wird ohne HTML-Konvertierung, Bildextraktion oder Cloud-Verarbeitung auf den Datenträger geschrieben.

---

## ⚡ Installation

Lade den neuesten eigenständigen Build herunter:

| Plattform | Download | Erster Start |
|-----------|----------|--------------|
| Windows x86-64 | [**Windows herunterladen**](https://github.com/bycht/clip-md/releases/latest) | Lade die ausführbare Windows-Datei herunter und öffne sie per Doppelklick; SmartScreen kann vor einer nicht signierten App warnen |
| macOS Apple Silicon | [**macOS herunterladen**](https://github.com/bycht/clip-md/releases/latest) | Lade die macOS-Binärdatei herunter und erteile die Ausführungsberechtigung; Gatekeeper kann eine Warnung anzeigen oder den Start blockieren |

Die vorkompilierten Dateien sind eigenständige Programme und benötigen kein Python.

Öffne nach dem Download des macOS-Builds das Terminal im Download-Ordner, erteile der Datei mit `chmod +x` die Ausführungsberechtigung und starte sie anschließend.

> Die aktuelle macOS-Release-Datei ist ad hoc signiert, wurde nicht notarisiert und enthält einige projekteigene Symbol- und Übersetzungsressourcen nicht. Starte clip-md aus dem Quellcode, wenn du alle Ressourcen des Repositorys benötigst.

<details>
<summary><b>🛠 Aus dem Quellcode starten</b></summary>

<br>

Klone das aktuelle Repository:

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

## 🚀 Verwendung

Der zentrale Ablauf bleibt bewusst kompakt:

```text
Kopieren → M↓ erscheint → klicken → ✓ → Markdown gespeichert
```

| Aktion | Ergebnis |
|--------|----------|
| Nicht leeren Text kopieren | Neben dem Mauszeiger erscheint eine `M↓`-Blase |
| `M↓` mit der linken Maustaste anklicken | Speichert den Text aus der Zwischenablage als lokale `.md`-Datei |
| Das grüne `✓` mit der linken Maustaste anklicken | Öffnet die gespeicherte Datei, solange die Erfolgsblase sichtbar ist |
| Blase mit der rechten Maustaste anklicken | Schließt sie sofort |
| Mauszeiger über der Blase halten | Pausiert den Timer zum automatischen Schließen |
| 3 Sekunden warten | Die Blase wird automatisch ausgeblendet |
| `Ctrl+Alt+M` drücken | Speichert den aktuellen Inhalt der Zwischenablage direkt, wenn das Tastenkürzel verfügbar ist |

Wähle beim ersten Start einen Speicherordner aus oder behalte den standardmäßig im Dokumente-Verzeichnis angelegten Unterordner bei.

### Taskleistenbereich

| Aktion im Taskleistenbereich | Funktion |
|------------------------------|----------|
| Taskleistensymbol mit der linken Maustaste anklicken | Öffnet den Speicherordner |
| Speicherordner festlegen / öffnen | Ändert oder öffnet das Zielverzeichnis |
| Zuletzt nicht gespeichert | Behält für die aktuelle Sitzung bis zu 5 zuletzt erkannte Elemente |
| Pausieren / fortsetzen | Stoppt oder aktiviert wieder die durch die Zwischenablage ausgelösten Blasen |
| Beim Systemstart ausführen | Schaltet den Autostarteintrag des aktuellen Benutzers um |
| Sprache | Wechselt nach einem Neustart zwischen English / 简体中文 / 繁體中文 |
| Beenden | Schließt clip-md und hebt die Registrierung des globalen Tastenkürzels auf |

---

## ✨ Demo

Stell dir vor, du kopierst diesen Text aus einem Browser oder KI-Assistenten:

```markdown
# Retrieval-Augmented Generation

RAG combines retrieval, context assembly, and generation to ground model output.
```

clip-md hält den Ablauf kompakt:

```text
Zwischenablage ❯ Retrieval-Augmented Generation...
clip-md         ❯ M↓
Klick           ❯ ✓
Gespeichert     ❯ eine intelligent benannte .md-Datei im gewählten Ordner
```

Ein für dieses Beispiel erzeugter Dateiname lautet:

```text
Retrieval_Generation_Augmented_RAG.md
```

Die genaue Wortwahl hängt vom kopierten Text ab. Vorhandene Dateien bleiben erhalten; doppelte Namen erhalten `_1`, `_2` und weitere fortlaufende Suffixe.

---

## 🧠 Intelligente Dateinamen

clip-md verwendet eine dreistufige Rückfallkette:

| Priorität | Strategie | Beispiel |
|-----------|-----------|----------|
| 1 | Extrahiert bis zu 4 chinesische oder englische Schlüsselwörter aus den ersten 500 Zeichen | `检索_RAG_架构_分析.md` |
| 2 | Verwendet die ersten 10 bereinigten Zeichen des Inhalts | `RetrievalA.md` |
| 3 | Verwendet einen Zeitstempel | `20260404_143022.md` |

Bei der Schlüsselwortextraktion filtert clip-md häufige Füllphrasen, URLs, Dateipfade, Emojis, Markdown-Syntax, Stoppwörter und häufige Code-Schlüsselwörter.

Jeder ausgewählte Dateiname wird anschließend bereinigt:

- Zeichen, die in Windows-Dateinamen unzulässig sind, werden entfernt.
- Wiederholte Unterstriche werden zusammengeführt und der Name wird auf 50 Zeichen begrenzt.
- Statt eine vorhandene Datei zu überschreiben, werden `_1`, `_2` und weitere fortlaufende Nummern angehängt.

---

## 🔧 Funktionen

| Zentraler Ablauf | Konzentriert bleiben | Native Desktop-Integration |
|------------------|----------------------|----------------------------|
| Speicherblase neben dem Mauszeiger | Ereignisgesteuerte Zwischenablageüberwachung | Builds für Windows und macOS |
| Markdown mit einem Klick als UTF-8 speichern | Unterdrückung für ausgewählte Editorprozesse | Steuerung über den Taskleistenbereich |
| Intelligente Schlüsselwort-Dateinamen | Schutz vor doppelten Inhalten | Dunkles / helles Systemdesign |
| Dreistufiger Dateinamen-Rückfall | Sitzungsspezifische Liste letzter Elemente | Positionierung für hohe DPI-Werte |
| Globales Tastenkürzel, sofern verfügbar | Überwachung pausieren / fortsetzen | Beim Systemstart ausführen |
| Schutz vor doppelten Dateinamen | Asynchrones Schreiben von Dateien | Drei Sprachen für die Benutzeroberfläche |

### 🔒 Datenschutz und Sicherheit

| Thema | Verhalten |
|-------|-----------|
| Verarbeitung der Zwischenablage | Erfolgt lokal; es werden keine externen APIs und keine Clients für Telemetrie, Uploads oder automatische Updates verwendet |
| Speichern | Erfolgt nach einem Klick auf die Blase, der Auswahl eines zuletzt nicht gespeicherten Elements oder einer ausdrücklichen Tastenkürzel-Aktion |
| Dateiinhalt | Schreibt den ursprünglichen Text aus der Zwischenablage als UTF-8 ohne BOM |
| Vorhandene Dateien | Werden nie überschrieben; doppelte Namen erhalten numerische Suffixe |
| Letzte Elemente | Hält höchstens 5 Elemente im Arbeitsspeicher und löscht sie beim Beenden der App |
| Protokollierung | Erfasst Vorgänge und Dateinamen, jedoch keinen Text aus der Zwischenablage |
| Konfiguration | Wird am standardmäßigen benutzerspezifischen Speicherort für Anwendungsdaten des Betriebssystems abgelegt |

---

## 📂 Projektstruktur

```text
clip-md/
├── main.py                     # Einstiegspunkt der Anwendung
├── clipboard_monitor.py        # ereignisgesteuerte Zwischenablageüberwachung
├── bubble_widget.py            # Speicherblase neben dem Mauszeiger
├── file_saver.py               # asynchroner UTF-8-Schreibvorgang
├── filename_generator.py       # Rückfallkette für Dateinamen
├── keyword_extractor.py        # Extraktion chinesischer und englischer Schlüsselwörter
├── tray_manager.py             # Taskleistenmenü und globales Tastenkürzel
├── config_manager.py           # lokale Einstellungen
├── platform_utils.py           # Integrationen für Windows / macOS
├── signal_bus.py               # gemeinsam genutzte Qt-Signale
├── i18n.py                     # Sprachsteuerung
├── translations/               # en / zh_CN / zh_TW
├── assets/                     # Symbole für Taskleiste und Zustände
├── test_*.py                   # automatisierte Tests
└── .github/workflows/          # Release-Builds für Tags
```

Die Module kommunizieren über einen Qt-Signalbus. Dadurch lassen sich Zwischenablageüberwachung, Benutzeroberfläche, Dateischreibvorgänge und Taskleistenverhalten unabhängig voneinander testen.

---

## 🏗 Aus dem Quellcode bauen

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

Die Build-Ausgabe wird in `dist/` geschrieben. Pushes mit Versions-Tags lösen den Windows- und macOS-Release-Workflow des Repositorys aus.

---

## 📌 Hinweise

- Windows und macOS Apple Silicon sind die derzeit veröffentlichten Zielplattformen.
- Die Zwischenablageverarbeitung deckt Klartext ab. Bilder, Dateien, die Konvertierung von HTML in Markdown und die Extraktion von Rich Text liegen außerhalb des aktuellen Funktionsumfangs.
- Die standardmäßige Unterdrückungsliste verwendet Windows-Prozessnamen für VS Code, Typora, Obsidian und MarkText; unter macOS verhält sie sich anders.
- Das globale Tastenkürzel benötigt unter macOS möglicherweise die Berechtigung für Bedienungshilfen. Die App läuft weiter, wenn die Registrierung des Tastenkürzels fehlschlägt.
- Die ausführbare Windows-Datei ist nicht signiert. Der macOS-Build ist ad hoc signiert und wurde nicht notarisiert. SmartScreen oder Gatekeeper können eine Bestätigung anfordern.
- Im aktuellen Release-Workflow und im macOS-Paket von v1.2.0 fehlen einige projekteigene Symbol- und Übersetzungsressourcen; beim Start aus dem Quellcode sind alle Repository-Ressourcen verfügbar.

---

## 🗓 Änderungsprotokoll

| Version | Datum | Wichtigste Neuerungen |
|---------|-------|-----------------------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | English, vereinfachtes Chinesisch, traditionelles Chinesisch, Erkennung der Systemsprache, Sprachwechsel im Taskleistenmenü |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | macOS-Plattformschicht und Release-Workflow für zwei Plattformen |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | Intelligente Schlüsselwort-Dateinamen, Rauschfilterung, Bereinigung und Behandlung doppelter Namen |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | Zwischenablageüberwachung, Blase neben dem Mauszeiger, Taskleistenmenü und globales Tastenkürzel |

Alle veröffentlichten Builds findest du auf der [Releases-Seite](https://github.com/bycht/clip-md/releases).

---

<div align="center">

**Für Ideen, die es wert sind, bewahrt zu werden.**

<br>

**MIT-Lizenz** © [bycht](https://github.com/bycht)

</div>
