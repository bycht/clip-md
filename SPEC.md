# ClipMD — 剪贴板 Markdown 守护工具

## 概述

一个常驻 Windows 系统托盘的轻量工具，自动检测剪贴板内容并通过鼠标旁浮出的气泡让用户一键确认保存到本地指定文件夹。支持两种工作模式：**MD 模式**（仅 Markdown 内容触发）和**智能模式**（所有内容触发，自动区分 MD 与普通文本分类存储）。核心设计原则：**存在感低、意图识别准、交互精美**。

## 技术栈

- **语言**：Python 3.10+
- **UI 框架**：`PyQt6`（圆角、阴影、动画、高 DPI 支持优秀，满足精美 UI 要求）
- **系统托盘**：PyQt6 `QSystemTrayIcon`（不额外引入 pystray，统一框架）
- **剪贴板监听**：PyQt6 `QClipboard.dataChanged` 信号（事件驱动，零轮询）+ `pywin32` 作为 fallback
- **全局快捷键**：`pynput` 或 `keyboard`
- **配置持久化**：`json` 文件存储在 `%APPDATA%/ClipMD/config.json`
- **打包**：`PyInstaller` 打包为单文件 `.exe`

---

## 功能模块

### 1. 剪贴板监听

- **事件驱动**：使用 `QApplication.clipboard().dataChanged` 信号监听剪贴板变化，无需轮询线程，零 CPU 开销
- 若 `dataChanged` 在某些 Windows 环境下不可靠，退化为 500ms 轮询（`QTimer`）作为 fallback
- **明确读取纯文本格式**（`CF_UNICODETEXT`）：从 ChatGPT / Claude 等网页复制时，剪贴板同时包含 HTML 和纯文本两种格式。HTML 格式含大量标签不可用；纯文本格式通常保留了 Markdown 语法，是正确的读取目标
- 与上一次内容做 diff，内容变化时触发检测流程（Markdown 打分始终运行，结果决定后续行为，见第 2 节）
- **智能抑制**：检测当前前台窗口进程名，若命中 Markdown 编辑器白名单则自动跳过检测，不弹气泡。默认白名单：
  - `Code.exe`（VS Code）
  - `Typora.exe`
  - `Obsidian.exe`
  - `MarkText.exe`
  - 白名单可在配置文件中自定义扩展
  - 使用 `pywin32` 的 `GetForegroundWindow()` + `GetWindowThreadProcessId()` 获取前台进程名

### 2. Markdown 内容识别（打分机制）

对剪贴板文本进行特征打分，总分超过阈值（**≥ 4 分**）判定为 Markdown：

