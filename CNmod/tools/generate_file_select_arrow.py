from pathlib import Path

from PIL import Image


def main() -> None:
    legacy_sources = Path(__file__).parents[3] / "assets/legacy-sources"
    source = legacy_sources / "gFileSelBackspaceButtonTex.png"
    output = Path(__file__).parents[1] / "mod/src/generated/file_select_arrow_texture.inc"
    clean_source = legacy_sources / "gFileSelBlankButtonTex.png"
    image = Image.open(source).convert("RGB")
    mask = Image.new("L", image.size, 0)
    pixels = image.load()
    target = mask.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b = pixels[x, y]
            if 24 <= x <= 190 and 16 <= y <= 112 and r < 90 and g < 90 and b < 90:
                target[x, y] = 255
    mask = mask.resize((128, 128), Image.Resampling.LANCZOS)
    values = list(mask.getdata())
    packed = bytes(((values[i] >> 4) << 4) | (values[i + 1] >> 4) for i in range(0, len(values), 2))
    lines = ["static const u8 gCnBackspaceArrowTexture[8192] = {"]
    for i in range(0, len(packed), 16):
        lines.append("    " + ", ".join(f"0x{v:02X}" for v in packed[i:i + 16]) + ",")
    lines.append("};")
    output.write_text("\n".join(lines) + "\n", encoding="ascii")
    clean_target = Path(__file__).parents[1] / "texture-pack-current/CN/File Select Buttons/BackspaceButton.png"
    Image.open(clean_source).convert("RGBA").resize((224, 128), Image.Resampling.LANCZOS).save(clean_target)


if __name__ == "__main__":
    main()
