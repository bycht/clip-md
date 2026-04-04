"""生成托盘图标 — C 字圆环 + 右侧 45° 斜切缺口

生成 4 个 .ico 文件：
  icon_light.ico        纯白轮廓（深色任务栏用）
  icon_light_paused.ico 纯白 40% 透明度
  icon_dark.ico         纯黑轮廓（浅色任务栏用）
  icon_dark_paused.ico  纯黑 40% 透明度

每个 .ico 包含 16×16、24×24、32×32、48×48 四种尺寸。
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

SIZES = [16, 24, 32, 48]
OUTPUT_DIR = Path(__file__).parent / "assets"


def draw_c_ring(size: int, color: tuple[int, int, int, int]) -> Image.Image:
    """在 size×size 透明画布上绘制 C 字圆环图标

    圆环带右侧 45° 斜切缺口，圆角端点（round cap）。
    使用高分辨率绘制后缩小（抗锯齿）。
    """
    # 4x 超采样抗锯齿
    ss = 4
    s = size * ss
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 线条粗细：16px 下约 2px → 占比 12.5%
    stroke = max(round(s * 0.125), 1)
    # 圆环外接矩形，留出 stroke/2 + 1px 的边距
    pad = stroke // 2 + ss  # 额外 ss 像素避免裁切
    bbox = [pad, pad, s - pad, s - pad]

    # 圆弧角度：缺口在右侧 45°
    # 从 45° 到 315°（即右上到右下，缺口朝右）
    start_angle = 45
    end_angle = 315

    draw.arc(bbox, start_angle, end_angle, fill=color, width=stroke)

    # 绘制圆角端点（在圆弧的两个端点画圆形 cap）
    cx = (bbox[0] + bbox[2]) / 2
    cy = (bbox[1] + bbox[3]) / 2
    rx = (bbox[2] - bbox[0]) / 2
    ry = (bbox[3] - bbox[1]) / 2
    cap_r = stroke / 2

    for angle_deg in [start_angle, end_angle]:
        angle_rad = math.radians(angle_deg)
        px = cx + rx * math.cos(angle_rad)
        py = cy - ry * math.sin(angle_rad)
        draw.ellipse(
            [px - cap_r, py - cap_r, px + cap_r, py + cap_r],
            fill=color,
        )

    # 缩小到目标尺寸（抗锯齿）
    img = img.resize((size, size), Image.LANCZOS)
    return img


def generate_ico(name: str, color_rgb: tuple[int, int, int], alpha: int) -> Path:
    """生成一个包含多尺寸的 .ico 文件"""
    color = (*color_rgb, alpha)
    images = [draw_c_ring(sz, color) for sz in SIZES]

    out_path = OUTPUT_DIR / f"{name}.ico"
    # 最大尺寸为基准，其余作为附加尺寸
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
        ("icon_light", WHITE, 255),          # 深色任务栏 — 正常
        ("icon_light_paused", WHITE, 102),   # 深色任务栏 — 暂停 (40%)
        ("icon_dark", BLACK, 255),            # 浅色任务栏 — 正常
        ("icon_dark_paused", BLACK, 102),    # 浅色任务栏 — 暂停 (40%)
    ]

    for name, rgb, alpha in variants:
        path = generate_ico(name, rgb, alpha)
        print(f"  OK {path}")

    print("图标生成完成")


if __name__ == "__main__":
    main()
