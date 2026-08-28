# -*- coding: utf-8 -*-
"""v8: 主标题替换为 34.png，下部不变。"""
from pathlib import Path
from PIL import Image

BASE = Path(r"F:\Code\prj\Z64RE_CN\Z64RE_CN_Mod\CNmod\outputs\logo")
SRC = BASE / "majora-logo-transparent-v7.png"
DST = BASE / "majora-logo-transparent-v8.png"
TITLE_IMG = r"D:/Default/Desktop/34.png"

# v7 主标题区域: x=28..1319 (1292), y=28..272 (245), 中心 (674, 150)
AREA_CX, AREA_CY = 674, 150
AREA_W = 1292

def main():
    v7 = Image.open(SRC).convert("RGBA")
    out = v7.copy()

    # 1) 擦除旧主标题
    for y in range(28, 273):
        for x in range(28, 1320):
            out.putpixel((x, y), (0, 0, 0, 0))

    # 2) 载入 34.png
    img = Image.open(TITLE_IMG).convert("RGBA")
    a = img.getchannel("A")
    bbox = a.getbbox()
    cw, ch = bbox[2]-bbox[0], bbox[3]-bbox[1]
    print("34.png 内容:", bbox, "w:", cw, "h:", ch)

    # 3) 按内容宽度缩放到 1292，保持比例
    scale = AREA_W / cw
    new_w = round(img.width * scale)
    new_h = round(img.height * scale)
    scaled = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # 4) 内容中心对齐到 (674, 150)
    content_w = round(cw * scale)
    content_h = round(ch * scale)
    left = AREA_CX - content_w // 2 - round(bbox[0] * scale)
    top = AREA_CY - content_h // 2 - round(bbox[1] * scale)
    print("缩放:", scale, "new size:", (new_w, new_h), "放置位置:", (left, top))
    print("内容范围: x=", left + round(bbox[0]*scale), "..", left + round(bbox[0]*scale) + content_w - 1,
          " y=", top + round(bbox[1]*scale), "..", top + round(bbox[1]*scale) + content_h - 1)

    out.alpha_composite(scaled, (left, top))

    out.save(DST, format="PNG", optimize=True)
    print("saved", DST, out.size)

if __name__ == "__main__":
    main()
