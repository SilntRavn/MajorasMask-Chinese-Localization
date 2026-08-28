#!/usr/bin/env python3
"""List US ROM messages that are not covered by the Chinese translation."""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from generate_mod_data import map_messages, parse_id_messages, read_dma_entries, read_message_table
from review_translation import parse_messages


SIMPLE_CONTROLS = {
    0x00: "C0", 0x01: "C1", 0x02: "C2", 0x03: "C3", 0x04: "C4",
    0x05: "C5", 0x06: "C6", 0x07: "C7", 0x08: "C8",
    0x0B: "HS_BOAT_ARCHERY", 0x0C: "STRAY_FAIRIES", 0x0D: "TOKENS",
    0x0E: "POINTS_TENS", 0x0F: "POINTS_THOUSANDS", 0x10: "BOX_BREAK",
    0x11: r"\n", 0x12: "BOX_BREAK2", 0x13: r"\r", 0x15: "CONTINUE",
    0x16: "NAME", 0x17: "QUICKTEXT_ENABLE", 0x18: "QUICKTEXT_DISABLE",
    0x19: "EVENT", 0x1A: "PERSISTENT", 0xBF: "END", 0xC1: "BACKGROUND",
    0xC2: "TWO_CHOICE", 0xC3: "THREE_CHOICE", 0xC4: "TIMER_POSTMAN",
    0xC5: "TIMER_MINIGAME_1", 0xC6: "TIMER_2", 0xC7: "TIMER_MOON_CRASH",
    0xC8: "TIMER_MINIGAME_2", 0xC9: "TIMER_ENV_HAZARD", 0xCA: "TIME",
    0xCB: "CHEST_FLAGS", 0xCC: "INPUT_BANK", 0xCD: "RUPEES_SELECTED",
    0xCE: "RUPEES_TOTAL", 0xCF: "TIME_UNTIL_MOON_CRASH",
    0xD0: "INPUT_DOGGY_RACETRACK_BET", 0xD1: "INPUT_BOMBER_CODE",
    0xD2: "PAUSE_MENU", 0xD3: "TIME_SPEED", 0xD4: "OWL_WARP",
    0xD5: "INPUT_LOTTERY_CODE", 0xD6: "SPIDER_HOUSE_MASK_CODE",
    0xD7: "STRAY_FAIRIES_LEFT_WOODFALL", 0xD8: "STRAY_FAIRIES_LEFT_SNOWHEAD",
    0xD9: "STRAY_FAIRIES_LEFT_GREAT_BAY", 0xDA: "STRAY_FAIRIES_LEFT_STONE_TOWER",
    0xDB: "POINTS_BOAT_ARCHERY", 0xDC: "LOTTERY_CODE", 0xDD: "LOTTERY_CODE_GUESS",
    0xDE: "HELD_ITEM_PRICE", 0xDF: "BOMBER_CODE", 0xE0: "EVENT2",
    0xE1: "SPIDER_HOUSE_MASK_CODE_1", 0xE2: "SPIDER_HOUSE_MASK_CODE_2",
    0xE3: "SPIDER_HOUSE_MASK_CODE_3", 0xE4: "SPIDER_HOUSE_MASK_CODE_4",
    0xE5: "SPIDER_HOUSE_MASK_CODE_5", 0xE6: "SPIDER_HOUSE_MASK_CODE_6",
    0xE7: "HOURS_UNTIL_MOON_CRASH", 0xE8: "TIME_UNTIL_NEW_DAY",
    0xF0: "HS_POINTS_BANK_RUPEES", 0xF1: "HS_POINTS_UNK_1",
    0xF2: "HS_POINTS_FISHING", 0xF3: "HS_TIME_BOAT_ARCHERY",
    0xF4: "HS_TIME_HORSE_BACK_BALLOON", 0xF5: "HS_TIME_LOTTERY_GUESS",
    0xF6: "HS_TOWN_SHOOTING_GALLERY", 0xF7: "HS_UNK_1",
    0xF8: "HS_UNK_3_LOWER", 0xF9: "HS_HORSE_BACK_BALLOON",
    0xFA: "HS_DEKU_PLAYGROUND_DAY_1", 0xFB: "HS_DEKU_PLAYGROUND_DAY_2",
    0xFC: "HS_DEKU_PLAYGROUND_DAY_3", 0xFD: "DEKU_PLAYGROUND_NAME_DAY_1",
    0xFE: "DEKU_PLAYGROUND_NAME_DAY_2", 0xFF: "DEKU_PLAYGROUND_NAME_DAY_3",
}

