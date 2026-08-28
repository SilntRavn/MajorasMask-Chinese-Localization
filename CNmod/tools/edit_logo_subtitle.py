#!/usr/bin/env python3
"""Replace the generated logo's lower block with one aligned bilingual row."""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ENGLISH_TOP = "THE LEGEND OF ZELDA"
CHINESE = "魔吉拉的面具"
MAIN_TITLE = "塞尔达传说"


def fitted_font(path: Path, text: str, max_width: int, max_height: int, start: int) -> ImageFont.FreeTypeFont:
    for size in range(start, 9, -1):
        font = ImageFont.truetype(str(path), size)
        box = font.getbbox(text)
        if box[2] - box[0] <= max_width and box[3] - box[1] <= max_height:
            return font
    raise ValueError(f"Unable to fit text: {text}")


def text_mask(text: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    box = font.getbbox(text, stroke_width=1)
    width = box[2] - box[0] + 8
    height = box[3] - box[1] + 8
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    draw.text((4 - box[0], 4 - box[1]), text, font=font, fill=255, stroke_width=1, stroke_fill=255)
    bbox = mask.getbbox()
    return mask.crop(bbox) if bbox else mask


def english_lockup_mask(font_path: Path, max_width: int, max_height: int) -> Image.Image:
    # The two Ms are deliberately oversized, echoing the original wordmark.
    big_m_font = ImageFont.truetype(str(font_path), 128)
    word_font = ImageFont.truetype(str(font_path), 78)
    parts = [
        text_mask("M", big_m_font),
        text_mask("AJORA'S", word_font),
        text_mask("M", big_m_font),
        text_mask("ASK", word_font),
    ]
    part_gaps = (1, 30, 1)
    bottom_width = sum(part.width for part in parts) + sum(part_gaps)
    bottom_height = max(part.height for part in parts)
    bottom = Image.new("L", (bottom_width, bottom_height), 0)
    x = 0
    for index, part in enumerate(parts):
        word_lift = 20 if index in (1, 3) else 0
        bottom.paste(part, (x, max(0, bottom_height - part.height - word_lift)), part)
        x += part.width
        if index < len(part_gaps):
            x += part_gaps[index]

    # The upper English line shares the exact left and right edges of the lower line.
    top_font = fitted_font(font_path, ENGLISH_TOP, bottom.width, round(max_height * 0.32), 72)
    top_raw = text_mask(ENGLISH_TOP, top_font)
    top = top_raw.resize((bottom.width, top_raw.height), Image.Resampling.LANCZOS)
    width = bottom.width
    divider_gap = 13
    divider_height = 4
    height = top.height + divider_gap + divider_height + divider_gap + bottom.height
    lockup = Image.new("L", (width, height), 0)
    lockup.paste(top, ((width - top.width) // 2, 0), top)
    draw = ImageDraw.Draw(lockup)
    divider_y = top.height + divider_gap
    draw.rectangle((0, divider_y, width - 1, divider_y + divider_height - 1), fill=220)
    lockup.paste(bottom, ((width - bottom.width) // 2, divider_y + divider_height + divider_gap), bottom)
    if lockup.height > max_height or lockup.width > max_width:
        scale = min(max_height / lockup.height, max_width / lockup.width)
        lockup = lockup.resize((round(lockup.width * scale), round(lockup.height * scale)), Image.Resampling.LANCZOS)
    return lockup


def textured_fill(mask: Image.Image, seed: int) -> Image.Image:
    random.seed(seed)
    width, height = mask.size
    pixels = []
    for y in range(height):
        vertical = y / max(1, height - 1)
        for x in range(width):
            grain = random.randint(-18, 18)
            mottling = 12 * math.sin(x * 0.13) + 9 * math.sin((x + y) * 0.055)
            value = max(0, min(255, int(197 + 30 * (1 - vertical) + grain + mottling)))
            pixels.append((value, max(55, value - 106), min(255, value + 28), 255))
    fill = Image.new("RGBA", mask.size)
    fill.putdata(pixels)
    fill.putalpha(mask)
    return fill


def rebuild_lower_background(source: Image.Image, split_y: int = 458) -> Image.Image:
    result = source.copy()
    width, height = result.size
    transition = 42
    start_y = split_y - transition
    # Keep the original title untouched, then fade to a clean, nearly-black field.
    clean = Image.new("RGBA", (width, height - start_y), (0, 0, 0, 255))
    pixels = []
    for y in range(clean.height):
        absolute_y = start_y + y
        source_fade = max(0.0, 1.0 - y / transition)
        dark_purple = max(0.0, 1.0 - max(0, absolute_y - split_y) / 180)
        for x in range(width):
            pixels.append((round(18 * dark_purple + 10 * source_fade), round(5 * dark_purple), round(28 * dark_purple + 12 * source_fade), 255))
    clean.putdata(pixels)
    mask = Image.new("L", clean.size, 255)
    mask_pixels = mask.load()
    for y in range(min(transition, clean.height)):
        alpha = round(255 * y / max(1, transition - 1))
        for x in range(width):
            mask_pixels[x, y] = alpha
    result.paste(clean, (0, start_y), mask)
    return result


def generate(source_path: Path, output_path: Path, english_font_path: Path, chinese_font_path: Path,
             subtitle_font_path: Path) -> None:
    source = Image.open(source_path).convert("RGBA")
    image = Image.new("RGBA", source.size, (0, 0, 0, 0))
    width, _ = image.size

    left = round(width * 0.095)
    right = round(width * 0.936)
    row_width = right - left

    main_font = fitted_font(chinese_font_path, MAIN_TITLE, row_width, 245, 286)
    main_mask = text_mask(MAIN_TITLE, main_font)
    main_mask = main_mask.resize((row_width, 245), Image.Resampling.LANCZOS)
    image.alpha_composite(textured_fill(main_mask, 7), (left, 150))

    gap = 50
    max_height = 170

    english_mask = english_lockup_mask(english_font_path, round(row_width * 0.59), max_height)
    chinese_font = fitted_font(subtitle_font_path, CHINESE, row_width * 2, 164, 196)
    chinese_mask = text_mask(CHINESE, chinese_font)

    combined_width = english_mask.width + gap + chinese_mask.width
    # Preserve a large Chinese subtitle and use horizontal compression when needed.
    target_chinese_width = round(row_width * 0.555)
    if chinese_mask.width > target_chinese_width:
        chinese_mask = chinese_mask.resize((target_chinese_width, chinese_mask.height), Image.Resampling.LANCZOS)
    combined_width = english_mask.width + gap + chinese_mask.width
    if english_mask.width + chinese_mask.width > row_width:
        scale = row_width / (english_mask.width + chinese_mask.width)
        english_mask = english_mask.resize(
            (round(english_mask.width * scale), round(english_mask.height * scale)), Image.Resampling.LANCZOS
        )
        chinese_mask = chinese_mask.resize(
            (round(chinese_mask.width * scale), round(chinese_mask.height * scale)), Image.Resampling.LANCZOS
        )
        gap = round(gap * scale)

    # Match the Chinese bottom to the raised ASK, not to the oversized M baseline.
    ask_region = english_mask.crop((round(english_mask.width * 0.80), 0, english_mask.width, english_mask.height))
    ask_bbox = ask_region.getbbox()
    target_chinese_height = ask_bbox[3] if ask_bbox else english_mask.height
    chinese_mask = chinese_mask.resize((chinese_mask.width, target_chinese_height), Image.Resampling.LANCZOS)

    # Stretch only the inter-logo spacing so both outer edges match the main title.
    gap = row_width - english_mask.width - chinese_mask.width
    baseline_center = 500
    english_y = baseline_center - english_mask.height // 2
    # Keep the Chinese top aligned with the English lockup while using the redline height.
    chinese_y = english_y
    chinese_mask = chinese_mask.resize((chinese_mask.width + 8, chinese_mask.height), Image.Resampling.LANCZOS)
    chinese_x = right - chinese_mask.width

    image.alpha_composite(textured_fill(english_mask, 17), (left, english_y))
    image.alpha_composite(textured_fill(chinese_mask, 29), (chinese_x, chinese_y))

    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("Rendered logo is empty")
    padding = 28
    crop = (
        max(0, bbox[0] - padding),
        max(0, bbox[1] - padding),
        min(image.width, bbox[2] + padding),
        min(image.height, bbox[3] + padding),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.crop(crop).save(output_path, format="PNG", optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--english-font", type=Path, required=True)
    parser.add_argument("--chinese-font", type=Path, required=True)
    parser.add_argument("--subtitle-font", type=Path, required=True)
    args = parser.parse_args()
    generate(args.source, args.output, args.english_font, args.chinese_font, args.subtitle_font)


if __name__ == "__main__":
    main()
