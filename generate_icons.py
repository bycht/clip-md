"""生成托盘图标 — 圆角矩形边框 + M↓ 并排居中

设计：
  - 圆角矩形细线边框（不填充），圆角半径约边长 22%
  - 内部 M↓ 并排居中，等宽字体（Consolas），代码徽章风格
  - M 在左，↓ 在右，整体像文件类型徽章 + 保存动作暗示

生成 4 个 .ico 文件：
  icon_light.ico        纯白（深色任务栏用）
  icon_light_paused.ico 纯白 40% 透明度
  icon_dark.ico         纯黑 #1a1a1a（浅色任务栏用）
  icon_dark_paused.ico  纯黑 40% 透明度

每个 .ico 包含 16×16、24×24、32×32、48×48 四种尺寸。
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import sys

SIZES = [16, 24, 32, 48]
OUTPUT_DIR = Path(__file__).parent / "assets"

# 跨平台字体查找：Consolas(Windows) → Menlo(macOS) → 默认
_FONT_CANDIDATES = [
    "C:/Windows/Fonts/consola.ttf",          # Windows Consolas
    "/System/Library/Fonts/Menlo.ttc",        # macOS Menlo
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",  # Linux DejaVu
]
FONT_PATH = next((p for p in _FONT_CANDIDATES if Path(p).exists()), None)


def draw_badge(size: int, color: tuple[int, int, int, int]) -> Image.Image:
    """在 size×size 透明画布上绘制圆角矩形徽章 + M↓ 文字

    使用 4x 超采样绘制后缩小（抗锯齿）。
    """
    ss = 4
    s = size * ss
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 边框参数
    stroke = max(round(s * 0.06), 1)  # 细线
    pad = stroke  # 边距
    rect = [pad, pad, s - pad - 1, s - pad - 1]
    radius = round(s * 0.22)  # 圆角半径约 22%

    # 绘制圆角矩形边框（不填充）
    draw.rounded_rectangle(rect, radius=radius, outline=color, width=stroke)

    # 绘制 M↓ 文字
    # 字号：填满矩形内部约 55% 高度
    font_size = round(s * 0.42)
    try:
        font = ImageFont.truetype(FONT_PATH, font_size) if FONT_PATH else ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    text = "M\u2193"  # M↓

    # 计算文字位置（居中）
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (s - tw) / 2 - bbox[0]
    ty = (s - th) / 2 - bbox[1]

    draw.text((tx, ty), text, fill=color, font=font)

    # 缩小到目标尺寸（抗锯齿）
    img = img.resize((size, size), Image.LANCZOS)
    return img


def generate_ico(name: str, color_rgb: tuple[int, int, int], alpha: int) -> Path:
    """生成一个包含多尺寸的 .ico 文件"""
    color = (*color_rgb, alpha)
    images = [draw_badge(sz, color) for sz in SIZES]

    out_path = OUTPUT_DIR / f"{name}.ico"
    images[-1].save(
        out_path,
        format="ICO",
        append_images=images[:-1],
    )
    return out_path


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    WHITE = (255, 255, 255)
    BLACK = (26, 26, 26)  # #1a1a1a

    variants = [
        ("icon_light", WHITE, 255),
        ("icon_light_paused", WHITE, 102),
        ("icon_dark", BLACK, 255),
        ("icon_dark_paused", BLACK, 102),
    ]

    for name, rgb, alpha in variants:
        path = generate_ico(name, rgb, alpha)
        print(f"  OK {path}")

    print("done")


if __name__ == "__main__":
    main()