| 特征 | 分值 | 说明 |
|------|------|------|
| `# ` ~ `###### ` 标题 | +3 | 行首匹配，需要 `#` 后跟空格 |
| ` ``` ` 代码块 | +3 | 成对出现时算一次 |
| `**text**` 或 `__text__` 加粗 | +2 | |
| `*text*` 或 `_text_` 斜体 | +1 | 需排除已匹配的加粗 |
| `- ` / `* ` / `1. ` 列表 | +1 | 连续出现 2 行及以上才计分 |
| `[text](url)` 链接 | +2 | |
| `![alt](url)` 图片 | +2 | |
| `> ` 引用块 | +1 | |
| `---` / `***` 分割线 | +1 | |
| 文本长度 > 200 字符 | +1 | 辅助判定 |

**防误触规则**：
- 纯代码片段（没有任何标题/列表/加粗，只有代码块）不触发（仅 MD 模式生效）
- 文本长度 < 30 字符不触发（仅 MD 模式生效）
- 与上一次已保存的内容相同时不触发（两种模式均生效，避免重复弹出）

### 2.1 工作模式

Markdown 打分检测**始终运行**，两种模式的区别仅在于"什么条件下弹气泡"以及"文件存到哪里"：

| | MD 模式（默认） | 智能模式 |
|---|---|---|
| **触发条件** | 打分 ≥ 阈值才弹气泡 | 所有剪贴板文本变化都弹气泡 |
| **MD 内容（过阈值）** | 弹气泡 → 存 `.md` 到根目录 | 弹气泡（MD 图标）→ 存 `.md` 到根目录 |
| **非 MD 内容（未过阈值）** | 不弹气泡，静默忽略 | 弹气泡（TXT 图标）→ 存 `.txt` 到 `clipboard/` 子目录 |
| **智能抑制（白名单进程）** | 生效 | 生效 |

模式切换通过托盘右键菜单操作，切换后立即生效。

### 3. 鼠标旁气泡（核心交互）

#### 3.1 视觉设计

- **形状**：圆形或小圆角方形图标按钮
- **尺寸**：视觉大小约 32×32 px，**点击热区 48×48 px**（透明外圈扩大点击范围，降低瞄准难度）。均根据 DPI 自适应缩放
- **配色**：
  - 背景：半透明深色毛玻璃效果（`rgba(30, 30, 30, 0.88)`），或跟随系统浅色/深色主题
  - 图标根据内容类型区分：
    - **MD 内容**：白色 `M↓` 图标（或自定义 MD 标记 + 向下箭头），表示保存为 Markdown
    - **非 MD 内容**（仅智能模式出现）：白色 `T↓` 图标（或自定义 TXT 标记 + 向下箭头），表示保存为纯文本
  - 两种图标形状一致，仅内部标记不同，用户瞟一眼即可区分
- **阴影**：柔和投影（`0 4px 12px rgba(0,0,0,0.3)`）
- **动画**：
  - 出现：从 0 opacity 淡入（150ms ease-out）
  - 消失：淡出（200ms ease-in）
  - 保存成功：图标变为 `✓`，背景过渡为绿色（`rgba(34, 139, 34, 0.88)`），停留 1 秒后淡出

#### 3.2 定位逻辑

- 出现在当前鼠标光标位置的 **右下方偏移 (20px, 15px)**
- **边缘碰撞检测**：
  - 鼠标靠近屏幕右边缘 → 气泡翻到左侧
  - 鼠标靠近屏幕下边缘 → 气泡翻到上方
  - 使用 `GetSystemMetrics` 或 `screenGeometry()` 获取屏幕尺寸
- **多显示器**：气泡始终出现在鼠标所在的显示器上

#### 3.3 行为

- **不抢焦点**：窗口设置为 `WS_EX_NOACTIVATE` + `WS_EX_TOPMOST`（置顶但不抢焦点）
- **鼠标悬停**：悬停时暂停 3 秒倒计时（给用户足够时间点击）
- **左键单击**：触发保存 → 图标变为 `✓` + 绿色背景 → 淡出
- **成功状态下再次点击**：用系统默认编辑器打开刚保存的文件（`.md` 或 `.txt`，`os.startfile()`）。成功状态停留时间从 1 秒延长到 1.5 秒，给用户点击的窗口期
- **右键或 ESC**：立即消失，不保存
- **3 秒无交互**：自动淡出消失
- **同一时间只存在一个气泡**：新的检测到时先关闭旧的

### 4. 文件保存

#### 4.1 存储结构

```
D:/Notes/ClipMD/                     ← 用户设置的保存根目录
├── 2026-04-04_关于RAG架构.md         ← MD 内容直接存根目录
├── 2026-04-04_Python类型.md
└── clipboard/                        ← 非 MD 内容存子目录（智能模式）
    ├── 2026-04-04_会议记录片段.txt
    └── 2026-04-04_产品需求要点.txt
```

- MD 内容（打分 ≥ 阈值）：存为 `.md`，直接放在根目录
- 非 MD 内容（打分 < 阈值，仅智能模式）：存为 `.txt`，放在 `clipboard/` 子目录
- `clipboard/` 子目录在智能模式下首次保存非 MD 内容时自动创建

#### 4.2 文件名格式

```
YYYY-MM-DD_标题前10字.md    ← MD 内容
YYYY-MM-DD_正文前10字.txt   ← 非 MD 内容
```

- **MD 内容标题提取优先级**：
  1. 提取第一个 `# ` 标题行的内容（去掉 `#` 和前后空格）
  2. 若无标题，取正文前 10 个字（去掉 Markdown 符号、换行符、多余空格）
