<div align="center">

# 📎 clip-md

### *Copia lo que importa. Guárdalo como Markdown con un solo clic.*

[![Release](https://img.shields.io/github/v/release/bycht/clip-md)](https://github.com/bycht/clip-md/releases/latest)
[![Build & Release](https://github.com/bycht/clip-md/actions/workflows/release.yml/badge.svg)](https://github.com/bycht/clip-md/actions/workflows/release.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/bycht/clip-md?style=social)](https://github.com/bycht/clip-md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Windows](https://img.shields.io/badge/Windows-supported-7C3AED?logo=windows&logoColor=white)](#-instalación)
[![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-E11D48?logo=apple&logoColor=white)](#-instalación)
[![Local Processing](https://img.shields.io/badge/Processing-local-0D9488)](#-privacidad-y-seguridad)

<br>

<table>
<tr><td align="left">

💬 &nbsp;¿Copiaste una respuesta útil de una IA y luego la perdiste entre pestañas y el historial del portapapeles?<br>
📝 &nbsp;¿Te cansa abrir un editor, crear un archivo, elegir una carpeta y ponerle nombre cada vez?<br>
🧠 &nbsp;¿Quieres mantener organizadas tus notas de investigación, explicaciones técnicas y fragmentos útiles sin perder la concentración?

</td></tr>
</table>

### ✨ clip-md convierte el texto copiado en un archivo Markdown local con nombre inteligente.

Respuestas de IA · notas de investigación · explicaciones de código · cualquier texto que merezca conservarse

**Copiar → aparece `M↓` → clic → nombre inteligente → se guarda el archivo `.md`**

<br>

[📣 Novedades](#-novedades) · [⚡ Instalación](#-instalación) · [🚀 Uso](#-uso) · [✨ Demo](#-demo) · [🧠 Nombres](#-nombres-inteligentes) · [🔧 Funciones](#-funciones) · [📂 Estructura](#-estructura-del-proyecto) · [📌 Notas](#-notas)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**繁體中文**](README.zh-TW.md) · [**Español**](README.es.md) · [**Deutsch**](README.de.md) · [**日本語**](README.ja.md) · [**Русский**](README.ru.md) · [**Português**](README.pt.md) · [**한국어**](README.ko.md)

</div>

---

## 📣 Novedades

### v1.2.0 — clip-md ahora habla tres idiomas

English · 简体中文 · 繁體中文

- Detecta el idioma del sistema mientras el ajuste de idioma está en `auto`.
- Permite cambiar el idioma desde el menú de la bandeja y aplica el cambio después de reiniciar.
- Publica versiones independientes para Windows y macOS mediante GitHub Actions.

Consulta la [versión más reciente](https://github.com/bycht/clip-md/releases/latest).

---

## 🧩 Funciona con cualquier texto que puedas copiar

clip-md detecta texto plano no vacío en el portapapeles, por lo que funciona en navegadores, asistentes de IA y la mayoría de las aplicaciones. En Windows, algunos procesos de editores seleccionados se ignoran de forma predeterminada para reducir las interrupciones.

| Contenido | Ejemplos | Resultado guardado |
|-----------|----------|--------------------|
| 💬 **Respuestas de IA** | Texto copiado de ChatGPT, Claude, DeepSeek u otra aplicación | Archivo `.md` en UTF-8 |
| 🔬 **Notas de investigación** | Extractos, notas de entrevistas, fragmentos destacados de lecturas | Archivo `.md` en UTF-8 |
| 💻 **Contenido técnico** | Explicaciones de código, listas, texto Markdown | Archivo `.md` en UTF-8 |
| 📝 **Texto plano** | Cualquier texto no vacío del portapapeles que merezca conservarse | Archivo `.md` en UTF-8 |

El texto original del portapapeles se escribe en el disco sin convertir HTML, extraer imágenes ni procesarlo en la nube.

---

## ⚡ Instalación

Descarga la última versión independiente:

| Plataforma | Descarga | Primer inicio |
|------------|----------|---------------|
| Windows x86-64 | [**Descarga para Windows**](https://github.com/bycht/clip-md/releases/latest) | Descarga el ejecutable de Windows y haz doble clic; SmartScreen puede mostrar una advertencia de aplicación sin firmar |
| macOS Apple Silicon | [**Descarga para macOS**](https://github.com/bycht/clip-md/releases/latest) | Descarga el binario de macOS y concede permiso de ejecución; Gatekeeper puede mostrar una advertencia o bloquearlo |

Los archivos precompilados son ejecutables independientes y no requieren Python.

Después de descargar la versión para macOS, abre Terminal en la carpeta de descargas, concede permiso de ejecución al archivo con `chmod +x` y ejecútalo.

> El archivo actual para macOS tiene una firma ad hoc, no está notarizado y omite algunos recursos de iconos y traducciones propios del proyecto. Ejecuta el proyecto desde el código fuente cuando necesites todos los recursos del repositorio.

<details>
<summary><b>🛠 Ejecutar desde el código fuente</b></summary>

<br>

Clona el repositorio actual:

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

El flujo principal es deliberadamente sencillo:

```text
Copiar → aparece M↓ → clic → ✓ → se guarda el archivo Markdown
```

| Acción | Resultado |
|--------|-----------|
| Copiar texto no vacío | Aparece una burbuja `M↓` junto al cursor |
| Clic izquierdo en `M↓` | Guarda el texto del portapapeles como un archivo `.md` local |
| Clic izquierdo en el `✓` verde | Abre el archivo guardado mientras la burbuja de confirmación sigue visible |
| Clic derecho en la burbuja | La cierra de inmediato |
| Colocar el cursor sobre la burbuja | Pausa el temporizador de cierre automático |
| Esperar 3 segundos | La burbuja desaparece gradualmente |
| Pulsar `Ctrl+Alt+M` | Fuerza el guardado del portapapeles actual cuando el atajo está disponible |

En el primer inicio, elige una carpeta de guardado o conserva la subcarpeta predeterminada creada en tu directorio Documentos.

### Bandeja del sistema

| Acción de la bandeja | Qué hace |
|----------------------|----------|
| Clic izquierdo en el icono de la bandeja | Abre la carpeta de guardado |
| Definir / abrir la carpeta de guardado | Cambia o abre la carpeta de destino |
| Elementos recientes sin guardar | Conserva hasta 5 elementos detectados recientemente durante la sesión actual |
| Pausar / reanudar | Detiene o reanuda las burbujas activadas por el portapapeles |
| Iniciar con el sistema | Activa o desactiva el inicio automático para el usuario actual |
| Idioma | Cambia entre English / 简体中文 / 繁體中文 después de reiniciar |
| Salir | Cierra clip-md y anula el registro de su atajo |

---

## ✨ Demo

Imagina que copias este texto desde un navegador o un asistente de IA:

```markdown
# Generación aumentada por recuperación

RAG combina recuperación, creación de contexto y generación para fundamentar la salida del modelo.
```

clip-md mantiene la interacción compacta:

```text
Portapapeles  ❯ Generación aumentada por recuperación...
clip-md       ❯ M↓
Clic          ❯ ✓
Guardado      ❯ un archivo .md con nombre inteligente en la carpeta elegida
```

Un nombre de archivo generado para este ejemplo sería:

```text
Recuperacion_Generacion_Aumentada_RAG.md
```

Las palabras exactas dependen del texto copiado. Los archivos existentes se conservan; los nombres duplicados reciben `_1`, `_2` y así sucesivamente.

---

## 🧠 Nombres inteligentes

clip-md utiliza una cadena de tres niveles de respaldo:

| Prioridad | Estrategia | Ejemplo |
|-----------|------------|---------|
| 1 | Extraer hasta 4 palabras clave en chino o inglés de los primeros 500 caracteres | `检索_RAG_架构_分析.md` |
| 2 | Usar los primeros 10 caracteres limpios del contenido | `Recuperaci.md` |
| 3 | Usar una marca de tiempo | `20260404_143022.md` |

Durante la extracción de palabras clave, clip-md filtra expresiones de relleno habituales, URL, rutas de archivos, emoji, sintaxis Markdown, palabras vacías y palabras clave comunes de código.

Cada nombre seleccionado se normaliza para:

- eliminar caracteres no permitidos en nombres de archivo de Windows
- unir guiones bajos repetidos y limitar el nombre a 50 caracteres
- añadir `_1`, `_2` y números posteriores en lugar de sobrescribir un archivo existente

---

## 🔧 Funciones

| Flujo principal | Mantén la concentración | Integración con el escritorio |
|-----------------|-------------------------|-------------------------------|
| Burbuja de guardado junto al cursor | Supervisión del portapapeles basada en eventos | Versiones para Windows y macOS |
| Guardado de Markdown UTF-8 con un clic | Omisión de procesos de editores seleccionados | Controles en la bandeja del sistema |
| Nombres inteligentes por palabras clave | Protección contra contenido duplicado | Tema claro / oscuro del sistema |
| Respaldo de nombres en tres niveles | Cola reciente limitada a la sesión | Posicionamiento para alta densidad de píxeles |
| Atajo global cuando está disponible | Pausar / reanudar la supervisión | Inicio con el sistema |
| Protección contra nombres duplicados | Escritura asíncrona de archivos | Tres idiomas de interfaz |

### 🔒 Privacidad y seguridad

| Tema | Comportamiento |
|------|----------------|
| Procesamiento del portapapeles | Se ejecuta localmente; no utiliza API externas ni clientes de telemetría, carga o actualización automática |
| Guardado | Ocurre después de hacer clic en una burbuja, seleccionar un elemento reciente o usar de forma explícita el atajo |
| Contenido del archivo | Escribe el texto original del portapapeles como UTF-8 sin BOM |
| Archivos existentes | Nunca se sobrescriben; los nombres duplicados reciben sufijos numéricos |
| Elementos recientes | Conserva un máximo de 5 elementos en memoria y los elimina al cerrar la aplicación |
| Registro | Registra operaciones y nombres de archivo sin guardar el texto del portapapeles |
| Configuración | Se almacena en la ubicación estándar de datos de aplicación por usuario del sistema operativo |

---

## 📂 Estructura del proyecto

```text
clip-md/
├── main.py                     # punto de entrada de la aplicación
├── clipboard_monitor.py        # supervisor del portapapeles basado en eventos
├── bubble_widget.py            # burbuja de guardado junto al cursor
├── file_saver.py               # escritor asíncrono en UTF-8
├── filename_generator.py       # cadena de respaldo para nombres de archivo
├── keyword_extractor.py        # extracción de palabras clave en chino e inglés
├── tray_manager.py             # menú de la bandeja y atajo global
├── config_manager.py           # ajustes locales
├── platform_utils.py           # integraciones con Windows / macOS
├── signal_bus.py               # señales Qt compartidas
├── i18n.py                     # enrutamiento de idiomas
├── translations/               # en / zh_CN / zh_TW
├── assets/                     # iconos de la bandeja y de estado
├── test_*.py                   # pruebas automatizadas
└── .github/workflows/          # compilaciones de versiones etiquetadas
```

Los módulos se comunican mediante un bus de señales Qt, lo que permite probar de forma independiente la supervisión del portapapeles, la interfaz, la escritura de archivos y el comportamiento de la bandeja.

---

## 🏗 Compilar desde el código fuente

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

El resultado de la compilación se escribe en `dist/`. Los envíos con etiquetas activan el flujo de publicación del repositorio para Windows y macOS.

---

## 📌 Notas

- Windows y macOS Apple Silicon son los destinos publicados actualmente.
- La gestión del portapapeles cubre texto plano. Las imágenes, los archivos, la conversión de HTML a Markdown y la extracción de texto enriquecido quedan fuera del alcance actual.
- La lista de omisión predeterminada utiliza nombres de procesos de Windows para VS Code, Typora, Obsidian y MarkText; el comportamiento difiere en macOS.
- El atajo global puede requerir el permiso de Accesibilidad en macOS. La aplicación sigue funcionando si falla el registro del atajo.
- El ejecutable de Windows no está firmado. La versión para macOS tiene una firma ad hoc y no está notarizada. SmartScreen o Gatekeeper pueden pedir confirmación.
- El flujo de publicación actual y el paquete de macOS de v1.2.0 omiten algunos recursos de iconos y traducciones propios del proyecto; el modo de código fuente incluye todos los recursos del repositorio.

---

## 🗓 Historial de cambios

| Versión | Fecha | Aspectos destacados |
|---------|-------|---------------------|
| [v1.2.0](https://github.com/bycht/clip-md/releases/tag/v1.2.0) | 2026-04-07 | Inglés, chino simplificado, chino tradicional, detección del idioma del sistema y selector de idioma en la bandeja |
| [v1.1.0](https://github.com/bycht/clip-md/releases/tag/v1.1.0) | 2026-04-04 | Capa de plataforma para macOS y flujo de publicación para dos plataformas |
| [v1.0.1](https://github.com/bycht/clip-md/releases/tag/v1.0.1) | 2026-04-04 | Nombres inteligentes por palabras clave, eliminación de ruido, normalización y gestión de duplicados |
| [v1.0.0](https://github.com/bycht/clip-md/releases/tag/v1.0.0) | 2026-04-04 | Supervisión del portapapeles, burbuja junto al cursor, menú de la bandeja y atajo global |

Consulta todas las versiones publicadas en la [página de versiones](https://github.com/bycht/clip-md/releases).

---

<div align="center">

**Hecho para ideas que merecen conservarse.**

<br>

**Licencia MIT** © [bycht](https://github.com/bycht)

</div>
