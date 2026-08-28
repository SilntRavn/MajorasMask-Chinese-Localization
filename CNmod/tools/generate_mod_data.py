#!/usr/bin/env python3
"""Generate message-id, page-command, and I4 glyph data for the Chinese mod."""

from __future__ import annotations

import argparse
import bisect
import json
import math
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
from review_translation import parse_messages


TOKEN_RE = re.compile(r"(\{[^}]*\}|\[[^]]*\])")
HEX_BYTE_RE = re.compile(r"^[0-9A-Fa-f]{2}$")
COLOR_RE = re.compile(r"^C([0-8])$")
ID_HEADER_RE = re.compile(r"^MSGID\[([0-9A-Fa-f]{4})\]:\s?(.*)$")
DIALOGUE_ITALIC_ANGLE_DEGREES = 5.0
TITLE_ITALIC_ANGLE_DEGREES = 8.0
GLYPH_TEX_SIZE = 128
GLYPH_FONT_SIZE = 112
GLYPH_SAFE_MARGIN = 4

CMD_NEWLINE = 0xFFFF
CMD_COLOR = 0xFFFE
CMD_CHOICE_TWO = 0xFFFC
CMD_CHOICE_THREE = 0xFFFB
CMD_TIMER_POSTMAN = 0xFFFA
CMD_TIMER_MINIGAME_2 = 0xFFF9
CMD_HS_DEKU_PLAYGROUND_DAY_1 = 0xFFF8
CMD_HS_DEKU_PLAYGROUND_DAY_2 = 0xFFF7
CMD_HS_DEKU_PLAYGROUND_DAY_3 = 0xFFF6
CMD_HOURS_UNTIL_MOON_CRASH = 0xFFF5
CMD_HELD_ITEM_PRICE = 0xFFF4
CMD_LOTTERY_CODE = 0xFFF3
CMD_LOTTERY_CODE_GUESS = 0xFFF2
CMD_HS_HORSE_BACK_BALLOON = 0xFFF1
CMD_RUPEES_SELECTED = 0xFFF0
CMD_RUPEES_TOTAL = 0xFFEF
CMD_TIME_UNTIL_NEW_DAY = 0xFFEE
CMD_HS_TOWN_SHOOTING_GALLERY = 0xFFED
CMD_CHEST_FLAGS = 0xFFEC
CMD_STRAY_FAIRIES_LEFT_WOODFALL = 0xFFEB
CMD_STRAY_FAIRIES_LEFT_SNOWHEAD = 0xFFEA
CMD_STRAY_FAIRIES_LEFT_GREAT_BAY = 0xFFE9
CMD_STRAY_FAIRIES_LEFT_STONE_TOWER = 0xFFE8
CMD_BOMBER_CODE = 0xFFE7
CMD_HS_BOAT_ARCHERY = 0xFFE6
CMD_POINTS_BOAT_ARCHERY = 0xFFE5
CMD_SPIDER_HOUSE_MASK_CODE_1 = 0xFFE4
CMD_SPIDER_HOUSE_MASK_CODE_2 = 0xFFE3
CMD_SPIDER_HOUSE_MASK_CODE_3 = 0xFFE2
CMD_SPIDER_HOUSE_MASK_CODE_4 = 0xFFE1
CMD_SPIDER_HOUSE_MASK_CODE_5 = 0xFFE0
CMD_SPIDER_HOUSE_MASK_CODE_6 = 0xFFDF
CMD_INPUT_BANK = 0xFFDE
CMD_STRAY_FAIRIES = 0xFFDD
CMD_TOKENS = 0xFFDC
CMD_TIME_UNTIL_MOON_CRASH = 0xFFDB
CMD_OWL_WARP = 0xFFDA
CMD_BUTTON_A = 0xFFD9
CMD_BUTTON_B = 0xFFD8
CMD_BUTTON_C = 0xFFD7
CMD_BUTTON_L = 0xFFD6
CMD_BUTTON_R = 0xFFD5
CMD_BUTTON_Z = 0xFFD4
CMD_BUTTON_C_UP = 0xFFD3
CMD_BUTTON_C_DOWN = 0xFFD2
CMD_BUTTON_C_LEFT = 0xFFD1
CMD_BUTTON_C_RIGHT = 0xFFD0
CMD_Z_TARGET = 0xFFCF
CMD_CONTROL_STICK = 0xFFCE
CMD_REVEAL_BEAT = 0xFFCD
GLYPH_WIDTH = 10
MAX_LINE_WIDTH = 192
PAGE_FLAG_BOX_BREAK2 = 1
MENU_NAME_WIDTH = 128
MENU_NAME_HEIGHT = 16
FILE_SELECT_UI_GLYPHS = "保存数据12复制删除确定退出时光回溯完成"

PAUSE_PAGE_TITLES = (
    ("面具", (0x3A00,)),
    ("选择道具", (0x4400, 0x4E00, 0x5800)),
    ("地图", (0x6200,)),
    ("任务状态", (0x6C00, 0x7600, 0x8000)),
)

DO_ACTION_LABELS = (
    (0x0480, "返回"),
    (0x1F80, "详情"),
)

