#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.0.0"]
# ///
"""
将单张角色/道具/场景图自动合成为可灵 4.5 Preview 专用的深色底编号参考拼板（Start Sheet）。

推荐使用 uv 直接免安装运行（也可在已装 pillow 的 python3 环境下运行）：
  uv run make_sheet.py --aspect 21:9 --cols 3 -o sheet.png \
    1_vera.png 3_vera_face.png 5_hill.png \
    2_tim.png 4_tim_face.png 6_slope.png

原帖同款不规则多列布局（按列从上到下编号 1..10）：
  uv run make_sheet.py --aspect 21:9 --layout "2,2,1,2,3" -o sheet.png \
    1_vera.png 2_tim.png \
    3_vera_face.png 4_tim_face.png \
    5_machine.png \
    6_ring.png 7_scan.png \
    8_hill.png 9_oak.png 10_crater.png
"""

from __future__ import annotations

import argparse
import math
import os
import sys
from typing import List, Tuple

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    print("错误：缺少 Pillow 库，请先运行 `pip install pillow`。", file=sys.stderr)
    sys.exit(1)


ASPECT_SIZES = {
    "21:9": (2520, 1080),
    "16:9": (2560, 1440),
    "9:16": (1440, 2560),
    "4:3": (2400, 1800),
    "1:1": (2048, 2048),
}


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def fit_image(img: Image.Image, target_w: int, target_h: int, mode: str, bg: Tuple[int, int, int]) -> Image.Image:
    img = img.convert("RGB")
    if mode == "cover":
        return ImageOps.fit(img, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.35))
    # contain mode: keep full figure/asset without cropping
    fitted = ImageOps.contain(img, (target_w, target_h), method=Image.Resampling.LANCZOS)
    cell = Image.new("RGB", (target_w, target_h), bg)
    offset = ((target_w - fitted.width) // 2, (target_h - fitted.height) // 2)
    cell.paste(fitted, offset)
    return cell


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, number: int, font: ImageFont.ImageFont, badge_size: int) -> None:
    label = str(number)
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x = max(10, badge_size // 4)
    w = max(badge_size, tw + pad_x * 2)
    h = badge_size
    draw.rectangle([x, y, x + w, y + h], fill=(12, 12, 14), outline=(235, 235, 235), width=2)
    tx = x + (w - tw) // 2 - bbox[0]
    ty = y + (h - th) // 2 - bbox[1]
    draw.text((tx, ty), label, fill=(255, 255, 255), font=font)


def parse_weights(weights_str: str | None, count: int) -> List[float]:
    if not weights_str:
        return [1.0] * count
    parts = [float(x.strip()) for x in weights_str.split(",") if x.strip()]
    if len(parts) != count:
        raise ValueError(f"--col-weights 数量 ({len(parts)}) 必须等于列数 ({count})")
    return parts


def build_sheet(
    image_paths: List[str],
    output_path: str,
    aspect: str,
    layout: str | None,
    cols: int | None,
    col_weights: str | None,
    fit_mode: str,
    gap: int,
    margin: int,
) -> None:
    if aspect not in ASPECT_SIZES:
        raise ValueError(f"不支持的画幅 {aspect}，可选：{', '.join(ASPECT_SIZES.keys())}")
    canvas_w, canvas_h = ASPECT_SIZES[aspect]
    bg_color = (14, 15, 18)
    canvas = Image.new("RGB", (canvas_w, canvas_h), bg_color)
    draw = ImageDraw.Draw(canvas)

    # Determine column structure
    if layout:
        col_counts = [int(x.strip()) for x in layout.split(",") if x.strip()]
        expected = sum(col_counts)
        if expected != len(image_paths):
            raise ValueError(f"--layout 总格数 ({expected}) 与传入图片数 ({len(image_paths)}) 不一致")
        num_cols = len(col_counts)
        weights = parse_weights(col_weights, num_cols)
        order_mode = "column-major"
    else:
        num_cols = cols or math.ceil(math.sqrt(len(image_paths)))
        num_rows = math.ceil(len(image_paths) / num_cols)
        col_counts = [num_rows] * num_cols
        weights = parse_weights(col_weights, num_cols)
        order_mode = "row-major"

    usable_w = canvas_w - margin * 2 - gap * (num_cols - 1)
    total_weight = sum(weights)
    col_widths = [int(round(usable_w * w / total_weight)) for w in weights]
    # Adjust rounding drift on last column
    col_widths[-1] += usable_w - sum(col_widths)

    badge_size = max(34, int(min(canvas_w, canvas_h) * 0.042))
    font = load_font(int(badge_size * 0.62))

    # Compute cell boxes in numbering order
    boxes: List[Tuple[int, int, int, int]] = []
    if order_mode == "column-major":
        x = margin
        for c_idx, rows_in_col in enumerate(col_counts):
            cw = col_widths[c_idx]
            usable_h = canvas_h - margin * 2 - gap * (rows_in_col - 1)
            row_h = usable_h // rows_in_col
            y = margin
            for r_idx in range(rows_in_col):
                ch = row_h if r_idx < rows_in_col - 1 else (canvas_h - margin - y)
                boxes.append((x, y, cw, ch))
                y += ch + gap
            x += cw + gap
    else:
        num_rows = col_counts[0]
        usable_h = canvas_h - margin * 2 - gap * (num_rows - 1)
        row_h = usable_h // num_rows
        for idx in range(len(image_paths)):
            r_idx = idx // num_cols
            c_idx = idx % num_cols
            x = margin + sum(col_widths[:c_idx]) + gap * c_idx
            y = margin + r_idx * (row_h + gap)
            cw = col_widths[c_idx]
            ch = row_h if r_idx < num_rows - 1 else (canvas_h - margin - y)
            boxes.append((x, y, cw, ch))

    for idx, (img_path, (x, y, cw, ch)) in enumerate(zip(image_paths, boxes), start=1):
        with Image.open(img_path) as im:
            # Auto-detect light background for contain padding if needed
            sample_bg = bg_color
            if fit_mode == "contain":
                rgb_im = im.convert("RGB")
                sample_bg = rgb_im.getpixel((2, 2)) if rgb_im.width > 4 and rgb_im.height > 4 else bg_color
            panel = fit_image(im, cw, ch, fit_mode, sample_bg)
        canvas.paste(panel, (x, y))
        draw_badge(draw, x + 6, y + 6, idx, font, badge_size)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    canvas.save(output_path, quality=95)
    print(f"已生成 {len(image_paths)} 格编号参考拼板：{output_path} ({canvas_w}x{canvas_h})")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成可灵 4.5 Preview 编号参考拼板（Start Sheet）")
    parser.add_argument("images", nargs="+", help="按编号顺序排列的输入图片路径")
    parser.add_argument("-o", "--output", required=True, help="输出拼板路径（.png 或 .jpg）")
    parser.add_argument("--aspect", default="21:9", choices=list(ASPECT_SIZES.keys()), help="目标视频画幅，默认 21:9")
    parser.add_argument("--layout", default=None, help="自定义每列格数（按列编号），例如 '2,2,1,2,3'")
    parser.add_argument("--cols", type=int, default=None, help="规则网格列数（按行编号），与 --layout 二选一")
    parser.add_argument("--col-weights", default=None, help="各列宽度比例，例如 '0.7,1.0,1.2,1.1,1.3'")
    parser.add_argument("--fit", default="cover", choices=["cover", "contain"], help="图片适配格子的模式：cover(默认裁切填满) 或 contain(完整保留不裁切)")
    parser.add_argument("--gap", type=int, default=12, help="格间距像素，默认 12")
    parser.add_argument("--margin", type=int, default=18, help="外边距像素，默认 18")
    args = parser.parse_args()

    build_sheet(
        image_paths=args.images,
        output_path=args.output,
        aspect=args.aspect,
        layout=args.layout,
        cols=args.cols,
        col_weights=args.col_weights,
        fit_mode=args.fit,
        gap=args.gap,
        margin=args.margin,
    )


if __name__ == "__main__":
    main()
