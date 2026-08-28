#!/usr/bin/env python3
"""Generate native and HD Chinese labels for the three-day clock."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from build_texture_overlay import render_clock_day_label


NATIVE_SIZE = (48, 27)
HD_SIZE = (768, 432)
LABELS = ("首日", "翌日", "最终日")
FILE_NAMES = ("FirstDay", "SecondDay", "FinalDay")


def write_c_include(path: Path, textures: list[bytes]) -> None:
    data = b"".join(textures)
    lines = [
        "#define CN_CLOCK_DAY_WIDTH 48",
        "#define CN_CLOCK_DAY_HEIGHT 27",
        "#define CN_CLOCK_DAY_COUNT 3",
        "#define CN_CLOCK_DAY_TEX_SIZE (CN_CLOCK_DAY_WIDTH * CN_CLOCK_DAY_HEIGHT)",
        "static const u8 gCnClockDayTex[CN_CLOCK_DAY_COUNT * CN_CLOCK_DAY_TEX_SIZE] = {",
    ]
    for offset in range(0, len(data), 16):
        chunk = data[offset : offset + 16]
        lines.append("    " + ", ".join(f"0x{value:02X}" for value in chunk) + ",")
    lines.append("};")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--native-dir", type=Path, required=True)
    parser.add_argument("--hd-dir", type=Path, required=True)
    parser.add_argument("--c-include", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    args.native_dir.mkdir(parents=True, exist_ok=True)
    args.hd_dir.mkdir(parents=True, exist_ok=True)
    textures: list[bytes] = []
    report = []
    for file_name, label in zip(FILE_NAMES, LABELS):
        hd = render_clock_day_label(HD_SIZE, label, args.font)
        hd_path = args.hd_dir / f"{file_name}.png"
        hd.save(hd_path)

        native = hd.getchannel("A").resize(NATIVE_SIZE, Image.Resampling.LANCZOS)
        native_path = args.native_dir / f"{file_name}.ia8"
        data = bytes(0xF0 | min(15, (value + 8) // 17) for value in native.getdata())
        native_path.write_bytes(data)
        native.resize((480, 270), Image.Resampling.NEAREST).save(
            args.native_dir / f"{file_name}-preview.png"
        )
        textures.append(data)
        report.append({
            "name": file_name,
            "label": label,
            "native": str(native_path),
            "hd": str(hd_path),
        })

    write_c_include(args.c_include, textures)
    if args.report is not None:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