BUTTON_COMMANDS = {
    "A": CMD_BUTTON_A,
    "B": CMD_BUTTON_B,
    "C": CMD_BUTTON_C,
    "L": CMD_BUTTON_L,
    "R": CMD_BUTTON_R,
    "Z": CMD_BUTTON_Z,
    "C-Up": CMD_BUTTON_C_UP,
    "C-Down": CMD_BUTTON_C_DOWN,
    "C-Left": CMD_BUTTON_C_LEFT,
    "C-Right": CMD_BUTTON_C_RIGHT,
    "Z-Target": CMD_Z_TARGET,
    "CtrlPad": CMD_CONTROL_STICK,
    "Control-Pad": CMD_CONTROL_STICK,
}

PAGE_BREAK_TOKENS = {"BOX_BREAK", "BOX_BREAK2", "BOX_BREAK_DELAYED"}
NEWLINE_TOKENS = {r"\n", r"\r", r"\\n", r"\\r"}
IGNORED_TOKENS = {
    "DELAY",
    "DELAY2",
    "SFX",
    "SFX2",
    "SHIFT",
    "FADE",
    "FADE_SKIPPABLE",
    "EVENT",
    "EVENT2",
    "CONTINUE",
    "PERSISTENT",
    "QUICKTEXT_ENABLE",
    "QUICKTEXT_DISABLE",
    "END",
    "INPUT_LOTTERY_CODE",
    "TEXT_SPEED",
    "INPUT_DOGGY_RACETRACK_BET",
    "PAUSE_MENU",
    "INPUT_BANK",
    "INPUT_BOMBER_CODE",
}


def parse_id_messages(text: str) -> tuple[list[dict[str, object]], list[str]]:
    messages: list[dict[str, object]] = []
    diagnostics: list[str] = []
    current: dict[str, object] | None = None
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        match = ID_HEADER_RE.match(line)
        if match:
            current = {
                "text_id": int(match.group(1), 16),
                "source_line": line_number,
                "parts": [match.group(2)],
            }
            messages.append(current)
        elif current is not None:
            current["parts"].append(line)
        else:
            diagnostics.append(f"line {line_number}: content before first MSGID header")
    for message in messages:
        message["text"] = "".join(message.pop("parts"))
    return messages, diagnostics


def read_dma_entries(rom: bytes, offset: int = 0x1A500) -> list[tuple[int, int, int, int]]:
    entries = []
    while True:
        entry = struct.unpack_from(">IIII", rom, offset)
        offset += 16
        if entry == (0, 0, 0, 0):
            break
        entries.append(entry)
    return entries


def read_message_table(decompressed_rom: bytes, dma_entries: list[tuple[int, int, int, int]]):
    code_vrom = dma_entries[31][0]
    code_vram = 0x800A5AC0
    table_vram = 0x801C6B98
    offset = code_vrom + (table_vram - code_vram)
    rows: list[tuple[int, int]] = []

    while True:
        text_id, segment = struct.unpack_from(">H2xI", decompressed_rom, offset)
        offset += 8
        if text_id == 0xFFFF:
            break
        rows.append((segment & 0x00FFFFFF, text_id))
    rows.sort()
    return rows


def map_messages(messages, retail_rom: bytes, decompressed_rom: bytes):
    dma_entries = read_dma_entries(retail_rom)
    retail_message_base = dma_entries[29][2]
    table_rows = read_message_table(decompressed_rom, dma_entries)
    table_offsets = [row[0] for row in table_rows]
    decompressed_message_base = dma_entries[29][0]
    empty_text_ids = set()
    for index, (offset, text_id) in enumerate(table_rows):
        end = (
            table_rows[index + 1][0]
            if index + 1 < len(table_rows)
            else dma_entries[29][1] - decompressed_message_base
        )
        raw = decompressed_rom[
            decompressed_message_base + offset : decompressed_message_base + end
        ]
        if len(raw) > 11 and raw[11] == 0xBF:
            empty_text_ids.add(text_id)
    candidates: dict[int, list[dict[str, object]]] = defaultdict(list)

    for message in messages:
        relative = int(message["address"]) - retail_message_base
        index = bisect.bisect_right(table_offsets, relative) - 1
        if index < 0:
            continue
        table_offset, text_id = table_rows[index]
        candidate = dict(message)
        candidate["text_id"] = text_id
        candidate["mapping_distance"] = relative - table_offset
        candidates[text_id].append(candidate)

    selected = []
    conflicts = []
    for text_id, group in candidates.items():
        if text_id in empty_text_ids:
            continue
        group.sort(key=lambda item: (int(item["mapping_distance"]), -int(item["source_line"])))
        selected.append(group[0])
        if len(group) > 1:
            conflicts.append(
                {
                    "text_id": f"{text_id:04X}",
                    "selected_address": f'{int(group[0]["address"]):06X}',
                    "selected_distance": int(group[0]["mapping_distance"]),
                    "candidates": [
                        {
                            "address": f'{int(item["address"]):06X}',
                            "distance": int(item["mapping_distance"]),
                            "source_line": int(item["source_line"]),
                            "text_preview": str(item["text"])[:80],
                        }
                        for item in group
                    ],
                }
            )
    selected.sort(key=lambda item: int(item["text_id"]))
    return selected, conflicts, retail_message_base


def append_text(commands: list[int], text: str) -> None:
    for character in text:
        if character in "\r\n":
            commands.append(CMD_NEWLINE)
        elif ord(character) < CMD_COLOR:
            commands.append(ord(character))