- **非 MD 内容**：直接取正文前 10 个字（去掉换行符、多余空格）
- **文件名清洗**：移除文件名非法字符（`\ / : * ? " < > |`），空格替换为 `_`
- **截取方式**：按字符数截取（中英文统一按字符计数，10 个字符）

#### 4.3 重复处理

同名文件已存在时追加序号：

```
2026-04-04_关于RAG架构.md       ← 首次
2026-04-04_关于RAG架构_1.md     ← 第二次
2026-04-04_关于RAG架构_2.md     ← 第三次
```

#### 4.4 写入

- 编码：**UTF-8 无 BOM**（现代编辑器 VS Code、Obsidian、Typora 均默认无 BOM；BOM 在部分解析器中会显示为乱码）
- 文件内容即剪贴板原始文本，不做任何转换
- **异步写入**：保存操作在独立线程/QThread 中执行，防止网络路径（OneDrive / NAS）写入缓慢时冻结 UI

### 5. 系统托盘

#### 5.1 图标

- 自定义图标：一个简约的 `MD` 字样图标（16×16 / 32×32 ICO），风格现代
- **状态指示**：
  - 正常监听中：图标正常显示
  - 暂停状态：图标变灰或叠加暂停标记
- **Tooltip**：鼠标悬停托盘图标时显示状态摘要，例如：
  - `ClipMD · MD模式 · 今日已保存 3 条`
  - `ClipMD · 智能模式 · 今日已保存 5 条`
  - `ClipMD · 已暂停`
  - 每日保存计数在运行时内存中维护，不持久化（重启归零即可）

#### 5.2 首次启动引导

首次启动时（检测到无 `config.json`），弹出一个简洁的欢迎窗口：

- 标题：`欢迎使用 ClipMD`
- 内容：简短一句话说明功能
- 操作：一个「选择保存文件夹」按钮 + 一个「使用默认路径」按钮
- 默认路径：`~/Documents/ClipMD/`
- 选择后窗口关闭，进入正常托盘常驻模式
- 窗口风格与气泡一致（深色 / 圆角 / 精美）

#### 5.3 右键菜单

```
┌──────────────────────────┐
│  📂 设置保存路径...        │
│  📁 打开保存文件夹         │
│  ──────────────────────  │
│  💾 最近未保存  ▶          │
│  ──────────────────────  │
│  🔀 智能模式 ☐ / MD模式 ☑  │
│  ⏸ 暂停监听 / ▶ 恢复监听   │
│  🔄 开机自启  ☑/☐         │
│  ──────────────────────  │
│  ❌ 退出                  │
└──────────────────────────┘
```

- **设置保存路径**：打开系统文件夹选择对话框，选择后立即生效并持久化
- **打开保存文件夹**：`os.startfile()` 打开当前保存目录
- **最近未保存**：展开子菜单，显示最近最多 5 条检测到但用户未点击保存的内容，每条以前 10 字标题标识（同文件名提取逻辑）。点击某条即保存该条。队列为空时灰显不可点击。新内容进入队列时挤掉最旧的
- **智能模式 / MD模式**：切换工作模式（见 2.1），勾选状态表示当前激活的模式。默认 MD 模式。切换后立即生效并持久化
- **暂停/恢复**：切换监听状态，菜单文字动态变化
- **开机自启**：写入/删除注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
- **退出**：停止监听，销毁托盘，退出进程

#### 5.4 全局快捷键

- **`Ctrl+Alt+M`**：强制将当前剪贴板内容保存为 `.md` 文件到根目录，跳过 Markdown 打分检测。无论当前处于哪种模式，快捷键始终保存为 `.md`。用于兜底场景：检测漏了、或者想保存不符合打分标准的内容为 Markdown
- 保存后鼠标旁弹出与气泡同风格的 `✓` 绿色图标提示
- 快捷键冲突时可在配置文件中自定义修改
- 注：避免使用 `Ctrl+Shift+M`，该组合与 VS Code 问题面板快捷键冲突

#### 5.5 左键点击托盘图标

