#!/usr/bin/env python3
"""Build the native 8x16 HUD digit atlas from the HD Chinese textures."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from build_texture_overlay import render_label


DIGIT_SIZE = (8, 16)


def write_c_include(path: Path, atlas: bytes) -> None:
    lines = [
        "#define CN_COUNTER_DIGIT_WIDTH 8",
        "#define CN_COUNTER_DIGIT_HEIGHT 16",
        "#define CN_COUNTER_DIGIT_COUNT 10",
        "static const u8 gCnCounterDigitTex[CN_COUNTER_DIGIT_WIDTH *",
        "                                   CN_COUNTER_DIGIT_HEIGHT *",
        "                                   CN_COUNTER_DIGIT_COUNT] = {",
    ]
    for offset in range(0, len(atlas), 16):
        chunk = atlas[offset : offset + 16]
        lines.append("    " + ", ".join(f"0x{value:02X}" for value in chunk) + ",")
    lines.append("};")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def main() -> None:
    parser = argparse.ArgumentParser()
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--source-dir", type=Path)
    source_group.add_argument("--font", type=Path)
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--c-include", type=Path, required=True)
    args = parser.parse_args()

    args.raw_dir.mkdir(parents=True, exist_ok=True)
    atlas = bytearray()
    preview = Image.new("L", (DIGIT_SIZE[0] * 10, DIGIT_SIZE[1]), 0)
    for digit in range(10):
        if args.font is not None:
            source = render_label(
                (64, 128), str(digit), args.font, 5.0, (255, 245, 217)
            )
        else:
            source = Image.open(args.source_dir / f"Digit{digit}.png").convert("RGBA")
        glyph = source.getchannel("A").resize(DIGIT_SIZE, Image.Resampling.LANCZOS)
        if digit == 7:
            # RT64 v5 otherwise gives this glyph the same hash as the final-hours
            # clock colon. A value of 1 is visually transparent but makes the
            # counter glyph uniquely addressable by the HD texture pack.
            glyph.putpixel((0, 0), 1)
        data = bytes(glyph.getdata())
        (args.raw_dir / f"Digit{digit}.i8").write_bytes(data)
        atlas.extend(data)
        preview.paste(glyph, (digit * DIGIT_SIZE[0], 0))
    preview.resize((800, 160), Image.Resampling.NEAREST).save(
        args.raw_dir / "digits-preview.png"
    )
    write_c_include(args.c_include, bytes(atlas))


if __name__ == "__main__":
    main()