def parse_pages(text: str, unknown_tokens: set[str]) -> list[list[int]]:
    pages: list[list[int]] = [[]]
    current_color = 0
    for part in TOKEN_RE.split(text):
        if not part:
            continue
        if part.startswith("{"):
            token = part[1:-1]
            base_token = token.partition(":")[0]
            if base_token in PAGE_BREAK_TOKENS:
                pages.append([CMD_COLOR, current_color] if current_color else [])
            elif token in NEWLINE_TOKENS:
                pages[-1].append(CMD_NEWLINE)
            elif token == "NAME":
                append_text(pages[-1], "林克")
            elif token == "TWO_CHOICE":
                pages[-1].append(CMD_CHOICE_TWO)
            elif token == "THREE_CHOICE":
                pages[-1].append(CMD_CHOICE_THREE)
            elif token == "TIMER_POSTMAN":
                pages[-1].append(CMD_TIMER_POSTMAN)
            elif token == "TIMER_MINIGAME_2":
                pages[-1].append(CMD_TIMER_MINIGAME_2)
            elif token == "HS_DEKU_PLAYGROUND_DAY_1":
                pages[-1].append(CMD_HS_DEKU_PLAYGROUND_DAY_1)
            elif token == "HS_DEKU_PLAYGROUND_DAY_2":
                pages[-1].append(CMD_HS_DEKU_PLAYGROUND_DAY_2)
            elif token == "HS_DEKU_PLAYGROUND_DAY_3":
                pages[-1].append(CMD_HS_DEKU_PLAYGROUND_DAY_3)
            elif token == "HOURS_UNTIL_MOON_CRASH":
                pages[-1].append(CMD_HOURS_UNTIL_MOON_CRASH)
            elif token == "HELD_ITEM_PRICE":
                pages[-1].append(CMD_HELD_ITEM_PRICE)
            elif token == "LOTTERY_CODE":
                pages[-1].append(CMD_LOTTERY_CODE)
            elif token == "LOTTERY_CODE_GUESS":
                pages[-1].append(CMD_LOTTERY_CODE_GUESS)
            elif token == "HS_HORSE_BACK_BALLOON":
                pages[-1].append(CMD_HS_HORSE_BACK_BALLOON)
            elif token == "RUPEES_SELECTED":
                pages[-1].append(CMD_RUPEES_SELECTED)
            elif token == "RUPEES_TOTAL":
                pages[-1].append(CMD_RUPEES_TOTAL)
            elif token == "TIME_UNTIL_NEW_DAY":
                pages[-1].append(CMD_TIME_UNTIL_NEW_DAY)
            elif token == "HS_TOWN_SHOOTING_GALLERY":
                pages[-1].append(CMD_HS_TOWN_SHOOTING_GALLERY)
            elif token == "CHEST_FLAGS":
                pages[-1].append(CMD_CHEST_FLAGS)
            elif token == "STRAY_FAIRIES_LEFT_WOODFALL":
                pages[-1].append(CMD_STRAY_FAIRIES_LEFT_WOODFALL)
            elif token == "STRAY_FAIRIES_LEFT_SNOWHEAD":
                pages[-1].append(CMD_STRAY_FAIRIES_LEFT_SNOWHEAD)
            elif token == "STRAY_FAIRIES_LEFT_GREAT_BAY":
                pages[-1].append(CMD_STRAY_FAIRIES_LEFT_GREAT_BAY)
            elif token == "STRAY_FAIRIES_LEFT_STONE_TOWER":
                pages[-1].append(CMD_STRAY_FAIRIES_LEFT_STONE_TOWER)
            elif token == "BOMBER_CODE":
                pages[-1].append(CMD_BOMBER_CODE)
            elif token == "HS_BOAT_ARCHERY":
                pages[-1].append(CMD_HS_BOAT_ARCHERY)
            elif token == "POINTS_BOAT_ARCHERY":
                pages[-1].append(CMD_POINTS_BOAT_ARCHERY)
            elif token.startswith("SPIDER_HOUSE_MASK_CODE_") and token[-1:] in "123456":
                pages[-1].append(CMD_SPIDER_HOUSE_MASK_CODE_1 - (int(token[-1]) - 1))
            elif token == "INPUT_BANK":
                pages[-1].append(CMD_INPUT_BANK)
            elif token == "STRAY_FAIRIES":
                pages[-1].append(CMD_STRAY_FAIRIES)
            elif token == "TOKENS":
                pages[-1].append(CMD_TOKENS)
            elif token == "TIME_UNTIL_MOON_CRASH":
                pages[-1].append(CMD_TIME_UNTIL_MOON_CRASH)
            elif token == "OWL_WARP":
                pages[-1].append(CMD_OWL_WARP)
            elif token == "BEAT":
                pages[-1].append(CMD_REVEAL_BEAT)
            elif (match := COLOR_RE.match(token)) is not None:
                current_color = int(match.group(1))
                pages[-1].extend((CMD_COLOR, current_color))
            elif token in IGNORED_TOKENS or token.partition(":")[0] in IGNORED_TOKENS or token.startswith("..."):
                continue
            else:
                unknown_tokens.add(part)
        elif part.startswith("["):
            token = part[1:-1]
            if token in BUTTON_COMMANDS:
                pages[-1].append(BUTTON_COMMANDS[token])
            elif HEX_BYTE_RE.match(token) or re.fullmatch(r"[0-9A-Fa-f]{6}", token):
                continue
            else:
                unknown_tokens.add(part)
        else:
            append_text(pages[-1], part)

    return [reflow_page(page) for page in pages]