单击打开保存文件夹（`os.startfile(save_path)`），与右键菜单"打开保存文件夹"功能一致，提供快捷入口。

### 6. 配置持久化

配置文件路径：`%APPDATA%/ClipMD/config.json`

```json
{
  "save_path": "D:/MyNotes/ClipMD",
  "mode": "md",
  "auto_start": false,
  "paused": false,
  "score_threshold": 4,
  "bubble_timeout_sec": 3,
  "hotkey": "ctrl+alt+m",
  "suppress_processes": ["Code.exe", "Typora.exe", "Obsidian.exe", "MarkText.exe"]
}
```

- `mode`：`"md"` 或 `"smart"`，默认 `"md"`

- 首次启动若无配置文件，触发欢迎引导流程（见 5.2），引导完成后创建配置文件
- 每次修改设置后立即写入，使用**原子写入**：先写临时文件 `config.json.tmp`，再 `os.replace()` 覆盖原文件，防止写入中途崩溃导致配置损坏
- 运行时内存中维护 `unsaved_queue`（最近最多 5 条检测到但用户未保存的内容，每条记录含原文 + is_markdown 标记，FIFO 队列），供"最近未保存"子菜单使用，不持久化

---

## 架构设计

### 单实例守护

- 使用 `QSharedMemory` 或 Windows 命名 Mutex（`CreateMutexW`）确保同一时间只有一个 ClipMD 实例运行
- 第二次启动时检测到已有实例 → 弹出提示 `ClipMD 已在运行` → 自动退出
- 防止重复监听导致的重复气泡和重复保存

### 模块通信 — 信号总线

所有模块通过一个轻量信号总线（`SignalBus`，继承自 `QObject`）通信，不直接互相引用，保持高内聚低耦合：

```
SignalBus (QObject 单例)
├── clipboard_changed(str)         # 剪贴板内容变化
├── content_detected(str, bool)    # 检测到可保存内容（原文, is_markdown）
├── save_requested(str, bool)      # 用户确认保存（原文, is_markdown）
├── save_completed(str)            # 保存成功（文件路径）
├── save_failed(str)               # 保存失败（错误信息）
├── config_changed(dict)           # 配置变更
├── mode_changed(str)              # 模式切换（"md" / "smart"）
└── pause_toggled(bool)            # 暂停/恢复切换
```

各模块只 connect/emit 信号，不直接 import 其他业务模块。`main.py` 负责创建所有模块实例并连接信号。

---

## 非功能需求

### 性能

- 内存占用 < 30MB
- CPU 占用趋近 0%（事件驱动，无轮询；仅在剪贴板变化时触发轻量打分计算）
- 启动时间 < 2 秒

### 兼容性

- Windows 10 / 11
- 支持高 DPI 显示（4K 屏、缩放 125%/150%/200%）
- 多显示器环境

### 容错

- 保存路径不存在时自动创建
- 保存失败时气泡显示 `⚠` 图标 + 红色背景（`rgba(200, 50, 50, 0.88)`），不崩溃
- 剪贴板被其他程序锁定时静默跳过，不报错

### 日志

- 日志文件路径：`%APPDATA%/ClipMD/clipmd.log`
- 使用 Python `logging` + `RotatingFileHandler`，单文件最大 1MB，保留 2 个备份
- 记录内容：启动/退出、每次保存操作（文件名 + 路径）、保存失败原因、配置变更、异常堆栈
- 日志级别默认 `INFO`，不记录剪贴板原文内容（隐私保护）

---

## 项目结构

```
ClipMD/
├── main.py              # 入口，创建模块实例并连接信号
├── signal_bus.py         # 信号总线（QObject 单例，所有模块间通信枢纽）
├── clipboard_monitor.py # 剪贴板监听（QClipboard.dataChanged + 智能抑制）
├── markdown_detector.py # Markdown 打分识别器
├── bubble_widget.py     # 鼠标旁气泡 UI
├── tray_manager.py      # 系统托盘管理 + 全局快捷键
├── file_saver.py        # 文件命名 + 异步保存 + MD/TXT 分流
├── config_manager.py    # 配置读写
├── welcome_dialog.py    # 首次启动引导窗口
├── assets/
│   └── icon.ico         # 托盘图标
├── requirements.txt
├── SPEC.md
├── CLAUDE.md            # Claude Code 指引
└── TODO.md
```

