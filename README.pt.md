<div align="center">

# 📎 clip-md

### *Copie o que importa. Salve como Markdown com um único clique.*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-instalação)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-instalação)
[![Local Processing](https://img.shields.io/badge/Processing-local-0D9488)](#-privacidade-e-segurança)

<br>

<table>
<tr><td align="left">

💬 &nbsp;Copiou uma resposta útil de uma IA e depois a perdeu entre abas e o histórico da área de transferência?<br>
📝 &nbsp;Cansou de abrir um editor, criar um arquivo, escolher uma pasta e dar um nome a ele todas as vezes?<br>
🧠 &nbsp;Quer manter notas de pesquisa, explicações técnicas e trechos úteis organizados sem perder o foco?

</td></tr>
</table>

### ✨ clip-md transforma texto copiado em um arquivo Markdown local com nome inteligente.

Respostas de IA · notas de pesquisa · explicações de código · qualquer texto que valha a pena guardar

**Copiar → `M↓` aparece → clique → nome inteligente → arquivo `.md` salvo**

<br>

[📣 Novidades](#-novidades) · [⚡ Instalação](#-instalação) · [🚀 Uso](#-uso) · [✨ Demonstração](#-demonstração) · [🧠 Nomes](#-nomes-inteligentes) · [🔧 Recursos](#-recursos) · [📂 Estrutura](#-estrutura-do-projeto) · [📌 Observações](#-observações)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 Novidades

### v1.2.0 — clip-md agora fala três idiomas

English · 简体中文 · 繁體中文

- Detecta o idioma do sistema enquanto a configuração de idioma está em `auto`.
- Permite trocar o idioma pelo menu da bandeja e aplica a mudança após reiniciar.
- Publica versões independentes para Windows e macOS por meio do GitHub Actions.

Veja a [versão mais recente](https://github.com/bycht/clip-md/releases/latest).

---

## 🧩 Funciona com qualquer texto que você possa copiar

clip-md monitora texto simples não vazio na área de transferência, por isso funciona em navegadores, assistentes de IA e na maioria dos aplicativos. No Windows, alguns processos de editores selecionados são ignorados por padrão para reduzir interrupções.

| Conteúdo | Exemplos | Resultado salvo |
|----------|----------|-----------------|
| 💬 **Respostas de IA** | Texto copiado do ChatGPT, Claude, DeepSeek ou outro aplicativo | Arquivo `.md` em UTF-8 |
| 🔬 **Notas de pesquisa** | Trechos, notas de entrevistas, destaques de leitura | Arquivo `.md` em UTF-8 |
| 💻 **Conteúdo técnico** | Explicações de código, listas, texto em Markdown | Arquivo `.md` em UTF-8 |
| 📝 **Texto simples** | Qualquer texto não vazio da área de transferência que valha a pena guardar | Arquivo `.md` em UTF-8 |

O texto original da área de transferência é gravado no disco sem conversão de HTML, extração de imagens ou processamento na nuvem.

---

## ⚡ Instalação

Baixe a versão independente mais recente:

| Plataforma | Baixar | Primeira execução |
|------------|----------|-------------------|
| Windows x86-64 | [**Baixar para Windows**](https://github.com/bycht/clip-md/releases/latest) | Baixe o executável do Windows e clique duas vezes nele; o SmartScreen pode exibir um aviso de aplicativo não assinado |
| macOS Apple Silicon | [**Baixar para macOS**](https://github.com/bycht/clip-md/releases/latest) | Baixe o binário do macOS e conceda permissão de execução; o Gatekeeper pode avisar ou bloquear o arquivo |

Os arquivos pré-compilados são executáveis independentes e não exigem Python.

Depois de baixar a versão para macOS, abra o Terminal na pasta de downloads, conceda permissão de execução ao arquivo com `chmod +x` e inicie-o.

> O arquivo atual para macOS tem uma assinatura ad hoc, não foi notarizado e omite alguns recursos de ícones e traduções próprios do projeto. Execute a partir do código-fonte quando precisar de todos os recursos do repositório.

<details>
<summary><b>🛠 Executar a partir do código-fonte</b></summary>

<br>

Clone o repositório atual:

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

## 🚀 Uso

O fluxo principal é propositalmente simples:

```text
Copiar → M↓ aparece → clique → ✓ → arquivo Markdown salvo
```

| Ação | Resultado |
|------|-----------|
| Copiar texto não vazio | Uma bolha `M↓` aparece ao lado do cursor |
| Clicar com o botão esquerdo em `M↓` | Salva o texto da área de transferência como um arquivo `.md` local |
| Clicar com o botão esquerdo no `✓` verde | Abre o arquivo salvo enquanto a bolha de confirmação ainda está visível |
| Clicar com o botão direito na bolha | Fecha a bolha imediatamente |
| Manter o cursor sobre a bolha | Pausa o temporizador de fechamento automático |
| Aguardar 3 segundos | A bolha desaparece gradualmente |
| Pressionar `Ctrl+Alt+M` | Força o salvamento da área de transferência atual quando o atalho está disponível |

Na primeira execução, escolha uma pasta para salvar ou mantenha a subpasta padrão criada no diretório Documentos.

### Bandeja do sistema

| Ação na bandeja | O que faz |
|-----------------|-----------|
| Clicar com o botão esquerdo no ícone da bandeja | Abre a pasta de destino |
| Definir / abrir pasta de destino | Altera ou abre a pasta de destino |
| Itens recentes não salvos | Mantém até 5 itens detectados recentemente durante a sessão atual |
| Pausar / retomar | Interrompe ou retoma as bolhas acionadas pela área de transferência |
| Iniciar com o sistema | Ativa ou desativa a inicialização automática para o usuário atual |
| Idioma | Alterna entre English / 简体中文 / 繁體中文 após reiniciar |
| Sair | Fecha clip-md e cancela o registro do atalho |

---

## ✨ Demonstração

Imagine copiar este texto de um navegador ou assistente de IA:

```markdown
# Geração aumentada por recuperação

RAG combina recuperação, montagem de contexto e geração para fundamentar a saída do modelo.
```

clip-md mantém a interação compacta:

```text
Área de transferência  ❯ Geração aumentada por recuperação...
clip-md                ❯ M↓
Clique                 ❯ ✓
Salvo                  ❯ um arquivo .md com nome inteligente na pasta escolhida
```

Um nome de arquivo gerado para este exemplo seria:

```text
Recuperacao_Geracao_Aumentada_RAG.md
```

As palavras exatas dependem do texto copiado. Os arquivos existentes são preservados; nomes duplicados recebem `_1`, `_2` e assim por diante.

---

## 🧠 Nomes inteligentes

clip-md usa uma cadeia de alternativas em três etapas:

| Prioridade | Estratégia | Exemplo |
|------------|------------|---------|
| 1 | Extrair até 4 palavras-chave em chinês ou inglês dos primeiros 500 caracteres | `检索_RAG_架构_分析.md` |
| 2 | Usar os primeiros 10 caracteres limpos do conteúdo | `Recuperaca.md` |
| 3 | Usar uma marca de data e hora | `20260404_143022.md` |

Durante a extração de palavras-chave, clip-md filtra expressões de preenchimento comuns, URLs, caminhos de arquivos, emojis, sintaxe Markdown, palavras irrelevantes e palavras-chave comuns de código.

Cada nome escolhido é normalizado para:

- remover caracteres inválidos em nomes de arquivos do Windows
- combinar sublinhados repetidos e limitar o nome a 50 caracteres
- acrescentar `_1`, `_2` e números posteriores em vez de sobrescrever um arquivo existente

---

## 🔧 Recursos

| Fluxo principal | Mantenha o foco | Integração com o desktop |
|-----------------|-----------------|--------------------------|
| Bolha de salvamento ao lado do cursor | Monitoramento da área de transferência orientado a eventos | Versões para Windows e macOS |
| Salvamento de Markdown em UTF-8 com um clique | Supressão de processos de editores selecionados | Controles na bandeja do sistema |
| Nomes inteligentes por palavras-chave | Proteção contra conteúdo duplicado | Tema claro / escuro do sistema |
| Estratégia de nomes em três etapas | Fila de itens recentes limitada à sessão | Posicionamento para alta densidade de pixels |
| Atalho global quando disponível | Pausar / retomar o monitoramento | Iniciar com o sistema |
| Proteção contra nomes duplicados | Gravação assíncrona de arquivos | Três idiomas de interface |

### 🔒 Privacidade e segurança

| Tema | Comportamento |
|------|--------------|
| Processamento da área de transferência | É executado localmente; não utiliza API externa nem clientes de telemetria, upload ou atualização automática |
| Salvamento | Ocorre após clicar em uma bolha, selecionar um item recente ou acionar explicitamente o atalho |
| Conteúdo do arquivo | Grava o texto original da área de transferência como UTF-8 sem BOM |
| Arquivos existentes | Nunca são sobrescritos; nomes duplicados recebem sufixos numéricos |
| Itens recentes | Mantém no máximo 5 itens na memória e os remove quando o aplicativo é encerrado |
| Registro | Registra operações e nomes de arquivos sem registrar o texto da área de transferência |
| Configuração | É armazenada no local padrão de dados de aplicativos por usuário do sistema operacional |

---

## 📂 Estrutura do projeto

```text
clip-md/
├── main.py                     # ponto de entrada do aplicativo
├── clipboard_monitor.py        # monitor da área de transferência orientado a eventos
├── bubble_widget.py            # bolha de salvamento ao lado do cursor
├── file_saver.py               # gravador assíncrono em UTF-8
├── filename_generator.py       # cadeia de alternativas para nomes de arquivos
├── keyword_extractor.py        # extração de palavras-chave em chinês e inglês
├── tray_manager.py             # menu da bandeja e atalho global
├── config_manager.py           # configurações locais
├── platform_utils.py           # integrações com Windows / macOS
├── signal_bus.py               # sinais Qt compartilhados
├── i18n.py                     # roteamento de idiomas
├── translations/               # en / zh_CN / zh_TW
├── assets/                     # ícones da bandeja e de estado
├── test_*.py                   # testes automatizados
└── .github/workflows/          # compilações de versões com tags
```

Os módulos se comunicam por meio de um barramento de sinais Qt, mantendo o monitoramento da área de transferência, a interface, a gravação de arquivos e o comportamento da bandeja testáveis de forma independente.

---

## 🏗 Compilar a partir do código-fonte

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

O resultado da compilação é gravado em `dist/`. Envios com tags acionam o fluxo de publicação do repositório para Windows e macOS.

---

## 📌 Observações

- Windows e macOS Apple Silicon são os destinos publicados atualmente.
- O processamento da área de transferência abrange texto simples. Imagens, arquivos, conversão de HTML para Markdown e extração de texto rico estão fora do escopo atual.
- A lista padrão de supressão usa nomes de processos do Windows para VS Code, Typora, Obsidian e MarkText; o comportamento é diferente no macOS.
- O atalho global pode exigir permissão de Acessibilidade no macOS. O aplicativo continua em execução se o registro do atalho falhar.
- O executável do Windows não é assinado. A versão para macOS tem uma assinatura ad hoc e não foi notarizada. O SmartScreen ou o Gatekeeper podem pedir confirmação.
- O fluxo de publicação atual e o pacote de macOS da v1.2.0 omitem alguns recursos de ícones e traduções próprios do projeto; o modo de código-fonte inclui todos os recursos do repositório.

---

## 🗓 Histórico de alterações

| Versão | Data | Destaques |
|--------|------|-----------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | Inglês, chinês simplificado, chinês tradicional, detecção do idioma do sistema e seletor de idioma na bandeja |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | Camada de plataforma para macOS e fluxo de publicação para duas plataformas |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | Nomes inteligentes por palavras-chave, remoção de ruído, normalização e tratamento de duplicatas |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | Monitoramento da área de transferência, bolha ao lado do cursor, menu da bandeja e atalho global |

Veja todas as versões publicadas na [página de versões](https://github.com/bycht/clip-md/releases).

---

<div align="center">

**Feito para ideias que valem a pena guardar.**

<br>

**Licença MIT** © [bycht](https://github.com/bycht)

</div>