def extract_reveal_beats(commands: list[int]) -> tuple[list[int], list[int]]:
    output: list[int] = []
    beat_ends: list[int] = []
    color_argument = False

    for command in commands:
        if command == CMD_REVEAL_BEAT:
            if beat_ends:
                beat_ends.append(len(output))
            continue
        output.append(command)
        if color_argument:
            color_argument = False
            continue
        if command == CMD_COLOR:
            color_argument = True
            continue
        if command in (
            CMD_NEWLINE,
            CMD_INPUT_BANK,
            CMD_CHOICE_TWO,
            CMD_CHOICE_THREE,
        ):
            continue
        beat_ends.append(len(output))
    return output, beat_ends


def page_layout_flags(text: str) -> list[int]:
    flags = [0]
    for part in TOKEN_RE.split(text):
        if not part.startswith("{"):
            continue
        token = part[1:-1]
        base_token = token.partition(":")[0]
        if base_token in PAGE_BREAK_TOKENS:
            flags[-1] = PAGE_FLAG_BOX_BREAK2 if base_token == "BOX_BREAK2" else 0
            flags.append(0)
    return flags


def reflow_page(commands: list[int]) -> list[int]:
    output: list[int] = []
    line_width = 0
    last_breakable = -1
    in_choices = False

    for command in commands:
        if command == CMD_NEWLINE:
            if output and output[-1] != CMD_NEWLINE:
                output.append(command)
            line_width = 0
            last_breakable = -1
            continue
        if command == CMD_INPUT_BANK:
            output.append(command)
            continue
        if command == CMD_REVEAL_BEAT:
            output.append(command)
            continue
        if command in (CMD_CHOICE_TWO, CMD_CHOICE_THREE):
            output.append(command)
            in_choices = True
            line_width = 0
            last_breakable = -1
            continue
        if command == CMD_COLOR:
            output.append(command)
            continue
        if output and output[-1] == CMD_COLOR:
            output.append(command)
            continue

        output.append(command)
        if command == CMD_TIMER_POSTMAN:
            line_width += GLYPH_WIDTH * 5
        elif command in (
            CMD_TIMER_MINIGAME_2,
            CMD_HS_DEKU_PLAYGROUND_DAY_1,
            CMD_HS_DEKU_PLAYGROUND_DAY_2,
            CMD_HS_DEKU_PLAYGROUND_DAY_3,
            CMD_HS_HORSE_BACK_BALLOON,
        ):
            line_width += GLYPH_WIDTH * 8
        elif command == CMD_HOURS_UNTIL_MOON_CRASH:
            line_width += GLYPH_WIDTH * 2
        elif command == CMD_BOMBER_CODE:
            line_width += GLYPH_WIDTH * 5
        elif command in (CMD_HS_BOAT_ARCHERY, CMD_POINTS_BOAT_ARCHERY):
            line_width += GLYPH_WIDTH * 4
        elif CMD_SPIDER_HOUSE_MASK_CODE_6 <= command <= CMD_SPIDER_HOUSE_MASK_CODE_1:
            line_width += GLYPH_WIDTH * 2
        elif command == CMD_HELD_ITEM_PRICE:
            line_width += GLYPH_WIDTH * 4
        elif command in (CMD_LOTTERY_CODE, CMD_LOTTERY_CODE_GUESS):
            line_width += GLYPH_WIDTH * 3
        elif command == CMD_RUPEES_SELECTED:
            line_width += GLYPH_WIDTH * 3
        elif command == CMD_RUPEES_TOTAL:
            line_width += GLYPH_WIDTH * 4
        elif command == CMD_TIME_UNTIL_NEW_DAY:
            line_width += GLYPH_WIDTH * 5
        elif command in (CMD_HS_TOWN_SHOOTING_GALLERY, CMD_CHEST_FLAGS):
            line_width += GLYPH_WIDTH * 4
        elif command in (
            CMD_STRAY_FAIRIES_LEFT_WOODFALL,
            CMD_STRAY_FAIRIES_LEFT_SNOWHEAD,
            CMD_STRAY_FAIRIES_LEFT_GREAT_BAY,
            CMD_STRAY_FAIRIES_LEFT_STONE_TOWER,
        ):
            line_width += GLYPH_WIDTH * 2
        elif command in (CMD_STRAY_FAIRIES, CMD_TOKENS):
            line_width += GLYPH_WIDTH * 2
        elif command == CMD_TIME_UNTIL_MOON_CRASH:
            line_width += GLYPH_WIDTH * 7
        elif command == CMD_OWL_WARP:
            line_width += GLYPH_WIDTH * 6
        else:
            line_width += GLYPH_WIDTH
        if command in (ord(" "), ord("，"), ord("。"), ord("！"), ord("？"), ord("、")):
            last_breakable = len(output) - 1
        if not in_choices and line_width > MAX_LINE_WIDTH:
            if last_breakable >= 0 and (len(output) - last_breakable) < 8:
                output.insert(last_breakable + 1, CMD_NEWLINE)
                line_width = (len(output) - last_breakable - 2) * GLYPH_WIDTH
            else:
                output.insert(len(output) - 1, CMD_NEWLINE)
                line_width = GLYPH_WIDTH
            last_breakable = -1

    while output and output[-1] == CMD_NEWLINE:
        output.pop()
    return output