---

## CLAUDE.md 建议内容

```markdown
# CLAUDE.md

## 项目概述
ClipMD 是一个 Windows 系统托盘工具，监听剪贴板内容，鼠标旁弹气泡确认后保存为文件。支持 MD 模式（仅 Markdown 触发）和智能模式（所有内容触发，MD 存 .md 到根目录，非 MD 存 .txt 到 clipboard/ 子目录）。

## 技术决策
- UI 框架：PyQt6（统一托盘、气泡、欢迎窗口）
- 剪贴板监听：优先 QClipboard.dataChanged 信号（事件驱动零轮询），fallback 为 QTimer 500ms 轮询 + win32clipboard 读取 CF_UNICODETEXT
- 全局快捷键：使用 `keyboard` 库注册全局热键，默认 Ctrl+Alt+M（避免与 VS Code Ctrl+Shift+M 冲突）
- 日志：logging + RotatingFileHandler，不记录剪贴板原文
- 配置写入：原子写入（先写 tmp 再 os.replace）
- 打包：PyInstaller --onefile --noconsole

## 架构关键约束
- **信号总线**：所有模块间通信通过 signal_bus.py（QObject 单例）的信号完成，模块之间不直接 import。main.py 负责实例化和信号连接
- **单实例守护**：main.py 入口用 QSharedMemory 或命名 Mutex 检测，阻止重复启动
- **线程安全**：文件异步写入在 QThread 中执行，通过信号通知 UI。气泡 UI 所有操作必须在主线程
- **气泡窗口不抢焦点**：必须设置 Qt.WindowDoesNotAcceptFocus + Qt.WindowStaysOnTopHint + Qt.ToolTip（或平台原生 WS_EX_NOACTIVATE）
- **智能抑制**：clipboard_monitor 在触发检测前先检查前台窗口进程名，命中白名单（VS Code / Typora / Obsidian 等）时跳过
- **双模式架构**：Markdown 打分始终运行，mode 字段仅控制"非 MD 内容是否弹气泡"和"存到哪里"。信号 content_detected(str, bool) 的 bool 参数 is_markdown 决定气泡图标和保存路径

## 开发顺序
1. signal_bus.py — 信号总线定义（所有模块依赖）
2. config_manager.py — 配置读写（后续模块依赖）
3. markdown_detector.py — 打分逻辑并写单元测试
4. clipboard_monitor.py — QClipboard.dataChanged + 智能抑制
5. file_saver.py — 文件命名、清洗、异步保存、根据 is_markdown 决定 .md/.txt 和存储路径
6. bubble_widget.py — 气泡 UI（极简小图标，MD 用 M↓ 图标、非 MD 用 T↓ 图标，精细打磨动画和定位）
7. tray_manager.py — 托盘菜单 + tooltip + 模式切换 + 最近未保存队列(max 5) + 全局快捷键
8. welcome_dialog.py — 首次启动引导窗口
9. main.py — 串联所有模块 + 单实例守护

## 代码风格
- 中文注释
- 类型注解（Type Hints）
- 每个模块独立可测试

## 注意事项
- 高 DPI 适配：在 main.py 入口调用 QApplication.setHighDpiScaleFactorRoundingPolicy() 或 SetProcessDpiAwareness
- 文件名非法字符一定要清洗（\ / : * ? " < > |）
- Windows 环境，所有路径用 pathlib.Path 处理
- 剪贴板可能被其他程序锁定，读取时必须 try/except 并静默跳过
- 气泡成功状态下点击应打开文件（os.startfile），注意此时气泡即将淡出，需正确处理点击事件时序
- 气泡点击热区（48px）大于视觉图标（32px），用透明外圈实现
- 配置文件写入必须用原子操作：写 tmp → os.replace，绝不直接覆盖
- 日志不记录剪贴板原文内容，只记录操作和文件名
```
