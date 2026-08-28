#!/usr/bin/env python3
"""Build the current English/Chinese terminology inventory and official sources."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

KEY_ENGLISH = {
    "AllNightMask": "All-Night Mask",
    "BigKey": "Boss Key",
    "BombBag20": "Bomb Bag",
    "BombBag30": "Big Bomb Bag",
    "BombBag40": "Biggest Bomb Bag",
    "BombersNotebook": "Bombers' Notebook",
    "BunnyHood": "Bunny Hood",
    "CaptainsHat": "Captain's Hat",
    "CircusLeadersMask": "Circus Leader's Mask",
    "CouplesMask": "Couple's Mask",
    "DonGerosMask": "Don Gero's Mask",
    "ElegyOfEmptyness": "Elegy of Emptiness",
    "EponasSong": "Epona's Song",
    "FierceDeitysMask": "Fierce Deity's Mask",
    "FullMilk": "Milk",
    "GarosMask": "Garo's Mask",
    "GiantsMask": "Giant's Mask",
    "GohtsRemains": "Goht's Remains",
    "GreatFairysMask": "Great Fairy's Mask",
    "GreatFairysSword": "Great Fairy's Sword",
    "GyorgsRemains": "Gyorg's Remains",
    "HalfMilk": "Milk (1/2)",
    "HerosBow": "Hero's Bow",
    "HerosShield": "Hero's Shield",
    "KafeisMask": "Kafei's Mask",
    "KamarosMask": "Kamaro's Mask",
    "LullabyIntro": "Goron Lullaby Intro",
    "MaskOfScents": "Mask of Scents",
    "MaskOfTruth": "Mask of Truth",
    "MoonsTear": "Moon's Tear",
    "OdolwasRemains": "Odolwa's Remains",
    "OcarinaOfTime": "Ocarina of Time",
    "PostmansHat": "Postman's Hat",
    "Quiver30": "Quiver",
    "Quiver40": "Big Quiver",
    "Quiver50": "Biggest Quiver",
    "RomanisMask": "Romani's Mask",
    "SpecialDeliveryToMama": "Special Delivery to Mama",
    "StrayFairies": "Stray Fairies",
    "TwinmoldsRemains": "Twinmold's Remains",
}

CORE_TERMS = {
    "Hyrule": "海拉鲁",
    "Sheikah": "希卡",
    "Zora": "卓拉",
    "Goron": "鼓隆",
    "Deku": "德库",
    "Zelda": "塞尔达",
    "Tatl": "泰柔",
    "Tael": "泰尔",
    "Skull Kid": "骷髅小子",
    "Tingle": "汀空",
    "Epona": "伊波娜",
    "Kafei": "卡菲",
    "Anju": "安珠",
    "Romani": "罗曼妮",
    "Cremia": "克蕾米娅",
    "Kamaro": "卡玛洛",
    "Captain Keeta": "骷髅奇坦 / 奇坦队长",
    "Odolwa": "奥多尔瓦",
    "Goht": "戈特",
    "Gyorg": "乔尔格",
    "Twinmold": "双生莫尔德",
    "Great Fairy": "大精灵",
    "Rupee": "卢比",
    "Spin Attack": "回旋斩",
}

OFFICIAL = {
    "Hyrule": "《旷野之息》《王国之泪》《天空之剑》",
    "Sheikah": "《旷野之息》《王国之泪》",
    "Zora": "《旷野之息》《王国之泪》",
    "Goron": "《旷野之息》《王国之泪》",
    "Deku": "《智慧的再现》《天空之剑》",
    "Zelda": "现代官方简中系列译名",
    "Tingle": "《旷野之息》《王国之泪》",
    "Epona": "现代官方简中系列译名",
    "Rupee": "现代官方简中系列译名",
    "Fairy": "现代官方简中系列译名",
    "Great Fairy": "《旷野之息》《王国之泪》",
    "Fairy's Fountain": "《旷野之息》《王国之泪》",
    "Ballad of the Wind Fish": "《织梦岛》",
    "Hookshot": "《织梦岛》",
    "Heart Container": "《旷野之息》《王国之泪》《织梦岛》《天空之剑》",
    "Piece of Heart": "《织梦岛》《天空之剑》",
    "Empty Bottle": "《天空之剑》",
    "Bomb": "现代官方简中系列译名",
    "Mirror Shield": "《织梦岛》",
    "Deku Nut": "《天空之剑》",
    "Ice Arrow": "现代官方简中系列译名",
    "Bomb Bag": "《天空之剑》",
    "Spin Attack": "《旷野之息》《王国之泪》《天空之剑》",
    "Deku Baba": "《智慧的再现》《天空之剑》",
    "Bio Deku Baba": "《智慧的再现》",
    "Red Chuchu": "《天空之剑》",
    "Blue Chuchu": "《天空之剑》",
    "Yellow Chuchu": "《天空之剑》",
    "Green Chuchu": "《天空之剑》",
    "Keese": "《旷野之息》《王国之泪》《智慧的再现》《织梦岛》《天空之剑》",
    "Fire Keese": "《旷野之息》《王国之泪》《智慧的再现》《天空之剑》",
    "Ice Keese": "《旷野之息》《王国之泪》《智慧的再现》",
    "Gibdo": "《王国之泪》《智慧的再现》",
    "ReDead": "《智慧的再现》",
    "Armos": "《智慧的再现》",
    "Beamos": "《智慧的再现》",
    "Freezard": "《智慧的再现》",
    "Peahat": "《智慧的再现》",
    "Wolfos": "《智慧的再现》",
    "White Wolfos": "《智慧的再现》",
    "Guay": "《智慧的再现》",
    "Blue Tektite": "《智慧的再现》（Tektite）",
    "Dragonfly": "《智慧的再现》",
    "Leever": "《智慧的再现》",
    "Like Like": "《旷野之息》《王国之泪》",
    "Octorok": "《智慧的再现》",
    "Wizzrobe": "《旷野之息》《王国之泪》",
    "Biggest Bomb Bag": "《天空之剑》",
    "Biggest Quiver": "《天空之剑》",
    "Gibdo Mask": "《王国之泪》《智慧的再现》（Gibdo）",
    "Death Armos": "《智慧的再现》（Armos）",
    "Peahat Larva": "《智慧的再现》（Peahat）",
    "Termina Field": "《海拉鲁全明星 豪华版》（Termina）",
    "Razor Sword": "《海拉鲁全明星 豪华版》",
    "Gilded Sword": "《海拉鲁全明星 豪华版》",
    "Boss Key": "《海拉鲁全明星 豪华版》",
    "Compass": "《海拉鲁全明星 豪华版》",
    "Magic Beans": "《海拉鲁全明星 豪华版》",
    "Kokiri Sword": "《海拉鲁全明星 豪华版》",
    "Rock Sirloin": "《海拉鲁全明星 豪华版》",
    "Bunny Hood": "《海拉鲁全明星 豪华版》",
    "Captain's Hat": "《海拉鲁全明星 豪华版》（风格名）",
    "Captain Keeta": "《海拉鲁全明星 豪华版》",
    "Kamaro": "《海拉鲁全明星 豪华版》（Kamaro's Mask 风格名）",
    "Kamaro's Mask": "《海拉鲁全明星 豪华版》（风格名）",
    "Big Poe": "《海拉鲁全明星 豪华版》",
    "Dinolfos": "《海拉鲁全明星 豪华版》",
    "Odolwa's Remains": "《海拉鲁全明星 豪华版》（风格名）",
    "Blue Potion": "《海拉鲁全明星 豪华版》",
    "Bombchu": "《海拉鲁全明星 豪华版》",
    "Cucco": "《海拉鲁全明星 豪华版》",
    "Fierce Deity's Mask": "《海拉鲁全明星 豪华版》",
    "Goron Mask": "《海拉鲁全明星 豪华版》",
    "Green Potion": "《海拉鲁全明星 豪华版》",
    "Hero's Bow": "《海拉鲁全明星 豪华版》",
    "Hot Spring Water": "《海拉鲁全明星 豪华版》",
    "Inverted Song of Time": "《海拉鲁全明星 豪华版》",
    "Majora's Mask": "《海拉鲁全明星 豪华版》",
    "Mask of Truth": "《海拉鲁全明星 豪华版》",
    "Red Potion": "《海拉鲁全明星 豪华版》",
    "Skull Kid": "《海拉鲁全明星 豪华版》",
    "Skullfish": "《海拉鲁全明星 豪华版》",
    "Song of Time": "《海拉鲁全明星 豪华版》",
    "Zora Mask": "《海拉鲁全明星 豪华版》",
}


def camel_to_english(key: str) -> str:
    if key in KEY_ENGLISH:
        return KEY_ENGLISH[key]
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", key)


def load_item_labels() -> dict[str, str]:
    source = (ROOT / "tools" / "build_texture_overlay.py").read_text(encoding="utf-8")
    module = ast.parse(source)
    for node in module.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "ITEM_LABELS"
            for target in node.targets
        ):
            values = ast.literal_eval(node.value)
            return {camel_to_english(key): value for key, value in values.items()}
    raise ValueError("ITEM_LABELS not found")


def load_monsters() -> dict[str, str]:
    result = {}
    path = ROOT / "reports" / "tatl_monster_names.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if len(cells) < 3 or cells[1] == "（文本未点名）":
            continue
        result[cells[2]] = cells[1]
    return result


def main() -> None:
    terms: dict[str, str] = {}
    for row in json.loads((ROOT / "tools" / "location_terms_source.json").read_text(encoding="utf-8")):
        terms[row["english"]] = row["current"]
    terms.update(load_item_labels())
    terms.update(load_monsters())
    terms.update(CORE_TERMS)

    output = ROOT / "reports" / "current_terminology_with_official_sources.md"
    lines = [
        "# 项目当前术语与官中来源",
        "",
        "本表按当前有效文本、物品名称纹理、场景地名和泰柔怪物介绍生成。官中来源留空表示当前译名没有已确认的直接官方简中依据；括号中的基名/风格名表示项目采用了官方名称的核心部分。",
        "",
        "| 英文 | 当前中文 | 官中来源 |",
        "|---|---|---|",
    ]
    for english, chinese in sorted(terms.items(), key=lambda item: item[0].casefold()):
        lines.append(f"| {english} | {chinese} | {OFFICIAL.get(english, '')} |")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")

    official_output = ROOT / "reports" / "current_terminology_official_only.md"
    official_lines = [
        "# 项目当前采用的官中术语",
        "",
        "本表由《项目当前术语与官中来源》同步导出，仅保留“官中来源”不为空的条目。",
        "",
        "| 英文 | 当前中文 | 官中来源 |",
        "|---|---|---|",
    ]
    for english, chinese in sorted(terms.items(), key=lambda item: item[0].casefold()):
        if english in OFFICIAL:
            official_lines.append(f"| {english} | {chinese} | {OFFICIAL[english]} |")
    official_output.write_text("\n".join(official_lines) + "\n", encoding="utf-8")
    print(f"terms: {len(terms)}")
    print(output)
    print(f"official terms: {len(official_lines) - 6}")
    print(official_output)


if __name__ == "__main__":
    main()