def pack_i4_glyph(
    font: ImageFont.FreeTypeFont, character: str, italic_degrees: float = 0.0
) -> bytes:
    canvas_width = (
        GLYPH_TEX_SIZE + (GLYPH_TEX_SIZE // 2)
        if italic_degrees
        else GLYPH_TEX_SIZE
    )
    image = Image.new("L", (canvas_width, GLYPH_TEX_SIZE), 0)
    draw = ImageDraw.Draw(image)
    reference_bbox = font.getbbox("国")
    advance = round(font.getlength(character))
    x = (canvas_width - advance) // 2
    y = (GLYPH_TEX_SIZE // 16) - reference_bbox[1]
    draw.text((x, y), character, fill=255, font=font)
    if italic_degrees:
        shear = math.tan(math.radians(italic_degrees))
        baseline = GLYPH_FONT_SIZE
        image = image.transform(
            image.size,
            Image.Transform.AFFINE,
            (1, shear, -shear * baseline, 0, 1, 0),
            resample=Image.Resampling.BICUBIC,
        )
        crop_left = (canvas_width - GLYPH_TEX_SIZE) // 2
        bbox = image.getbbox()
        if bbox is not None:
            safe_left = crop_left + GLYPH_SAFE_MARGIN
            safe_right = crop_left + GLYPH_TEX_SIZE - GLYPH_SAFE_MARGIN
            visible_width = bbox[2] - bbox[0]
            safe_width = GLYPH_TEX_SIZE - (2 * GLYPH_SAFE_MARGIN)
            if visible_width > safe_width:
                visible = image.crop(
                    (bbox[0], 0, bbox[2], GLYPH_TEX_SIZE)
                ).resize(
                    (safe_width, GLYPH_TEX_SIZE), Image.Resampling.BICUBIC
                )
                shifted = Image.new("L", image.size, 0)
                shifted.paste(visible, (safe_left, 0))
                image = shifted
            else:
                shift_x = min(0, safe_right - bbox[2])
                if bbox[0] + shift_x < safe_left:
                    shift_x += safe_left - (bbox[0] + shift_x)
                if shift_x:
                    shifted = Image.new("L", image.size, 0)
                    shifted.paste(image, (shift_x, 0))
                    image = shifted
        image = image.crop(
            (crop_left, 0, crop_left + GLYPH_TEX_SIZE, GLYPH_TEX_SIZE)
        )
    pixels = list(image.getdata())
    packed = bytearray()
    for index in range(0, len(pixels), 2):
        packed.append(((pixels[index] >> 4) << 4) | (pixels[index + 1] >> 4))
    return bytes(packed)


def render_text_image(text: str, width: int, height: int, font: ImageFont.FreeTypeFont) -> Image.Image:
    image = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(image)
    bbox = draw.textbbox((0, 0), text, font=font)
    x = (width - (bbox[2] - bbox[0])) // 2 - bbox[0]
    y = (height - (bbox[3] - bbox[1])) // 2 - bbox[1]
    draw.text((x, y), text, fill=255, font=font)
    return image


def pack_ia4(image: Image.Image) -> bytes:
    nibbles = [(((value >> 5) & 7) << 1) | (1 if value else 0) for value in image.getdata()]
    return bytes((nibbles[i] << 4) | nibbles[i + 1] for i in range(0, len(nibbles), 2))


def pack_ia8(image: Image.Image) -> bytes:
    return bytes((value & 0xF0) | (value >> 4) for value in image.getdata())


def extract_menu_name(text: str) -> str:
    pieces: list[str] = []
    for part in TOKEN_RE.split(text):
        if not part:
            continue
        if part.startswith("{"):
            token = part[1:-1]
            if token in PAGE_BREAK_TOKENS or token in NEWLINE_TOKENS:
                break
        elif not part.startswith("["):
            pieces.append(part)
    return re.sub(r"^[\x00-\x7F]+", "", "".join(pieces)).strip()


def generate_menu_textures(messages, font_path: Path, action_font_path: Path) -> tuple[list[tuple[int, int]], bytes, list[tuple[int, int]], bytes, list[tuple[int, int]], bytes]:
    font = ImageFont.truetype(str(font_path), 14)

    menu_rows: list[tuple[int, int]] = []
    menu_data = bytearray()
    for message in messages:
        text_id = int(message["text_id"])
        if 0x1700 <= text_id <= 0x17FF:
            name = extract_menu_name(str(message["text"]))
            if name:
                menu_rows.append((text_id - 0x1700, len(menu_data)))
                menu_data.extend(pack_ia4(render_text_image(name, MENU_NAME_WIDTH, MENU_NAME_HEIGHT, font)))

    title_rows: list[tuple[int, int]] = []
    title_data = bytearray()
    for title, offsets in PAUSE_PAGE_TITLES:
        full_width = len(offsets) * 80
        image = render_text_image(title, full_width, 32, font)
        for tile_index, target_offset in enumerate(offsets):
            tile = image.crop((tile_index * 80, 0, (tile_index + 1) * 80, 32))
            title_rows.append((target_offset, len(title_data)))
            title_data.extend(pack_ia8(tile))

    action_rows: list[tuple[int, int]] = []
    action_data = bytearray()
    action_font = ImageFont.truetype(str(action_font_path), 14)
    for target_offset, label in DO_ACTION_LABELS:
        action_rows.append((target_offset, len(action_data)))
        action_data.extend(pack_ia4(render_text_image(label, 48, 16, action_font)))

    return menu_rows, bytes(menu_data), title_rows, bytes(title_data), action_rows, bytes(action_data)


def format_array(values, formatter, per_line: int = 12) -> str:
    lines = []
    for index in range(0, len(values), per_line):
        lines.append("    " + ", ".join(formatter(value) for value in values[index : index + per_line]) + ",")
    return "\n".join(lines)


def unicode_cmap(font_path: Path) -> set[int]:
    font = TTFont(font_path, lazy=True)
    return {
        codepoint
        for table in font["cmap"].tables
        if table.isUnicode()
        for codepoint in table.cmap
    }


def generate_include(
    messages,
    font_path: Path,
    fallback_font_path: Path,
    title_font_path: Path,
    action_font_path: Path,
    alternate_font_paths: list[Path],
    italic_primary: bool,
    italic_title: bool,
    output: Path,
    report: dict[str, object],
):
    pages: list[tuple[list[int], list[int], int, int]] = []
    message_rows = []
    unknown_tokens: set[str] = set()
    overflowing_pages = []

    for message in messages:
        parsed_pages = parse_pages(str(message["text"]), unknown_tokens)
        layout_flags = page_layout_flags(str(message["text"]))
        if len(layout_flags) != len(parsed_pages):
            raise ValueError(f"page flag mismatch for text id {int(message['text_id']):04X}")
        first_page = len(pages)
        for page_index, page in enumerate(parsed_pages):
            page, reveal_ends = extract_reveal_beats(page)
            line_count = 1 + page.count(CMD_NEWLINE)
            if line_count > 4:
                overflowing_pages.append(
                    {
                        "text_id": f'{int(message["text_id"]):04X}',
                        "page": page_index,
                        "lines": line_count,
                    }
                )
            pages.append((page, reveal_ends, line_count, layout_flags[page_index]))
        message_rows.append((int(message["text_id"]), first_page, len(parsed_pages)))

    commands: list[int] = []
    reveal_ends: list[int] = []
    page_rows = []
    for page, page_reveal_ends, line_count, flags in pages:
        page_rows.append(
            (
                len(commands),
                len(reveal_ends),
                len(page),
                len(page_reveal_ends),
                line_count,
                flags,
            )
        )
        commands.extend(page)
        reveal_ends.extend(page_reveal_ends)

    codepoints = sorted(
        {
            command
            for command in commands
            if command not in (
                CMD_NEWLINE,
                CMD_COLOR,
                CMD_CHOICE_TWO,
                CMD_CHOICE_THREE,
                CMD_TIMER_POSTMAN,
                CMD_TIMER_MINIGAME_2,
                CMD_HS_DEKU_PLAYGROUND_DAY_1,
                CMD_HS_DEKU_PLAYGROUND_DAY_2,
                CMD_HS_DEKU_PLAYGROUND_DAY_3,
                CMD_HOURS_UNTIL_MOON_CRASH,
                CMD_HELD_ITEM_PRICE,
                CMD_LOTTERY_CODE,
                CMD_LOTTERY_CODE_GUESS,
                CMD_HS_HORSE_BACK_BALLOON,
                CMD_RUPEES_SELECTED,
                CMD_RUPEES_TOTAL,
                CMD_TIME_UNTIL_NEW_DAY,
                CMD_HS_TOWN_SHOOTING_GALLERY,
                CMD_CHEST_FLAGS,
                CMD_STRAY_FAIRIES_LEFT_WOODFALL,
                CMD_STRAY_FAIRIES_LEFT_SNOWHEAD,
                CMD_STRAY_FAIRIES_LEFT_GREAT_BAY,
                CMD_STRAY_FAIRIES_LEFT_STONE_TOWER,
                CMD_BOMBER_CODE,
                CMD_HS_BOAT_ARCHERY,
                CMD_POINTS_BOAT_ARCHERY,
                CMD_SPIDER_HOUSE_MASK_CODE_1,
                CMD_SPIDER_HOUSE_MASK_CODE_2,
                CMD_SPIDER_HOUSE_MASK_CODE_3,
                CMD_SPIDER_HOUSE_MASK_CODE_4,
                CMD_SPIDER_HOUSE_MASK_CODE_5,
                CMD_SPIDER_HOUSE_MASK_CODE_6,
                CMD_INPUT_BANK,
                CMD_STRAY_FAIRIES,
                CMD_TOKENS,
                CMD_TIME_UNTIL_MOON_CRASH,
                *BUTTON_COMMANDS.values(),
                CMD_OWL_WARP,
            )
            and command < CMD_CHOICE_THREE
        }.union(
            range(ord("0"), ord("9") + 1),
            {ord('"'), ord("'"), *(ord(char) for char in "红蓝黄绿色")},
        )
    )
    # Credits use a separate renderer but the same 5-degree dialogue atlas.
    credit_source = Path(__file__).resolve().parents[1] / "mod" / "src" / "generated" / "staff_credits.inc"
    if credit_source.exists():
        credit_text = credit_source.read_text(encoding="utf-8")
        credit_literals = re.findall(r'u"(.*?)";', credit_text)
        credit_codepoints = {
            ord(char)
            for literal in credit_literals
            for char in literal
            if ord(char) > 0x7F or (char.isascii() and char.isalpha())
        }
        codepoints = sorted(set(codepoints) | credit_codepoints)
    font = ImageFont.truetype(str(font_path), GLYPH_FONT_SIZE)
    font_cmap = unicode_cmap(font_path)
    fallback_font = ImageFont.truetype(str(fallback_font_path), GLYPH_FONT_SIZE)
    primary_fallback_codepoints = [
        codepoint for codepoint in codepoints if codepoint not in font_cmap
    ]
    glyph_sets = [
        b"".join(
            pack_i4_glyph(
                font if codepoint in font_cmap else fallback_font,
                chr(codepoint),
                DIALOGUE_ITALIC_ANGLE_DEGREES if italic_primary else 0.0,
            )
            for codepoint in codepoints
        )
    ]
    alternate_font_reports = []
    for alternate_font_path in alternate_font_paths:
        alternate_font = ImageFont.truetype(str(alternate_font_path), GLYPH_FONT_SIZE)
        alternate_cmap = unicode_cmap(alternate_font_path)
        fallback_codepoints = [
            codepoint for codepoint in codepoints if codepoint not in alternate_cmap
        ]
        glyph_sets.append(
            b"".join(
                pack_i4_glyph(
                    alternate_font
                    if codepoint in alternate_cmap
                    else (font if codepoint in font_cmap else fallback_font),
                    chr(codepoint),
                    0.0
                    if codepoint in alternate_cmap
                    else (DIALOGUE_ITALIC_ANGLE_DEGREES if italic_primary else 0.0),
                )
                for codepoint in codepoints
            )
        )
        alternate_font_reports.append(
            {
                "path": str(alternate_font_path),
                "fallback_codepoints": [f"U+{codepoint:04X}" for codepoint in fallback_codepoints],
            }
        )
    title_font = ImageFont.truetype(str(title_font_path), GLYPH_FONT_SIZE)
    title_cmap = unicode_cmap(title_font_path)
    title_fallback_codepoints = [
        codepoint for codepoint in codepoints if codepoint not in title_cmap
    ]
    title_glyphs = b"".join(
        pack_i4_glyph(
            title_font
            if codepoint in title_cmap
            else (font if codepoint in font_cmap else fallback_font),
            chr(codepoint),
            TITLE_ITALIC_ANGLE_DEGREES if italic_title else 0.0,
        )
        for codepoint in codepoints
    )
    ui_codepoints = sorted({ord(char) for char in FILE_SELECT_UI_GLYPHS})
    ui_glyphs = b"".join(
        pack_i4_glyph(
            title_font
            if codepoint in title_cmap
            else (font if codepoint in font_cmap else fallback_font),
            chr(codepoint),
            0.0,
        )
        for codepoint in ui_codepoints
    )
    menu_rows, menu_data, title_rows, title_data, action_rows, action_data = generate_menu_textures(
        messages, font_path, action_font_path
    )

    content = [
        f"#define CN_MESSAGE_COUNT {len(message_rows)}",
        f"#define CN_PAGE_COUNT {len(page_rows)}",
        f"#define CN_REVEAL_END_COUNT {len(reveal_ends)}",
        f"#define CN_GLYPH_COUNT {len(codepoints)}",
        f"#define CN_UI_GLYPH_COUNT {len(ui_codepoints)}",
        f"#define CN_GLYPH_BYTES {GLYPH_TEX_SIZE * GLYPH_TEX_SIZE // 2}",
        "",
        "static const CnMessage gCnMessages[CN_MESSAGE_COUNT] = {",
        format_array(message_rows, lambda row: f"{{ 0x{row[0]:04X}, {row[1]}, {row[2]}, 0 }}", 4),
        "};",
        "static const CnPage gCnPages[CN_PAGE_COUNT] = {",
        format_array(
            page_rows,
            lambda row: (
                f"{{ {row[0]}, {row[1]}, {row[2]}, {row[3]}, "
                f"{row[4]}, {row[5]}, 0 }}"
            ),
            3,
        ),
        "};",
        "static const u16 gCnCommands[] = {",
        format_array(commands, lambda value: f"0x{value:04X}", 12),
        "};",
        "static const u16 gCnRevealEnds[CN_REVEAL_END_COUNT] = {",
        format_array(reveal_ends, lambda value: str(value), 12),
        "};",
        "static const u16 gCnGlyphCodepoints[CN_GLYPH_COUNT] = {",
        format_array(codepoints, lambda value: f"0x{value:04X}", 12),
        "};",
        "static const u8 gCnGlyphBitmaps[CN_GLYPH_COUNT * CN_GLYPH_BYTES] = {",
        format_array(glyph_sets[0], lambda value: f"0x{value:02X}", 16),
        "};",
        f"#define CN_MENU_NAME_COUNT {len(menu_rows)}",
        "#define CN_MENU_NAME_BYTES 1024",
        "static const CnTextureRef gCnMenuNames[CN_MENU_NAME_COUNT] = {",
        format_array(menu_rows, lambda row: f"{{ 0x{row[0]:04X}, {row[1]} }}", 4),
        "};",
        "static const u8 gCnMenuNameTextures[] = {",
        format_array(menu_data, lambda value: f"0x{value:02X}", 16),
        "};",
        f"#define CN_PAUSE_TITLE_COUNT {len(title_rows)}",
        "#define CN_PAUSE_TITLE_BYTES 2560",
        "static const CnTextureRef gCnPauseTitles[CN_PAUSE_TITLE_COUNT] = {",
        format_array(title_rows, lambda row: f"{{ 0x{row[0]:04X}, {row[1]} }}", 4),
        "};",
        "static const u8 gCnPauseTitleTextures[] = {",
        format_array(title_data, lambda value: f"0x{value:02X}", 16),
        "};",
        f"#define CN_DO_ACTION_COUNT {len(action_rows)}",
        "#define CN_DO_ACTION_BYTES 384",
        "static const CnTextureRef gCnDoActions[CN_DO_ACTION_COUNT] = {",
        format_array(action_rows, lambda row: f"{{ 0x{row[0]:04X}, {row[1]} }}", 4),
        "};",
        "static const u8 gCnDoActionTextures[] = {",
        format_array(action_data, lambda value: f"0x{value:02X}", 16),
        "};",
        "",
    ]
    for index, glyph_data in enumerate(glyph_sets[1:], 1):
        content.extend(
            (
                f"static const u8 gCnGlyphBitmapsAlt{index}[CN_GLYPH_COUNT * CN_GLYPH_BYTES] = {{",
                format_array(glyph_data, lambda value: f"0x{value:02X}", 16),
                "};",
                "",
            )
        )
    content.extend(
        (
            "static const u8 gCnGlyphBitmapsTitle[CN_GLYPH_COUNT * CN_GLYPH_BYTES] = {",
            format_array(title_glyphs, lambda value: f"0x{value:02X}", 16),
            "};",
            "",
            "static const u16 gCnUiGlyphCodepoints[CN_UI_GLYPH_COUNT] = {",
            format_array(ui_codepoints, lambda value: f"0x{value:04X}", 12),
            "};",
            "",
            "static const u8 gCnUiGlyphBitmaps[CN_UI_GLYPH_COUNT * CN_GLYPH_BYTES] = {",
            format_array(ui_glyphs, lambda value: f"0x{value:02X}", 16),
            "};",
            "",
        )
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(content), encoding="ascii", newline="\n")

    report.update(
        {
            "generated_message_count": len(message_rows),
            "generated_page_count": len(page_rows),
            "generated_command_count": len(commands),
            "generated_reveal_beat_count": len(reveal_ends),
            "glyph_count": len(codepoints),
            "glyph_bitmap_bytes": len(glyph_sets[0]),
            "dialogue_font_count": len(glyph_sets),
            "primary_font": {
                "path": str(font_path),
                "italic_degrees": (
                    DIALOGUE_ITALIC_ANGLE_DEGREES if italic_primary else 0.0
                ),
                "fallback_codepoints": [
                    f"U+{codepoint:04X}" for codepoint in primary_fallback_codepoints
                ],
            },
            "alternate_fonts": alternate_font_reports,
            "title_font": {
                "path": str(title_font_path),
                "italic_degrees": TITLE_ITALIC_ANGLE_DEGREES if italic_title else 0.0,
                "fallback_codepoints": [
                    f"U+{codepoint:04X}" for codepoint in title_fallback_codepoints
                ],
            },
            "file_select_ui_glyph_count": len(ui_codepoints),
            "menu_name_texture_count": len(menu_rows),
            "pause_title_texture_count": len(title_rows),
            "do_action_texture_count": len(action_rows),
            "unknown_tokens": sorted(unknown_tokens),
            "overflowing_pages": overflowing_pages,
        }
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--translation", type=Path, required=True)
    parser.add_argument("--retail-rom", type=Path, required=True)
    parser.add_argument("--decompressed-rom", type=Path, required=True)
    parser.add_argument("--font", type=Path, required=True)
    parser.add_argument("--fallback-font", type=Path, required=True)
    parser.add_argument("--title-font", type=Path, required=True)
    parser.add_argument("--action-font", type=Path, required=True)
    parser.add_argument("--alternate-font", type=Path, action="append", default=[])
    parser.add_argument("--italic-primary", action="store_true")
    parser.add_argument("--italic-title", action="store_true")
    parser.add_argument("--supplemental", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    messages, diagnostics = parse_messages(args.translation.read_text(encoding="utf-8"))
    mapped, conflicts, retail_base = map_messages(
        messages, args.retail_rom.read_bytes(), args.decompressed_rom.read_bytes()
    )
    supplemental = []
    supplemental_diagnostics: list[str] = []
    supplemental_overrides: list[int] = []
    if args.supplemental is not None and args.supplemental.exists():
        supplemental, supplemental_diagnostics = parse_id_messages(
            args.supplemental.read_text(encoding="utf-8")
        )
        mapped_by_id = {int(message["text_id"]): message for message in mapped}
        supplemental_overrides = sorted(
            int(message["text_id"])
            for message in supplemental
            if int(message["text_id"]) in mapped_by_id
        )
        for message in supplemental:
            mapped_by_id[int(message["text_id"])] = message
        mapped = sorted(mapped_by_id.values(), key=lambda item: int(item["text_id"]))
    report = {
        "translation_message_count": len(messages),
        "retail_message_data_rom_start": f"{retail_base:06X}",
        "mapped_unique_text_ids": len(mapped),
        "mapping_conflicts": conflicts,
        "parser_diagnostics": diagnostics,
        "supplemental_message_count": len(supplemental),
        "supplemental_override_count": len(supplemental_overrides),
        "supplemental_override_text_ids": [f"{text_id:04X}" for text_id in supplemental_overrides],
        "supplemental_parser_diagnostics": supplemental_diagnostics,
        "maximum_selected_mapping_distance": max(
            (int(item["mapping_distance"]) for item in mapped if "mapping_distance" in item),
            default=0,
        ),
    }
    generate_include(
        mapped,
        args.font,
        args.fallback_font,
        args.title_font,
        args.action_font,
        args.alternate_font,
        args.italic_primary,
        args.italic_title,
        args.output,
        report,
    )
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    print(f"mapped text ids: {len(mapped)}")
    print(f"pages: {report['generated_page_count']}")
    print(f"glyphs: {report['glyph_count']}")
    print(f"glyph bytes: {report['glyph_bitmap_bytes']}")
    print(f"unknown tokens: {len(report['unknown_tokens'])}")
    print(f"overflowing pages: {len(report['overflowing_pages'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
