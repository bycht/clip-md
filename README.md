# ClipMD

Windows 系统托盘工具，自动检测剪贴板中的 Markdown 内容，鼠标旁弹出气泡一键保存为 `.md` 文件。

## 功能

- **剪贴板监听** — 事件驱动，零轮询，不占 CPU
- **鼠标旁气泡** — 检测到内容后在鼠标旁弹出 `M↓` 小图标，左键点击即保存
- **智能抑制** — 在 VS Code / Typora / Obsidian 等编辑器中复制时不弹气泡
- **全局快捷键** — `Ctrl+Alt+M` 强制保存当前剪贴板为 Markdown
- **系统托盘** — 右键菜单管理保存路径、暂停监听、开机自启等
- **高 DPI 适配** — 支持 4K 屏幕和各种缩放比例
- **深色/浅色主题** — 自动跟随 Windows 系统主题

## 安装

### 方式一：下载 exe（推荐）

从 [Releases](https://github.com/fluten/ClipMD/releases) 页面下载最新的 `ClipMD.exe`，双击运行即可。

### 方式二：从源码运行

```bash
git clone https://github.com/fluten/ClipMD.git
cd ClipMD
pip install -r requirements.txt
python main.py
```

## 使用

1. 首次启动会弹出欢迎窗口，选择文件保存路径
2. 复制任意文本后，鼠标旁会弹出 `M↓` 小图标
3. **左键点击** 图标即保存为 `.md` 文件，图标变绿色 `✓` 表示成功
4. **右键点击** 图标或 **3 秒不操作** 则忽略
5. 右键系统托盘图标可以：
   - 设置/打开保存文件夹
   - 查看最近未保存的内容
   - 暂停/恢复监听
   - 设置开机自启

### 文件命名

保存的文件自动命名为 `YYYY-MM-DD_标题前10字.md`，标题优先从 `# ` 标题行提取。

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl+Alt+M` | 强制保存当前剪贴板为 .md |

## 从源码打包

```bash
pip install pyinstaller
pyinstaller ClipMD.spec --clean -y
```

生成的 `ClipMD.exe` 在 `dist/` 目录下。

## 系统要求

- Windows 10 / 11
- 无其他依赖（exe 已包含所有运行时）

## 技术栈

- Python 3.10+ / PyQt6 / pywin32 / keyboard
- PyInstaller 打包

## 许可

MIT License
