#!/usr/bin/env python3
"""Generate native IA8 and 8x HD title-screen additions."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HD_SCALE = 8
TITLE_TEXT = "塞尔达传说 魔吉拉的面具"
PRESS_START_TEXT = "按 START 继续"
TITLE_NATIVE_SIZE = (160, 24)
PRESS_START_NATIVE_SIZE = (96, 16)


def fit_font(font_path: Path, text: str, max_width: int, max_height: int, start: int) -> ImageFont.FreeTypeFont:
    size = start
    while size > 6:
        font = ImageFont.truetype(str(font_path), size)
        box = font.getbbox(text)
        if (box[2] - box[0]) <= max_width and (box[3] - box[1]) <= max_height:
            return font
        size -= 1
    return ImageFont.truetype(str(font_path), 6)


def render_mask(text: str, font: ImageFont.FreeTypeFont, width: int, height: int,
                italic_degrees: float = 0.0, stroke: int = 0) -> Image.Image:
    box = font.getbbox(text, stroke_width=stroke)
    ink_w = box[2] - box[0]
    ink_h = box[3] - box[1]
    canvas = Image.new("L", (width + 32, height + 16), 0)
    draw = ImageDraw.Draw(canvas)
    x = (canvas.width - ink_w) // 2 - box[0]
    y = (canvas.height - ink_h) // 2 - box[1]
    draw.text((x, y), text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    if italic_degrees:
        shear = math.tan(math.radians(italic_degrees))
        shift = int(math.ceil(height * shear)) + 4
        canvas = canvas.transform(
            (canvas.width + shift, canvas.height),
            Image.Transform.AFFINE,
            (1, shear, -shear * canvas.height, 0, 1, 0),
            resample=Image.Resampling.BICUBIC,
        )
    bbox = canvas.getbbox()
    if bbox is None:
        return Image.new("L", (width, height), 0)
    cropped = canvas.crop(bbox)
    result = Image.new("L", (width, height), 0)
    result.paste(cropped, ((width - cropped.width) // 2, (height - cropped.height) // 2))
    return result


def make_ia8(mask: Image.Image, textured: bool) -> bytes:
    pixels = list(mask.getdata())
    result = bytearray()
    for index, alpha in enumerate(pixels):
        if not textured:
            intensity = 255
        else:
            x = index % mask.width
            y = index // mask.width
            highlight = int(18 * (1.0 - y / max(1, mask.height - 1)))
            grain = ((x * 17 + y * 31) % 9) - 4
            intensity = max(120, min(255, 205 + highlight + grain))
        # N64 IA8 stores 4-bit intensity and 4-bit alpha in one byte.
        result.append((intensity & 0xF0) | (alpha >> 4))
    return bytes(result)


def make_title_texture(mask: Image.Image) -> Image.Image:
    width, height = mask.size
    texture = Image.new("L", mask.size, 0)
    pixels = texture.load()
    for y in range(height):
        vertical = 244 - round(55 * y / max(1, height - 1))
        for x in range(width):
            grain = ((x * 17 + y * 31) % 13) - 6
            pixels[x, y] = max(150, min(255, vertical + grain))

    highlight = mask.transform(
        mask.size, Image.Transform.AFFINE, (1, 0, 0, 0, 1, 2 * HD_SCALE),
        resample=Image.Resampling.BICUBIC,
    )
    edge = Image.new("L", mask.size, 0)
    edge_pixels = edge.load()
    mask_pixels = mask.load()
    highlight_pixels = highlight.load()
    for y in range(height):
        for x in range(width):
            edge_pixels[x, y] = max(0, mask_pixels[x, y] - highlight_pixels[x, y])
    texture.paste(255, mask=edge.point(lambda value: min(255, value * 2)))

    rgba = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    rgba.putalpha(mask)
    rgba.putdata([
        (value, value, value, alpha)
        for value, alpha in zip(texture.getdata(), mask.getdata())
    ])
    return rgba


def make_plain_texture(mask: Image.Image) -> Image.Image:
    rgba = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    rgba.putalpha(mask)
    return rgba


def tint_texture(texture: Image.Image, color: tuple[int, int, int]) -> Image.Image:
    tinted = Image.new("RGBA", texture.size, (*color, 0))
    source = texture.convert("RGBA")
    tinted.putdata([
        (
            round(color[0] * r / 255),
            round(color[1] * g / 255),
            round(color[2] * b / 255),
            a,
        )
        for r, g, b, a in source.getdata()
    ])
    return tinted


def write_include(path: Path, entries: list[tuple[str, str, int, int, bytes]]) -> None:
    lines: list[str] = []
    for macro_name, symbol_name, width, height, data in entries:
        lines.extend([
            f"#define {macro_name}_WIDTH {width}",
            f"#define {macro_name}_HEIGHT {height}",
            f"static const u8 {symbol_name}[{width} * {height}] = {{",
        ])
        for offset in range(0, len(data), 16):
            lines.append("    " + ", ".join(f"0x{v:02X}" for v in data[offset:offset + 16]) + ",")
        lines.append("};")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title-font", type=Path, required=True)
    parser.add_argument("--text-font", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--preview-dir", type=Path, required=True)
    parser.add_argument("--hd-dir", type=Path)
    parser.add_argument("--native-dir", type=Path)
    args = parser.parse_args()

    # Keep the Chinese subtitle visually subordinate to the original English subtitle.
    title_font = fit_font(args.title_font, TITLE_TEXT, 142, 18, 20)
    # Slightly enlarge the prompt from the previous compact version without returning
    # to the oversized early variants.
    text_font = fit_font(args.text_font, PRESS_START_TEXT, 60, 8, 9)
    title_mask = render_mask(TITLE_TEXT, title_font, *TITLE_NATIVE_SIZE, 0, 0)
    press_mask = render_mask(PRESS_START_TEXT, text_font, *PRESS_START_NATIVE_SIZE, 5, 0)
    title_ia8 = make_ia8(title_mask, False)
    press_ia8 = make_ia8(press_mask, False)

    args.preview_dir.mkdir(parents=True, exist_ok=True)
    title_mask.save(args.preview_dir / "title-subtitle-mask.png")
    press_mask.save(args.preview_dir / "press-start-mask.png")

    hd_dir = args.hd_dir or args.preview_dir
    hd_dir.mkdir(parents=True, exist_ok=True)
    hd_title_font = ImageFont.truetype(str(args.title_font), title_font.size * HD_SCALE)
    hd_press_font = ImageFont.truetype(str(args.text_font), text_font.size * HD_SCALE)
    hd_title_mask = render_mask(
        TITLE_TEXT, hd_title_font,
        TITLE_NATIVE_SIZE[0] * HD_SCALE, TITLE_NATIVE_SIZE[1] * HD_SCALE,
        0, 0,
    )
    hd_press_mask = render_mask(
        PRESS_START_TEXT, hd_press_font,
        PRESS_START_NATIVE_SIZE[0] * HD_SCALE, PRESS_START_NATIVE_SIZE[1] * HD_SCALE,
        5, 0,
    )
    title_texture = make_plain_texture(hd_title_mask)
    press_texture = make_plain_texture(hd_press_mask)
    title_texture.save(hd_dir / "TitleSubtitle.png")
    press_texture.save(hd_dir / "PressStart.png")

    preview = Image.new("RGBA", (320 * HD_SCALE, 240 * HD_SCALE), (8, 7, 13, 255))
    preview.alpha_composite(
        tint_texture(title_texture, (208, 102, 222)),
        (80 * HD_SCALE, 142 * HD_SCALE),
    )
    shadow = tint_texture(press_texture, (0, 0, 0))
    preview.alpha_composite(shadow, (113 * HD_SCALE, 173 * HD_SCALE))
    preview.alpha_composite(
        tint_texture(press_texture, (255, 30, 30)),
        (112 * HD_SCALE, 172 * HD_SCALE),
    )
    preview.save(hd_dir / "title-screen-dark-preview.png")

    native_dir = args.native_dir or args.preview_dir
    native_dir.mkdir(parents=True, exist_ok=True)
    (native_dir / "TitleSubtitle.ia8").write_bytes(title_ia8)
    (native_dir / "PressStart.ia8").write_bytes(press_ia8)
    write_include(args.output, [
        ("CN_TITLE_SCREEN_SUBTITLE", "gCnTitleScreenSubtitleTex", *TITLE_NATIVE_SIZE, title_ia8),
        ("CN_TITLE_SCREEN_PRESS_START", "gCnTitleScreenPressStartTex", *PRESS_START_NATIVE_SIZE, press_ia8),
    ])
    print("title textures generated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
