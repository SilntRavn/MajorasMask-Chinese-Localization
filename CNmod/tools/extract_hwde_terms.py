#!/usr/bin/env python3
"""Extract selected English/Simplified Chinese pairs from HWDE msgdata.bin."""

from __future__ import annotations

import argparse
import csv
import re
import struct
from pathlib import Path


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def child_starts(data: bytes, base: int) -> list[int]:
    count = u32(data, base)
    return [u32(data, base + 4 + index * 8) for index in range(count)]


def read_entry(data: bytes, table: int, index: int, encoding: str) -> str:
    relative = u32(data, table + 0x14 + index * 4)
    if relative >= 0xFFFFFF00:
        return ""
    start = table + 0x14 + relative
    end = data.find(b"\0", start)
    if end < 0:
        end = len(data)
    return data[start:end].decode(encoding, errors="replace")


def aligned_pairs(data: bytes) -> list[tuple[int, int, str, str]]:
    languages = child_starts(data, 0)
    if len(languages) < 12:
        raise ValueError(f"Expected 12 language blocks, found {len(languages)}")

    english_base = languages[1]
    chinese_base = languages[10]
    english_tables = child_starts(data, english_base)
    chinese_tables = child_starts(data, chinese_base)
    if len(english_tables) != len(chinese_tables):
        raise ValueError("English and Simplified Chinese table counts differ")

    pairs = []
    for table_index, (english_rel, chinese_rel) in enumerate(
        zip(english_tables, chinese_tables)
    ):
        english_table = english_base + english_rel
        chinese_table = chinese_base + chinese_rel
        english_count = u32(data, english_table + 8) & 0xFFFF
        chinese_count = u32(data, chinese_table + 8) & 0xFFFF
        if english_count != chinese_count:
            raise ValueError(
                f"Table {table_index} entry counts differ: "
                f"{english_count} != {chinese_count}"
            )
        for entry_index in range(english_count):
            english = read_entry(data, english_table, entry_index, "cp1252")
            chinese = read_entry(data, chinese_table, entry_index, "gbk")
            if english or chinese:
                pairs.append((table_index, entry_index, english, chinese))
    return pairs


def load_terms(paths: list[Path]) -> list[str]:
    terms = set()
    for path in paths:
        english_index = None
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if english_index is None:
                for index, cell in enumerate(cells):
                    if cell in {"英文", "英文名", "English"}:
                        english_index = index
                        break
                continue
            if english_index >= len(cells) or set(cells[english_index]) <= {"-", ":"}:
                continue
            value = cells[english_index].strip().strip("`")
            if value:
                terms.add(value)
    return sorted(terms, key=str.casefold)


def normalized(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--msgdata", type=Path, required=True)
    parser.add_argument("--terms-from", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    data = args.msgdata.read_bytes()
    pairs = aligned_pairs(data)
    terms = load_terms(args.terms_from)
    matches = []
    for term in terms:
        needle = normalized(term)
        for table, entry, english, chinese in pairs:
            haystack = normalized(english)
            if haystack == needle:
                matches.append((term, "exact", table, entry, english, chinese))
            elif re.search(rf"(?<![a-z]){re.escape(needle)}(?![a-z])", haystack):
                matches.append((term, "contained", table, entry, english, chinese))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(
            ["query", "match_type", "table", "entry", "english", "simplified_chinese"]
        )
        writer.writerows(matches)

    print(f"language pairs: {len(pairs)}")
    print(f"query terms: {len(terms)}")
    print(f"matches: {len(matches)}")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
