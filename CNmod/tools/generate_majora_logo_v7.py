# -*- coding: utf-8 -*-
"""v7: 分隔线右端与 K 右边界(616)持平。"""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import math, random

BASE = Path(r"F:\Code\prj\Z64RE_CN\Z64RE_CN_Mod\CNmod\outputs\logo")
SRC = BASE / "majora-logo-transparent-v6.png"
DST = BASE / "majora-logo-transparent-v7.png"
EN_FONT = Path(__file__).parents[3] / "assets/legacy-sources/ZeldaGlyphs-v2-Deco.otf"
CN_FONT = r"D:/Default/Downloads/华康标题宋.ttf"

TOP_Y = 299
TOP_H = 140
EN_SIZE, EN_TW, EN_H, EN_X, EN_Y = 180, 588, 45, 28, 299
DIV_END = 616   # 与 K 右边界持平

def render_en_top():
    f = ImageFont.truetype(EN_FONT, EN_SIZE)
    m = Image.new("L", (3600, 500), 0)
    d = ImageDraw.Draw(m)
    d.text((10, 10), "THE LEGEND OF ZELDA", font=f, fill=255, stroke_width=1, stroke_fill=255)
    bb = m.getbbox()
    crop = m.crop(bb)
    h0 = crop.resize((round(crop.width * EN_H / (bb[3]-bb[1])), EN_H), Image.Resampling.LANCZOS)
    return h0.resize((EN_TW, EN_H), Image.Resampling.LANCZOS)

CN_TEXT = "魔吉拉的面具"
CN_W = [109, 108, 114, 102, 106, 111]
CN_GAP = 7
CN_RIGHT = 1319

def render_cn_chars():
    f = ImageFont.truetype(CN_FONT, 220)
    imgs = []
    for ch in CN_TEXT:
        m = Image.new("L", (700, 400), 0)
        d = ImageDraw.Draw(m)
        d.text((10, 10), ch, font=f, fill=255, stroke_width=1, stroke_fill=255)
        bb = m.getbbox()
        imgs.append(m.crop(bb))
    return imgs

def textured_fill(mask, seed):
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

def render_ask_k():
    f = ImageFont.truetype(EN_FONT, 150)
    m = Image.new("L", (1200, 300), 0)
    d = ImageDraw.Draw(m)
    d.text((10, 10), "ASK", font=f, fill=255, stroke_width=1, stroke_fill=255)
    bb = m.getbbox()
    crop = m.crop(bb)
    H = 52
    s = H / (bb[3]-bb[1])
    h52 = crop.resize((round(crop.width*s), H), Image.Resampling.LANCZOS)
    def segs(img):
        out=[]; inb=False
        for x in range(img.width):
            if any(img.getpixel((x,y))>0 for y in range(10, 40)) and not inb:
                st=x; inb=True
            elif not any(img.getpixel((x,y))>0 for y in range(10, 40)) and inb:
                out.append((st,x-1)); inb=False
        if inb: out.append((st,img.width-1))
        return out
    ss = segs(h52)
    if len(ss) >= 3:
        s_left = ss[1][0]
        k_mask = h52.crop((ss[2][0], 0, h52.width, H))
        return k_mask, ss[2][0] - s_left
    return None, None

def main():
    src = Image.open(SRC).convert("RGBA")
    out = src.copy()

    for y in range(TOP_Y, TOP_Y + TOP_H):
        for x in range(568, 1320):
            out.putpixel((x, y), (0, 0, 0, 0))

    # 英文上行结尾
    top = render_en_top().convert("L")
    x0 = 568 - EN_X
    seg = top.crop((x0, 0, EN_X + EN_TW - 1 - EN_X + 1, EN_H))
    out.alpha_composite(textured_fill(seg, 17), (568, EN_Y))

    # 分隔线: 28..616 (与 K 右边界持平)
    clean = src.crop((28, 355, 574, 362))
    need = DIV_END - 568 + 1
    out.alpha_composite(clean.crop((0, 0, need, 7)), (568, 355))

    # K
    k_mask, k_off = render_ask_k()
    if k_mask is not None:
        k_x = 533 + k_off
        out.alpha_composite(textured_fill(k_mask, 17), (k_x, 384))
        print("K at x=", k_x, "..", k_x + k_mask.width - 1)

    # 副标题
    chars = render_cn_chars()
    mask = Image.new("L", (1400, TOP_H), 0)
    cursor = CN_RIGHT
    placed = []
    for crop, tw in zip(reversed(chars), reversed(CN_W)):
        s = TOP_H / crop.height
        w0 = round(crop.width * s)
        scaled = crop.resize((w0, TOP_H), Image.Resampling.LANCZOS).resize((tw, TOP_H), Image.Resampling.LANCZOS)
        left = cursor - tw + 1
        placed.append((left, scaled))
        cursor = left - CN_GAP
    placed.reverse()
    for left, img in placed:
        mask.paste(img, (left, 0))
    mask = mask.crop((placed[0][0], 0, CN_RIGHT + 1, TOP_H))
    out.alpha_composite(textured_fill(mask, 29), (placed[0][0], TOP_Y))

    out.save(DST, format="PNG", optimize=True)
    print("saved", DST, out.size)

if __name__ == "__main__":
    main()
