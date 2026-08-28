#!/usr/bin/env python3
"""Pack the existing MM Reloaded message-button images as 128x128 I4 textures."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


BUTTON_FILES = (
    "gMsgCharB0ButtonATex.png",
    "gMsgCharB1ButtonBTex.png",
    "gMsgCharB2ButtonCTex.png",
    "gMsgCharB3ButtonLTex.png",
    "gMsgCharB4ButtonRTex.png",
    "gMsgCharB5ButtonZTex.png",
    "gMsgCharB6ButtonCUpTex.png",
    "gMsgCharB7ButtonCDownTex.png",
    "gMsgCharB8ButtonCLeftTex.png",
    "gMsgCharB9ButtonCRightTex.png",
    "gMsgCharBAZTargetSignTex.png",
    "gMsgCharBBControlStickTex.png",
)
BUTTON_SUBTEXEL_X_SHIFT = 2.56


def centered_alpha(image: Image.Image) -> Image.Image:
    alpha = image.convert("RGBA").getchannel("A")
    if alpha.size != (128, 128):
        raise ValueError(f"button texture must be 128x128, got {alpha.size}")
    bounds = alpha.getbbox()
    if bounds is None:
        raise ValueError("button texture has no visible pixels")
    left, top, right, bottom = bounds
    width = right - left
    height = bottom - top
    centered = Image.new("L", alpha.size, 0)
    centered.paste(
        alpha.crop(bounds),
        ((alpha.width - width) // 2, (alpha.height - height) // 2),
    )
    # One source texel is 10/128 screen pixels. Shift the alpha mask by 2.56
    # texels to produce the requested +0.2px visual offset without changing
    # the runtime character advance.
    return centered.transform(
        centered.size,
        Image.Transform.AFFINE,
        (1, 0, -BUTTON_SUBTEXEL_X_SHIFT, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )


def pack_i4(image: Image.Image) -> bytes:
    alpha = centered_alpha(image)
    pixels = list(alpha.getdata())
    return bytes(
        ((pixels[index] >> 4) << 4) | (pixels[index + 1] >> 4)
        for index in range(0, len(pixels), 2)
    )


def format_bytes(data: bytes) -> str:
    lines = []
    for index in range(0, len(data), 16):
        lines.append("    " + ", ".join(f"0x{value:02X}" for value in data[index:index + 16]) + ",")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    textures = []
    for name in BUTTON_FILES:
        path = args.source / name
        if not path.exists():
            raise FileNotFoundError(path)
        textures.append(pack_i4(Image.open(path)))

    flat = b"".join(textures)
    content = (
        "#define CN_BUTTON_ICON_COUNT 12\n"
        "#define CN_BUTTON_ICON_BYTES 8192\n\n"
        "static const u8 gCnButtonIconTextures[CN_BUTTON_ICON_COUNT][CN_BUTTON_ICON_BYTES] = {\n"
        + "\n".join("{\n" + format_bytes(texture) + "\n}," for texture in textures)
        + "\n};\n"
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="ascii", newline="\n")
    print(f"button icons: {len(textures)}")
    print(f"texture bytes: {len(flat)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
