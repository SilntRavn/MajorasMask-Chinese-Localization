#!/usr/bin/env python3
"""Extract the iQue Majora's Mask message table without translation inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from extract_ique_reference import (
    find_dmadata,
    find_message_table,
    read_dma_entries,
    read_dma_file,
    read_message_rows,
)


PARAMETER_LENGTHS = {
    0x0A: 1,
    0x14: 1,
    0x1B: 2,
    0x1C: 2,
    0x1D: 2,
    0x1E: 2,
    0x1F: 2,
}


def load_charmap(path: Path | None) -> dict[int, str]:
    if path is None:
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    source = data.get("charmap", data)
    return {int(key, 16): str(value) for key, value in source.items()}


def tokenize(body: bytes, charmap: dict[int, str]) -> tuple[list[str], str]:
    tokens: list[str] = []
    decoded: list[str] = []
    index = 0
    while index < len(body):
        value = body[index]
        if value == 0xBF:
            tokens.append("<BF>")
            break
        if 0xE9 <= value <= 0xF0 and index + 1 < len(body):
            symbol = (value << 8) | body[index + 1]
            token = f"<{symbol:04X}>"
            tokens.append(token)
            decoded.append(charmap.get(symbol, token))
            index += 2
            continue
        parameter_length = PARAMETER_LENGTHS.get(value, 0)
        if parameter_length and index + parameter_length < len(body):
            raw = body[index : index + parameter_length + 1]
            token = "<" + raw.hex().upper() + ">"
            tokens.append(token)
            decoded.append(token)
            index += parameter_length + 1
            continue
        if 0x20 <= value <= 0x7E:
            character = chr(value)
            tokens.append(character)
            decoded.append(character)
        else:
            token = f"<{value:02X}>"
            tokens.append(token)
            decoded.append(token)
        index += 1
    return tokens, "".join(decoded)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--text", type=Path, required=True)
    parser.add_argument("--charmap", type=Path)
    args = parser.parse_args()

    rom = args.rom.read_bytes()
    dmadata_offset = find_dmadata(rom)
    dma = read_dma_entries(rom, dmadata_offset)
    message_data = read_dma_file(rom, dma[29])
    code = read_dma_file(rom, dma[31])
    table_offset = find_message_table(code)
    rows = read_message_rows(code, table_offset)
    if len(rows) != 4589:
        raise ValueError(f"unexpected iQue message count: {len(rows)}")

    charmap = load_charmap(args.charmap)
    messages = []
    symbol_frequencies: Counter[int] = Counter()
    text_lines = []
    for row_index, (offset, text_id) in enumerate(rows):
        end = rows[row_index + 1][0] if row_index + 1 < len(rows) else len(message_data)
        raw = message_data[offset:end]
        body = raw[11:] if len(raw) >= 11 else b""
        tokens, decoded = tokenize(body, charmap)
        for token in tokens:
            if len(token) == 6 and token[0] == "<" and token[-1] == ">":
                value = int(token[1:-1], 16)
                if 0xE900 <= value <= 0xF0FF:
                    symbol_frequencies[value] += 1
        messages.append(
            {
                "text_id": f"{text_id:04X}",
                "offset": f"{offset:06X}",
                "size": len(raw),
                "header_hex": raw[:11].hex().upper(),
                "raw_hex": raw.hex().upper(),
                "tokens": tokens,
                "decoded": decoded,
            }
        )
        text_lines.append(f"[{text_id:04X}] {decoded}")

    report = {
        "format": "z64re-cn-ique-raw-v1",
        "rom_sha256": hashlib.sha256(rom).hexdigest().upper(),
        "dmadata_offset": f"{dmadata_offset:06X}",
        "dma_entry_count": len(dma),
        "message_table_code_offset": f"{table_offset:06X}",
        "message_count": len(messages),
        "unique_double_byte_symbols": len(symbol_frequencies),
        "double_byte_symbol_frequencies": {
            f"{symbol:04X}": count for symbol, count in sorted(symbol_frequencies.items())
        },
        "charmap_entries": len(charmap),
        "messages": messages,
    }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.text.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.text.write_text("\n".join(text_lines) + "\n", encoding="utf-8")
    summary = {
        key: value
        for key, value in report.items()
        if key not in ("messages", "double_byte_symbol_frequencies")
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
