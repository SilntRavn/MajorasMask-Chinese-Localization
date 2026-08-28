#!/usr/bin/env python3
"""Discover HWDE display strings that occur in the US Majora's Mask script."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from audit_untranslated import extract_messages
from extract_hwde_terms import aligned_pairs


LABEL_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 '&!?.,:+/()\-]*\Z")


def clean_hw_label(value: str) -> str:
    return re.sub(r"\x1b[A-Za-z0-9]+", "", value).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--retail-rom", type=Path, required=True)
    parser.add_argument("--decompressed-rom", type=Path, required=True)
    parser.add_argument("--msgdata", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    messages = extract_messages(
        args.retail_rom.read_bytes(), args.decompressed_rom.read_bytes()
    )
    mm_texts = [
        (str(message["text_id_hex"]), str(message["text"]).casefold())
        for message in messages
    ]
    corpus = "\n".join(text for _, text in mm_texts)

    matches: dict[tuple[str, str], dict[str, set[int] | set[str]]] = defaultdict(
        lambda: {"tables": set(), "entries": set(), "message_ids": set()}
    )
    for table, entry, english, chinese in aligned_pairs(args.msgdata.read_bytes()):
        label = clean_hw_label(english)
        if (
            not chinese.strip()
            or "\n" in label
            or len(label) > 60
            or len(label.split()) > 7
            or not re.search(r"[A-Za-z]{2}", label)
            or LABEL_RE.fullmatch(label) is None
        ):
            continue

        needle = label.casefold()
        if needle not in corpus:
            continue
        boundary = re.compile(rf"(?<![A-Za-z]){re.escape(needle)}(?![A-Za-z])")
        message_ids = {
            message_id for message_id, text in mm_texts if boundary.search(text)
        }
        if not message_ids:
            continue

        row = matches[(label, chinese.strip())]
        row["tables"].add(table)
        row["entries"].add(entry)
        row["message_ids"].update(message_ids)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(
            ["english", "hwde_simplified_chinese", "hwde_tables", "hwde_entries", "mm_message_ids"]
        )
        for (english, chinese), evidence in sorted(
            matches.items(), key=lambda item: (item[0][0].casefold(), item[0][1])
        ):
            writer.writerow(
                [
                    english,
                    chinese,
                    ",".join(map(str, sorted(evidence["tables"]))),
                    ",".join(map(str, sorted(evidence["entries"]))),
                    ",".join(sorted(evidence["message_ids"])),
                ]
            )

    print(f"MM messages: {len(messages)}")
    print(f"candidate pairs: {len(matches)}")
    print(f"unique English strings: {len({key[0] for key in matches})}")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
