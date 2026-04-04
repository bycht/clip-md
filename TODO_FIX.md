# TODO_FIX.md — Issue 修复任务

## Issue #003 — 移除双模式（P0，优先修复，影响面最大）

### signal_bus.py
- [x] `content_detected(str, bool)` → `content_detected(str)`，移除 is_markdown 参数
- [x] `save_requested(str, bool)` → `save_requested(str)`
- [x] 删除 `mode_changed(str)` 信号

### config_manager.py
- [x] 删除 `mode` 字段（"md" / "smart"）
- [x] 清理相关默认值和读写逻辑

### clipboard_monitor.py
- [x] 移除模式判断逻辑，检测到 Markdown（打分 ≥ 阈值）即 emit `content_detected(str)`
- [x] 防误触规则不再区分"仅 MD 模式生效"，统一生效

### markdown_detector.py
- [x] 无需改动，打分逻辑不变

### bubble_widget.py
- [x] 移除 `T↓` 图标，只保留 `M↓`
- [x] 移除 is_markdown 参数相关的图标切换逻辑

### file_saver.py
- [x] 移除 is_markdown 参数，统一存 `.md` 到根目录
- [x] 删除 `clipboard/` 子目录创建和 `.txt` 保存逻辑
- [x] 标题提取逻辑统一为 MD 规则（优先 # 标题，否则正文前 10 字）

### tray_manager.py
- [x] 删除「智能模式 ☐ / MD模式 ☑」菜单项
- [x] Tooltip 改为 `ClipMD · 监听中 · 今日已保存 N 条`
- [x] unsaved_queue 中每条记录移除 is_markdown 标记

---

## Issue #001 — 欢迎窗口毛玻璃 + 跟随系统主题（P1）

### welcome_dialog.py
- [x] 检测系统主题：读取注册表 `AppsUseLightTheme`，区分浅色/深色
- [x] 实现 Acrylic Blur 效果（Win10: `SetWindowCompositionAttribute`，Win11: 优先 Mica）
- [x] 浅色主题：白底半透明 `rgba(255,255,255,0.75)` + 深色文字 + 深色按钮
- [x] 深色主题：深底半透明 `rgba(30,30,30,0.75)` + 浅色文字 + 浅色按钮
- [x] 保持圆角无边框 + 柔和投影
- [x] 测试两种主题下的视觉效果

---

## Issue #002 — 托盘引导动画（P1，依赖 #001 的毛玻璃方案）

### welcome_dialog.py（或新建 tray_guide.py）
- [x] 欢迎窗口关闭后延迟 300ms 触发引导气泡
- [x] 引导气泡定位：屏幕右下角托盘区域上方
- [x] 气泡内容：箭头 + `ClipMD 已在托盘待命 ✨` + 小字 `右键托盘图标可查看更多选项`
- [x] 气泡风格：毛玻璃 + 跟随系统主题（复用 #001 的主题检测逻辑）
- [x] 入场动画：从下方滑入 + 淡入（300ms ease-out）
- [x] 5 秒后自动淡出 / 用户点击任意位置立即消失
- [x] 仅首次启动出现（可用 config 中加一个 `first_run_guide_shown: true` 标记）

---

## Issue #004 — 去掉 Markdown 打分机制（P1）

### clipboard_monitor.py
- [x] 剪贴板变化后直接 emit `content_detected(str)`，不再调用 markdown_detector 打分
- [x] 移除所有打分相关的判断逻辑
- [x] 仅保留一条防误触：与上一次已保存内容相同时不触发
- [x] 智能抑制（白名单进程）保持不变

### markdown_detector.py
- [x] 保留文件但注释掉或标记为 deprecated（避免将来需要时重写）
- [x] 或直接删除，视情况而定

### config_manager.py
- [x] 移除 `score_threshold` 字段
- [x] 清理默认值

---

## Issue #005 — 缩小保存气泡图标（P2）

### bubble_widget.py
- [x] 视觉尺寸从 32×32px 缩小到 24×24px
- [x] 点击热区从 48×48px 缩小到 40×40px
- [x] 阴影、投影参数等比调整
- [x] DPI 自适应缩放逻辑不变
- [x] 测试不同缩放比例下的视觉效果和可点击性

---

## Issue #006 — 点击保存后气泡无视觉反馈（P0，紧急）

### bubble_widget.py
- [x] 排查点击事件处理：确认 mousePressEvent 或点击信号是否正确触发状态切换
- [x] 点击后**立即**取消 3 秒超时定时器（如果没取消，超时淡出会覆盖成功状态）
- [x] 点击后**立即**切换为成功状态（✓ 绿色），不等待 save_completed 信号
- [x] 成功状态启动独立的 1.5 秒展示定时器，到时间后淡出
- [x] 若 save_failed 信号在展示期间到达，立即切换为 ⚠ 红色状态
- [x] 检查动画冲突：淡出动画是否在切换状态前就被触发了
- [x] 测试：点击 → 看到 ✓ 绿色 → 1.5 秒后淡出，全流程验证

---

## Issue #007 — 托盘图标美化（P1）

### 图标生成（assets/）
- [x] 设计圆角矩形 + `M↓` 并排图标，造型与 bubble_widget 气泡完全一致
- [x] 用 Pillow 生成，使用等宽字体（Consolas / Courier New）渲染
- [x] 圆角半径约边长 35%～40%，偏圆润，与气泡保持一致
- [x] 确保 16px 下像素对齐、文字清晰可辨
- [x] 生成 4 种变体：
  - 白色版（深色任务栏用）：正常 100% + 暂停 40% 透明度
  - 黑色版 `#1a1a1a`（浅色任务栏用）：正常 100% + 暂停 40% 透明度
- [x] 每个 .ico 包含 16×16、24×24、32×32、48×48 四种尺寸
- [x] 删除旧的黑底白字 `MD` 图标

### tray_manager.py
- [x] 启动时检测任务栏主题：读取注册表 `HKCU\...\Themes\Personalize\SystemUsesLightTheme`
- [x] 根据主题加载对应配色图标（白色版 / 黑色版）
- [x] 暂停/恢复切换时，切换对应透明度变体

### bubble_widget.py
- [x] 检查气泡的圆角、字体、`M↓` 排版与托盘图标视觉一致
- [x] 圆角半径同步调整为 35%～40%（如果尚未对齐）
- [x] 确保两者同源：用户一眼能关联"托盘图标 = 鼠标旁弹出的气泡"
