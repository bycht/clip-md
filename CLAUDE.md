# CLAUDE.md

## 项目概述

ClipMD 是一个 Windows 系统托盘工具，监听剪贴板内容，鼠标旁弹气泡确认后保存为文件。支持 MD 模式（仅 Markdown 触发）和智能模式（所有内容触发，MD 存 .md 到根目录，非 MD 存 .txt 到 clipboard/ 子目录）。

完整需求文档见 SPEC.md。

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
- **气泡窗口不抢焦点**：必须设置 Qt.WindowDoesNotAcceptFocus + Qt.WindowStaysOnTopHint + Qt.Tool + WA_ShowWithoutActivating。注：不用 ToolTip（Win11 上点击后会被系统自动隐藏），不用 WS_EX_NOACTIVATE（Win11 上会阻止鼠标事件）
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
