# TODO_FIX.md — Issue 修复任务

## Issue #003 — 移除双模式（P0，优先修复，影响面最大）

### signal_bus.py
- [ ] `content_detected(str, bool)` → `content_detected(str)`，移除 is_markdown 参数
- [ ] `save_requested(str, bool)` → `save_requested(str)`
- [ ] 删除 `mode_changed(str)` 信号

### config_manager.py
- [ ] 删除 `mode` 字段（"md" / "smart"）
- [ ] 清理相关默认值和读写逻辑

### clipboard_monitor.py
- [ ] 移除模式判断逻辑，检测到 Markdown（打分 ≥ 阈值）即 emit `content_detected(str)`
- [ ] 防误触规则不再区分"仅 MD 模式生效"，统一生效

### markdown_detector.py
- [ ] 无需改动，打分逻辑不变

### bubble_widget.py
- [ ] 移除 `T↓` 图标，只保留 `M↓`
- [ ] 移除 is_markdown 参数相关的图标切换逻辑

### file_saver.py
- [ ] 移除 is_markdown 参数，统一存 `.md` 到根目录
- [ ] 删除 `clipboard/` 子目录创建和 `.txt` 保存逻辑
- [ ] 标题提取逻辑统一为 MD 规则（优先 # 标题，否则正文前 10 字）

### tray_manager.py
- [ ] 删除「智能模式 ☐ / MD模式 ☑」菜单项
- [ ] Tooltip 改为 `ClipMD · 监听中 · 今日已保存 N 条`
- [ ] unsaved_queue 中每条记录移除 is_markdown 标记

---

## Issue #001 — 欢迎窗口毛玻璃 + 跟随系统主题（P1）

### welcome_dialog.py
- [ ] 检测系统主题：读取注册表 `AppsUseLightTheme`，区分浅色/深色
- [ ] 实现 Acrylic Blur 效果（Win10: `SetWindowCompositionAttribute`，Win11: 优先 Mica）
- [ ] 浅色主题：白底半透明 `rgba(255,255,255,0.75)` + 深色文字 + 深色按钮
- [ ] 深色主题：深底半透明 `rgba(30,30,30,0.75)` + 浅色文字 + 浅色按钮
- [ ] 保持圆角无边框 + 柔和投影
- [ ] 测试两种主题下的视觉效果

---

## Issue #002 — 托盘引导动画（P1，依赖 #001 的毛玻璃方案）

### welcome_dialog.py（或新建 tray_guide.py）
- [ ] 欢迎窗口关闭后延迟 300ms 触发引导气泡
- [ ] 引导气泡定位：屏幕右下角托盘区域上方
- [ ] 气泡内容：箭头 + `ClipMD 已在托盘待命 ✨` + 小字 `右键托盘图标可查看更多选项`
- [ ] 气泡风格：毛玻璃 + 跟随系统主题（复用 #001 的主题检测逻辑）
- [ ] 入场动画：从下方滑入 + 淡入（300ms ease-out）
- [ ] 5 秒后自动淡出 / 用户点击任意位置立即消失
- [ ] 仅首次启动出现（可用 config 中加一个 `first_run_guide_shown: true` 标记）

---

## Issue #004 — 去掉 Markdown 打分机制（P1）

### clipboard_monitor.py
- [ ] 剪贴板变化后直接 emit `content_detected(str)`，不再调用 markdown_detector 打分
- [ ] 移除所有打分相关的判断逻辑
- [ ] 仅保留一条防误触：与上一次已保存内容相同时不触发
- [ ] 智能抑制（白名单进程）保持不变

### markdown_detector.py
- [ ] 保留文件但注释掉或标记为 deprecated（避免将来需要时重写）
- [ ] 或直接删除，视情况而定

### config_manager.py
- [ ] 移除 `score_threshold` 字段
- [ ] 清理默认值

---

## Issue #005 — 缩小保存气泡图标（P2）

### bubble_widget.py
- [ ] 视觉尺寸从 32×32px 缩小到 24×24px
- [ ] 点击热区从 48×48px 缩小到 40×40px
- [ ] 阴影、投影参数等比调整
- [ ] DPI 自适应缩放逻辑不变
- [ ] 测试不同缩放比例下的视觉效果和可点击性

---

## Issue #006 — 点击保存后气泡无视觉反馈（P0，紧急）

### bubble_widget.py
- [ ] 排查点击事件处理：确认 mousePressEvent 或点击信号是否正确触发状态切换
- [ ] 点击后**立即**取消 3 秒超时定时器（如果没取消，超时淡出会覆盖成功状态）
- [ ] 点击后**立即**切换为成功状态（✓ 绿色），不等待 save_completed 信号
- [ ] 成功状态启动独立的 1.5 秒展示定时器，到时间后淡出
- [ ] 若 save_failed 信号在展示期间到达，立即切换为 ⚠ 红色状态
- [ ] 检查动画冲突：淡出动画是否在切换状态前就被触发了
- [ ] 测试：点击 → 看到 ✓ 绿色 → 1.5 秒后淡出，全流程验证

---

## Issue #007 — 托盘图标美化（P1）

### 图标生成（assets/）
- [x] 设计圆角矩形 + `M↓` 并排图标（M 在左，↓ 在右，Consolas 等宽字体）
- [x] 用 Pillow 生成（generate_icons.py），4x 超采样抗锯齿
- [x] 圆角矩形圆角半径约边长 22%，细线不填充
- [x] 16px/24px/32px/48px 均清晰可辨
- [x] 生成 4 种变体：
  - `icon_light.ico`：白色版正常 + `icon_light_paused.ico`：暂停 40%
  - `icon_dark.ico`：黑色版正常 + `icon_dark_paused.ico`：暂停 40%
- [x] 每个 .ico 包含 16×16、24×24、32×32、48×48 四种尺寸
- [x] 旧图标已在上次提交中删除

### tray_manager.py（上次提交已完成）
- [x] 启动时检测任务栏主题：读取注册表 `SystemUsesLightTheme`
- [x] 根据主题加载对应配色图标（白色版 / 黑色版）
- [x] 暂停/恢复切换时，切换对应透明度变体
- [x] 每次 _update_icon 时实时检测主题