BUTTONS = {
    0xB0: "[A]", 0xB1: "[B]", 0xB2: "[C]", 0xB3: "[L]", 0xB4: "[R]",
    0xB5: "[Z]", 0xB6: "[C-Up]", 0xB7: "[C-Down]", 0xB8: "[C-Left]",
    0xB9: "[C-Right]", 0xBA: "[Z-Target]", 0xBB: "[CtrlPad]",
}

ONE_ARG = {0x0A: "TEXT_SPEED", 0x14: "SHIFT"}
TWO_ARG = {0x1B: "BOX_BREAK_DELAYED", 0x1C: "FADE", 0x1D: "FADE_SKIPPABLE", 0x1E: "SFX", 0x1F: "DELAY"}


def decode_body(data: bytes) -> tuple[str, int]:
    parts: list[str] = []
    visible = 0
    i = 0
    while i < len(data):
        value = data[i]
        if value == 0xBF:
            parts.append("{END}")
            break
        if value in BUTTONS:
            parts.append(BUTTONS[value])
            visible += 1
        elif value in ONE_ARG and i + 1 < len(data):
            parts.append(f"{{{ONE_ARG[value]}:{data[i + 1]:02X}}}")
            i += 1
        elif value in TWO_ARG and i + 2 < len(data):
            argument = struct.unpack_from(">H", data, i + 1)[0]
            parts.append(f"{{{TWO_ARG[value]}:{argument:04X}}}")
            i += 2
        elif value in SIMPLE_CONTROLS:
            parts.append(f"{{{SIMPLE_CONTROLS[value]}}}")
        elif 0x20 <= value <= 0x7E:
            parts.append(chr(value))
            visible += 1
        else:
            parts.append(f"[{value:02X}]")
        i += 1
    return "".join(parts), visible


def extract_messages(rom: bytes, decompressed: bytes) -> list[dict[str, object]]:
    dma = read_dma_entries(rom)
    rows = read_message_table(decompressed, dma)
    base = dma[29][0]
    result = []
    for index, (offset, text_id) in enumerate(rows):
        end = rows[index + 1][0] if index + 1 < len(rows) else dma[29][1] - base
        raw = decompressed[base + offset : base + end]
        if len(raw) < 11:
            continue
        props, item_id, next_id, first_price, second_price, unknown = struct.unpack_from(">HBHHHH", raw, 0)
        text, visible = decode_body(raw[11:])
        result.append({
            "text_id": text_id,
            "text_id_hex": f"{text_id:04X}",
            "offset": offset,
            "properties": props,
            "item_id": item_id,
            "next_text_id": next_id,
            "first_choice_price": first_price,
            "second_choice_price": second_price,
            "unknown_header": unknown,
            "visible_characters": visible,
            "text": text,
        })
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--translation", type=Path, required=True)
    parser.add_argument("--retail-rom", type=Path, required=True)
    parser.add_argument("--decompressed-rom", type=Path, required=True)
    parser.add_argument("--supplemental", type=Path)
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--text", type=Path, required=True)
    args = parser.parse_args()

    retail = args.retail_rom.read_bytes()
    decompressed = args.decompressed_rom.read_bytes()
    translated, _ = parse_messages(args.translation.read_text(encoding="utf-8"))
    mapped, _, _ = map_messages(translated, retail, decompressed)
    covered = {int(message["text_id"]) for message in mapped}
    if args.supplemental is not None and args.supplemental.exists():
        supplemental, _ = parse_id_messages(args.supplemental.read_text(encoding="utf-8"))
        covered.update(int(message["text_id"]) for message in supplemental)
    all_messages = extract_messages(retail, decompressed)
    missing = [message for message in all_messages if int(message["text_id"]) not in covered]
    visible = [message for message in missing if int(message["visible_characters"]) > 0]

    report = {
        "rom_message_count": len(all_messages),
        "covered_message_count": len(covered),
        "missing_message_count": len(missing),
        "missing_visible_message_count": len(visible),
        "missing_control_only_count": len(missing) - len(visible),
        "messages": missing,
    }
    args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.text.write_text(
        "\n".join(f'MSGID[{message["text_id_hex"]}]: {message["text"]}' for message in visible) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in report.items() if key != "messages"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
