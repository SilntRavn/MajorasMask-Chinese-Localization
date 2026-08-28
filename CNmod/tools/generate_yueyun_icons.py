#!/usr/bin/env python3
"""Create the Moonfall Mod thumbnail and rounded Windows launcher icon."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SOURCE_SIZE = 1920
OUTPUT_SIZE = 512
BACKGROUND = (54, 35, 105, 255)
MOD_TEXT_COLOR = (210, 186, 235, 255)
CORNER_RADIUS = 360
FRAME_TRIM = 40


def centered_text_position(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    visual_center_y: int,
) -> tuple[int, int]:
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    x = (SOURCE_SIZE - (right - left)) // 2 - left
    y = visual_center_y - (bottom - top) // 2 - top
    return x, y


def fill_source_corners(source: Image.Image) -> Image.Image:
    image = source.convert("RGBA")
    shape = Image.new("L", image.size, 0)
    ImageDraw.Draw(shape).rounded_rectangle(
        (FRAME_TRIM, FRAME_TRIM,
         SOURCE_SIZE - 1 - FRAME_TRIM, SOURCE_SIZE - 1 - FRAME_TRIM),
        radius=CORNER_RADIUS - FRAME_TRIM,
        fill=255,
    )
    background = Image.new("RGBA", image.size, BACKGROUND)
    background.paste(image, (0, 0), shape)
    return background


def make_mod_icon(source: Image.Image, font_path: Path, label: str) -> Image.Image:
    image = fill_source_corners(source)
    draw = ImageDraw.Draw(image)
    # The subject ends at y=1470 and the original title begins at y=1500.
    # Clear only from the verified empty gap so the lower mask points survive.
    draw.rectangle((0, 1485, SOURCE_SIZE, SOURCE_SIZE), fill=BACKGROUND)
    font = ImageFont.truetype(str(font_path), 235)
    x, y = centered_text_position(draw, label, font, 1690)
    draw.text((x, y), label, font=font, fill=MOD_TEXT_COLOR)
    return image.resize((OUTPUT_SIZE, OUTPUT_SIZE), Image.Resampling.LANCZOS)


def make_launcher_icon(source: Image.Image) -> Image.Image:
    filled = fill_source_corners(source)
    image = Image.new("RGBA", (SOURCE_SIZE, SOURCE_SIZE), BACKGROUND)

    # The original upper composition ends before the old title. Moving the
    # intact crop preserves every outline while centering it in the no-title icon.
    subject = filled.crop((0, 0, SOURCE_SIZE, 1480))
    image.alpha_composite(subject, (0, 110))

    alpha = Image.new("L", image.size, 0)
    ImageDraw.Draw(alpha).rounded_rectangle(
        (0, 0, SOURCE_SIZE - 1, SOURCE_SIZE - 1),
        radius=CORNER_RADIUS,
        fill=255,
    )
    image.putalpha(alpha)
    return image.resize((OUTPUT_SIZE, OUTPUT_SIZE), Image.Resampling.LANCZOS)


def write_windows_icons(image: Image.Image, icon_dir: Path) -> None:
    icon_dir.mkdir(parents=True, exist_ok=True)
    image.save(icon_dir / "512.png")
    for size in (16, 32, 64, 128, 256):
        resized = image.resize((size, size), Image.Resampling.LANCZOS)
        resized.save(icon_dir / f"{size}.ico", format="ICO", sizes=[(size, size)])
    # Windows ICO directory dimensions are one byte; 0 represents 256, not 512.
    # The retail resource file still names this compatibility slot 512.ico.
    image.resize((256, 256), Image.Resampling.LANCZOS).save(
        icon_dir / "512.ico", format="ICO", sizes=[(256, 256)]
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--text-mod-output", type=Path, required=True)
    parser.add_argument("--texture-mod-output", type=Path, required=True)
    parser.add_argument("--launcher-output", type=Path, required=True)
    parser.add_argument("--icon-dir", type=Path, required=True)
    args = parser.parse_args()

    source = Image.open(args.source)
    if source.size != (SOURCE_SIZE, SOURCE_SIZE):
        raise ValueError(f"expected {SOURCE_SIZE}x{SOURCE_SIZE}, got {source.size}")

    text_mod_icon = make_mod_icon(source, args.font, "月陨文本包")
    texture_mod_icon = make_mod_icon(source, args.font, "月陨纹理包")
    launcher_icon = make_launcher_icon(source)
    args.text_mod_output.parent.mkdir(parents=True, exist_ok=True)
    args.texture_mod_output.parent.mkdir(parents=True, exist_ok=True)
    args.launcher_output.parent.mkdir(parents=True, exist_ok=True)
    text_mod_icon.save(args.text_mod_output)
    texture_mod_icon.save(args.texture_mod_output)
    launcher_icon.save(args.launcher_output)
    write_windows_icons(launcher_icon, args.icon_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
