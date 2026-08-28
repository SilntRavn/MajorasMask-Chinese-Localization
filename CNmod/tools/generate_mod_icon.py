#!/usr/bin/env python3
"""Generate the square Moonfall Chinese mod thumbnail."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


SIZE = 512


def centered_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, y: int) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    x = (SIZE - (bbox[2] - bbox[0])) // 2 - bbox[0]
    draw.text((x + 3, y + 5), text, font=font, fill=(4, 15, 18, 150))
    draw.text((x, y), text, font=font, fill=(255, 245, 217, 255))


def generate(font_path: Path) -> Image.Image:
    image = Image.new("RGBA", (SIZE, SIZE), (14, 34, 37, 255))
    pixels = image.load()
    for y in range(SIZE):
        for x in range(SIZE):
            distance = math.hypot(x - 256, y - 230) / 360
            glow = max(0.0, 1.0 - distance)
            pixels[x, y] = (
                round(12 + 15 * glow),
                round(31 + 34 * glow),
                round(35 + 31 * glow),
                255,
            )

    glow_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    glow_draw.ellipse((95, 38, 365, 308), fill=(57, 239, 211, 95))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(34))
    image.alpha_composite(glow_layer)

    moon = Image.new("RGBA", image.size, (0, 0, 0, 0))
    moon_draw = ImageDraw.Draw(moon)
    moon_draw.ellipse((112, 45, 354, 287), fill=(255, 245, 217, 255))
    moon_draw.ellipse((189, 24, 382, 244), fill=(18, 47, 49, 255))
    moon_draw.ellipse((143, 78, 173, 108), fill=(203, 195, 171, 115))
    moon_draw.ellipse((156, 132, 195, 170), fill=(203, 195, 171, 90))
    moon_draw.ellipse((125, 186, 153, 214), fill=(203, 195, 171, 90))
    image.alpha_composite(moon)

    trail = Image.new("RGBA", image.size, (0, 0, 0, 0))
    trail_draw = ImageDraw.Draw(trail)
    trail_draw.line((314, 65, 432, 226), fill=(253, 60, 93, 220), width=18)
    trail_draw.line((334, 73, 450, 201), fill=(255, 245, 217, 135), width=5)
    trail_draw.polygon(((421, 203), (466, 231), (431, 238)), fill=(253, 60, 93, 230))
    image.alpha_composite(trail.filter(ImageFilter.GaussianBlur(1.2)))

    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(font_path), 150)
    centered_text(draw, "月陨", font, 304)
    draw.rounded_rectangle((86, 463, 426, 469), radius=3, fill=(57, 239, 211, 210))
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generate(args.font).save(args.output)


if __name__ == "__main__":
    main()
