from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "fonts" / "图片.webp"
font_path = ROOT / "fonts" / "华康新综艺体.ttf"
output = ROOT / "fonts" / "MM-Recompiled-CN-Teaser-16x9-safe.png"

image = Image.open(source).convert("RGBA")
width, height = image.size
safe_left = (width - round(height * 4 / 3)) // 2
safe_right = width - safe_left
center_x = (safe_left + safe_right) // 2


def draw_sheared(text: str, y: int, size: int) -> None:
    font = ImageFont.truetype(str(font_path), size)
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    box = probe.textbbox((0, 0), text, font=font, stroke_width=5)
    text_w = box[2] - box[0]
    text_h = box[3] - box[1]
    layer = Image.new("RGBA", (text_w + 24, text_h + 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.text(
        (12 - box[0], 12 - box[1]),
        text,
        font=font,
        fill="#FFF5D9",
        stroke_width=5,
        stroke_fill="#17151D",
    )
    shear = 0.1405  # tan(8 degrees), matching the in-game title treatment
    sheared = layer.transform(
        (layer.width + round(layer.height * shear), layer.height),
        Image.Transform.AFFINE,
        (1, shear, -layer.height * shear, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    x = center_x - sheared.width // 2
    image.alpha_composite(sheared, (x, y))


draw_sheared("塞尔达传说 魔吉拉的面具", 24, 52)
draw_sheared("重编译版", 83, 52)
draw_sheared("完全汉化预告", 350, 58)
image.save(output)
print(output)
