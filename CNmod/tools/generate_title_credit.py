#!/usr/bin/env python3
"""Generate the title-screen translation credit in native and HD forms."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont


HD_SIZE = (2048, 128)
NATIVE_SIZE = (256, 16)
YEAR_PREFIX = "2026"
CHINESE_TEXT = "月陨中文译本"
LATIN_SUFFIX = "SilntRavn"
YEAR_FONT_SIZE = 120
CHINESE_FONT_SIZE = 82
SUFFIX_FONT_SIZE = 60
COPYRIGHT_GAP = 21
YEAR_CHINESE_GAP = 11
SEPARATOR_LEFT_GAP = 19
SEPARATOR_RIGHT_GAP = 24
SEPARATOR_WIDTH = 4
SEPARATOR_HEIGHT = 52
MAX_INK_WIDTH = 1960


def _ink_centered_y(font: ImageFont.FreeTypeFont, text: str) -> float:
    box = font.getbbox(text)
    return (HD_SIZE[1] - (box[3] - box[1])) / 2 - box[1]


def _extract_copyright(source: Image.Image) -> Image.Image:
    alpha = source.getchannel("A")
    left, top, _, bottom = alpha.getbbox() or (0, 0, 0, 0)
    right = left
    while right < source.width and alpha.crop((right, 0, right + 1, source.height)).getbbox():
        right += 1
    return source.crop((left, top, right, bottom))


def render_title_credit(
    year_font_path: Path,
    chinese_font_path: Path,
    suffix_font_path: Path,
    copyright_texture_path: Path,
) -> Image.Image:
    year_font = ImageFont.truetype(str(year_font_path), YEAR_FONT_SIZE)
    chinese_font = ImageFont.truetype(str(chinese_font_path), CHINESE_FONT_SIZE)
    suffix_font = ImageFont.truetype(str(suffix_font_path), SUFFIX_FONT_SIZE)
    prefix_width = year_font.getlength(YEAR_PREFIX)
    chinese_width = chinese_font.getlength(CHINESE_TEXT)
    suffix_width = suffix_font.getlength(LATIN_SUFFIX)
    text_width = (
        prefix_width + chinese_width + suffix_width
        + YEAR_CHINESE_GAP + SEPARATOR_LEFT_GAP + SEPARATOR_RIGHT_GAP
        + SEPARATOR_WIDTH
    )
    working = Image.new(
        "RGBA", (math.ceil(text_width) + 8, HD_SIZE[1]), (255, 255, 255, 0)
    )
    draw = ImageDraw.Draw(working)
    x = 4
    draw.text(
        (round(x), round(_ink_centered_y(year_font, YEAR_PREFIX))),
        YEAR_PREFIX, font=year_font, fill=(255, 255, 255, 255),
    )
    x += prefix_width + YEAR_CHINESE_GAP
    draw.text(
        (round(x), round(_ink_centered_y(chinese_font, CHINESE_TEXT))),
        CHINESE_TEXT, font=chinese_font, fill=(255, 255, 255, 255),
    )
    x += chinese_width + SEPARATOR_LEFT_GAP
    separator_top = (HD_SIZE[1] - SEPARATOR_HEIGHT) // 2
    draw.rectangle(
        (round(x), separator_top, round(x) + SEPARATOR_WIDTH - 1,
         separator_top + SEPARATOR_HEIGHT - 1),
        fill=(255, 255, 255, 255),
    )
    x += SEPARATOR_WIDTH + SEPARATOR_RIGHT_GAP
    draw.text(
        (round(x), round(_ink_centered_y(suffix_font, LATIN_SUFFIX))),
        LATIN_SUFFIX, font=suffix_font, fill=(255, 255, 255, 255),
    )
    bbox = working.getchannel("A").getbbox()
    if bbox is None:
        return Image.new("RGBA", HD_SIZE, (255, 255, 255, 0))
    text_ink = working.crop((bbox[0], 0, bbox[2], HD_SIZE[1]))
    copyright = _extract_copyright(
        Image.open(copyright_texture_path).convert("RGBA")
    )
    # The original source stores the visible © shape in luminance, while its
    # PNG alpha also covers the black interior. Convert luminance to
    # transparency before compositing so the native IA8 fallback does not turn
    # the symbol into a solid white disc.
    copyright_alpha = ImageChops.multiply(
        copyright.convert("L"), copyright.getchannel("A")
    )
    copyright = Image.new("RGBA", copyright.size, (255, 255, 255, 0))
    copyright.putalpha(copyright_alpha)
    max_text_width = MAX_INK_WIDTH - copyright.width - COPYRIGHT_GAP
    if text_ink.width > max_text_width:
        text_ink = text_ink.resize(
            (max_text_width, text_ink.height), Image.Resampling.LANCZOS
        )
    group_width = copyright.width + COPYRIGHT_GAP + text_ink.width
    group_left = (HD_SIZE[0] - group_width) // 2
    image = Image.new("RGBA", HD_SIZE, (255, 255, 255, 0))
    image.alpha_composite(
        copyright, (group_left, (HD_SIZE[1] - copyright.height) // 2)
    )
    image.alpha_composite(text_ink, (group_left + copyright.width + COPYRIGHT_GAP, 0))
    image._copyright_source = (
        copyright,
        (round(group_left / 8), round((HD_SIZE[1] - copyright.height) / 16)),
    )
    return image


def pack_ia8(image: Image.Image) -> bytes:
    alpha = image.getchannel("A").resize(NATIVE_SIZE, Image.Resampling.LANCZOS)
    # The embedded native texture must retain Nintendo's original copyright
    # glyph at native pixels.  Resampling the complete HD line turns the
    # small glyph into a soft blob, so replace only that crop with a nearest
    # reduction of the source's native (8x upscaled) pixels.
    source = getattr(image, "_copyright_source", None)
    if source is not None:
        source_crop, target = source
        native_crop = source_crop.resize(
            ((source_crop.width + 4) // 8, (source_crop.height + 4) // 8),
            Image.Resampling.LANCZOS,
        )
        alpha.paste(native_crop.getchannel("A"), target)
    return bytes(0xF0 | ((value + 8) // 17) for value in alpha.getdata())


def write_c_include(path: Path, texture: bytes) -> None:
    lines = [
        f"#define CN_TITLE_CREDIT_TEX_WIDTH {NATIVE_SIZE[0]}",
        f"#define CN_TITLE_CREDIT_TEX_HEIGHT {NATIVE_SIZE[1]}",
        "static const u8 gCnTitleCreditTex[CN_TITLE_CREDIT_TEX_WIDTH *",
        "                                  CN_TITLE_CREDIT_TEX_HEIGHT] = {",
    ]
    for offset in range(0, len(texture), 16):
        chunk = texture[offset : offset + 16]
        lines.append("    " + ", ".join(f"0x{value:02X}" for value in chunk) + ",")
    lines.append("};")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--year-font", type=Path, required=True)
    parser.add_argument("--chinese-font", type=Path, required=True)
    parser.add_argument("--suffix-font", type=Path, required=True)
    parser.add_argument("--copyright-texture", type=Path, required=True)
    parser.add_argument("--png", type=Path, required=True)
    parser.add_argument("--ia8", type=Path, required=True)
    parser.add_argument("--c-include", type=Path, required=True)
    args = parser.parse_args()

    image = render_title_credit(
        args.year_font, args.chinese_font, args.suffix_font, args.copyright_texture
    )
    texture = pack_ia8(image)
    args.png.parent.mkdir(parents=True, exist_ok=True)
    args.ia8.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.png)
    args.ia8.write_bytes(texture)
    write_c_include(args.c_include, texture)


if __name__ == "__main__":
    main()
