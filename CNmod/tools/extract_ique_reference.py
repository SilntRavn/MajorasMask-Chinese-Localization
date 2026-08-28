#!/usr/bin/env python3
"""Extract and partially decode the Chinese reference ROM message table."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

from crunch64 import yaz0

sys.path.insert(0, str(Path(__file__).parent))
from generate_mod_data import map_messages, parse_id_messages
from review_translation import parse_messages


DMA_ENTRY = struct.Struct(">IIII")
MESSAGE_ROW = struct.Struct(">H2xI")
TOKEN_RE = re.compile(r"\{[^}]*\}|\[[^]]*\]")


def find_dmadata(rom: bytes) -> int:
    for offset in range(0, len(rom) - 48, 16):
        first = DMA_ENTRY.unpack_from(rom, offset)
        second = DMA_ENTRY.unpack_from(rom, offset + 16)
        third = DMA_ENTRY.unpack_from(rom, offset + 32)
        if (
            first == (0, 0x1060, 0, 0)
            and second[0] == first[1]
            and second[1] == offset
            and second[2] == second[0]
            and second[3] == 0
            and third[0] == offset
            and third[2] == offset
        ):
            return offset
    raise ValueError("could not locate a valid DMA table")


def read_dma_entries(rom: bytes, offset: int) -> list[tuple[int, int, int, int]]:
    entries = []
    while True:
        entry = DMA_ENTRY.unpack_from(rom, offset)
        offset += DMA_ENTRY.size
        if entry == (0, 0, 0, 0):
            return entries
        entries.append(entry)


def read_dma_file(rom: bytes, entry: tuple[int, int, int, int]) -> bytes:
    vrom_start, vrom_end, rom_start, rom_end = entry
    if rom_start == 0xFFFFFFFF and rom_end == 0xFFFFFFFF:
        return bytes(vrom_end - vrom_start)
    if rom_end == 0:
        return rom[rom_start : rom_start + vrom_end - vrom_start]
    compressed = rom[rom_start:rom_end]
    if not compressed.startswith(b"Yaz0"):
        raise ValueError(f"unsupported compressed DMA file at 0x{rom_start:X}")
    return yaz0.decompress(compressed)


def find_message_table(code: bytes) -> int:
    expected_ids = (0x0000, 0x0002, 0x0004, 0x0005, 0x0006, 0x0007)
    for offset in range(0, len(code) - len(expected_ids) * MESSAGE_ROW.size, 4):
        rows = [MESSAGE_ROW.unpack_from(code, offset + i * MESSAGE_ROW.size) for i in range(len(expected_ids))]
        if tuple(row[0] for row in rows) != expected_ids:
            continue
        segments = [row[1] for row in rows]
        if all(segment >> 24 == 0x08 for segment in segments) and segments == sorted(segments):
            return offset
    raise ValueError("could not locate the Chinese message table")


def read_message_rows(code: bytes, offset: int) -> list[tuple[int, int]]:
    rows = []
    while True:
        text_id, segment = MESSAGE_ROW.unpack_from(code, offset)
        offset += MESSAGE_ROW.size
        if text_id == 0xFFFF:
            return rows
        rows.append((segment & 0x00FFFFFF, text_id))


def visible_symbols(body: bytes) -> list[int | str]:
    result: list[int | str] = []
    i = 0
    while i < len(body):
        value = body[i]
        if value == 0xBF:
            break
        if 0xE9 <= value <= 0xF0 and i + 1 < len(body):
            result.append((value << 8) | body[i + 1])
            i += 2
            continue
        if value in (0x0A, 0x14):
            i += 2
            continue
        if value in (0x1B, 0x1C, 0x1D, 0x1E, 0x1F):
            i += 3
            continue
        if 0x20 <= value <= 0x7E:
            result.append(chr(value))
        elif 0x80 <= value <= 0x9F:
            result.append(value)
        i += 1
    return result


def visible_translation(text: str) -> str:
    return "".join(character for character in TOKEN_RE.sub("", text) if not character.isspace())


def load_current_translation(
    translation: Path,
    supplemental: Path | None,
    retail_rom: Path,
    decompressed_rom: Path,
) -> dict[int, str]:
    legacy, _ = parse_messages(translation.read_text(encoding="utf-8"))
    mapped, _, _ = map_messages(legacy, retail_rom.read_bytes(), decompressed_rom.read_bytes())
    result = {int(message["text_id"]): str(message["text"]) for message in mapped}
    if supplemental is not None and supplemental.exists():
        overrides, _ = parse_id_messages(supplemental.read_text(encoding="utf-8"))
        result.update({int(message["text_id"]): str(message["text"]) for message in overrides})
    return result


def symbol_name(symbol: int | str) -> str:
    if isinstance(symbol, str):
        return symbol
    return f"{symbol:04X}" if symbol > 0xFF else f"{symbol:02X}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ique-rom", type=Path, required=True)
    parser.add_argument("--translation", type=Path, required=True)
    parser.add_argument("--supplemental", type=Path)
    parser.add_argument("--retail-rom", type=Path, required=True)
    parser.add_argument("--decompressed-rom", type=Path, required=True)
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--mapping-json", type=Path, required=True)
    args = parser.parse_args()

    rom = args.ique_rom.read_bytes()
    dmadata_offset = find_dmadata(rom)
    dma = read_dma_entries(rom, dmadata_offset)
    message_data = read_dma_file(rom, dma[29])
    code = read_dma_file(rom, dma[31])
    table_offset = find_message_table(code)
    rows = read_message_rows(code, table_offset)
    if len(rows) != 4589:
        raise ValueError(f"unexpected Chinese message count: {len(rows)}")

    current = load_current_translation(
        args.translation,
        args.supplemental,
        args.retail_rom,
        args.decompressed_rom,
    )
    messages = []
    candidates: dict[int, Counter[str]] = defaultdict(Counter)
    equal_length_pairs = 0
    for index, (offset, text_id) in enumerate(rows):
        end = rows[index + 1][0] if index + 1 < len(rows) else len(message_data)
        raw = message_data[offset:end]
        symbols = visible_symbols(raw[11:]) if len(raw) >= 11 else []
        translated = visible_translation(current.get(text_id, ""))
        if translated and len(symbols) == len(translated):
            equal_length_pairs += 1
            for symbol, character in zip(symbols, translated):
                if isinstance(symbol, int):
                    candidates[symbol][character] += 1
        messages.append(
            {
                "text_id": f"{text_id:04X}",
                "offset": f"{offset:06X}",
                "symbols": [symbol_name(symbol) for symbol in symbols],
                "current_translation": current.get(text_id),
            }
        )

    learned: dict[int, str] = {}
    mapping_rows = []
    for symbol, counts in sorted(candidates.items()):
        total = sum(counts.values())
        character, votes = counts.most_common(1)[0]
        confidence = votes / total
        if votes >= 3 and confidence >= 0.85:
            learned[symbol] = character
        mapping_rows.append(
            {
                "symbol": symbol_name(symbol),
                "character": character if symbol in learned else None,
                "votes": votes,
                "total": total,
                "confidence": round(confidence, 4),
                "candidates": counts.most_common(5),
            }
        )

    for message in messages:
        decoded = []
        for symbol_text in message["symbols"]:
            if len(symbol_text) == 1:
                decoded.append(symbol_text)
                continue
            symbol = int(symbol_text, 16)
            decoded.append(learned.get(symbol, f"<{symbol_text}>"))
        message["ique_reference"] = "".join(decoded)

    report = {
        "rom_sha256": __import__("hashlib").sha256(rom).hexdigest().upper(),
        "dmadata_offset": f"{dmadata_offset:06X}",
        "dma_entry_count": len(dma),
        "message_table_code_offset": f"{table_offset:06X}",
        "message_count": len(messages),
        "equal_length_training_pairs": equal_length_pairs,
        "learned_symbol_count": len(learned),
        "messages": messages,
    }
    args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.mapping_json.write_text(
        json.dumps({"learned": mapping_rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in report.items() if key != "messages"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
