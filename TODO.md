# TODO.md

## Phase 1：基础设施

### signal_bus.py — 信号总线
- [x] 创建 SignalBus 类（QObject 单例）
- [x] 定义所有信号：clipboard_changed(str)、content_detected(str, bool)、save_requested(str, bool)、save_completed(str)、save_failed(str)、config_changed(dict)、mode_changed(str)、pause_toggled(bool)

### config_manager.py — 配置管理
- [x] 定义默认配置结构（save_path、mode、auto_start、paused、score_threshold、bubble_timeout_sec、hotkey、suppress_processes）
- [x] 读取 %APPDATA%/ClipMD/config.json，不存在时返回 None（触发首次引导）
- [x] 原子写入：先写 config.json.tmp 再 os.replace()
- [x] 配置变更后 emit config_changed 信号

---

## Phase 2：核心逻辑

### markdown_detector.py — Markdown 打分
- [x] 实现打分函数，接受字符串返回 (score: int, is_markdown: bool)
- [x] 逐条实现特征检测：标题(+3)、代码块(+3)、加粗(+2)、斜体(+1)、列表(+1)、链接(+2)、图片(+2)、引用(+1)、分割线(+1)、长文本(+1)
- [x] 防误触规则：纯代码片段不触发、< 30字符不触发、重复内容不触发
- [x] 编写单元测试：覆盖典型 MD 文本、纯代码、普通文本、边界情况

### clipboard_monitor.py — 剪贴板监听
- [x] 连接 QClipboard.dataChanged 信号
- [x] 读取 CF_UNICODETEXT 纯文本格式
- [x] 内容 diff 去重（与上次内容比对）
- [x] fallback：QTimer 500ms 轮询 + win32clipboard
- [x] 智能抑制：GetForegroundWindow() 获取前台进程名，命中白名单时跳过
- [x] 根据当前 mode 决定是否 emit content_detected 信号
- [x] 剪贴板读取 try/except，被锁时静默跳过

### file_saver.py — 文件保存
- [x] 文件名生成：YYYY-MM-DD_前10字.md/.txt
- [x] MD 标题提取：优先 # 标题行，否则正文前 10 字
- [x] 非 MD：正文前 10 字
- [x] 文件名清洗：移除非法字符，空格替换为下划线
- [x] 重复处理：同名文件追加 _1、_2 序号
- [x] 存储分流：is_markdown=True → 根目录 .md，False → clipboard/ 子目录 .txt
- [x] clipboard/ 子目录自动创建
- [x] 异步写入：QThread 执行，完成后 emit save_completed/save_failed
- [x] 编码 UTF-8 无 BOM

---

## Phase 3：UI

### bubble_widget.py — 鼠标旁气泡
- [x] 无边框透明窗口，不抢焦点（WindowDoesNotAcceptFocus + WindowStaysOnTopHint）
- [x] 视觉 32×32px，点击热区 48×48px
- [x] 两种图标：M↓（MD 内容）和 T↓（非 MD 内容）
- [x] 半透明[浅色/深色/跟随系统]背景（默认跟随系统） + 柔和投影
- [x] 定位：鼠标右下方偏移 (20px, 15px)
- [x] 边缘碰撞检测：靠右翻左、靠下翻上
- [x] 多显示器：气泡出现在鼠标所在显示器
- [x] 淡入动画 150ms，淡出 200ms
- [x] 鼠标悬停暂停 3 秒倒计时
- [x] 左键点击 → 保存 → 变 ✓ 绿色背景
- [x] 成功状态 1.5 秒内再次点击 → os.startfile 打开文件
- [x] 右键或 ESC → 立即消失
- [x] 3 秒无交互自动淡出
- [x] 同一时间只存在一个气泡
- [x] 保存失败：⚠ 图标 + 红色背景
- [x] DPI 自适应缩放

### tray_manager.py — 系统托盘
- [ ] QSystemTrayIcon + 自定义 MD 图标
- [ ] 状态指示：正常 / 暂停变灰
- [ ] Tooltip：ClipMD · MD模式/智能模式 · 今日已保存 N 条
- [ ] 左键单击 → 打开保存文件夹
- [ ] 右键菜单：设置保存路径、打开保存文件夹、最近未保存(子菜单 max 5)、模式切换、暂停/恢复、开机自启、退出
- [ ] 模式切换：emit mode_changed，持久化
- [ ] 最近未保存队列：维护 unsaved_queue（含原文 + is_markdown），子菜单显示前 10 字标题
- [ ] 全局快捷键 Ctrl+Alt+M：强制保存为 .md
- [ ] 开机自启：读写注册表 HKCU\...\Run

### welcome_dialog.py — 首次引导
- [ ] 深色圆角精美窗口
- [ ] 标题：欢迎使用 ClipMD
- [ ] 一句话功能说明
- [ ] 「选择保存文件夹」按钮 → 文件夹选择器
- [ ] 「使用默认路径」按钮 → ~/Documents/ClipMD/
- [ ] 选择后关闭窗口，写入配置，进入托盘模式

---

## Phase 4：集成

### main.py — 主入口
- [ ] 单实例守护：QSharedMemory 或命名 Mutex
- [ ] 高 DPI 适配设置
- [ ] 创建 QApplication（无主窗口）
- [ ] 实例化所有模块
- [ ] 连接信号总线：clipboard_monitor → markdown_detector → bubble → file_saver → tray
- [ ] 首次启动检测（无 config.json）→ 弹出 welcome_dialog
- [ ] 日志初始化：RotatingFileHandler，%APPDATA%/ClipMD/clipmd.log，1MB × 2

### assets/
- [ ] 设计托盘图标 icon.ico（MD 字样，16×16 + 32×32，现代简约风格）
- [ ] 暂停状态灰色变体图标

### requirements.txt
- [ ] PyQt6
- [ ] pywin32
- [ ] keyboard

---

## Phase 5：打包与发布

- [ ] PyInstaller 打包为单文件 .exe（--onefile --noconsole）
- [ ] 测试打包后功能完整性
- [ ] 编写 README.md（项目介绍、截图、安装使用说明）
- [ ] GitHub Release 发布
