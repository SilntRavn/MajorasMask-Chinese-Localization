#!/usr/bin/env python3
"""Export effective Zora dialogue for manual speech-tic review."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

from apply_race_speech_styles import MESSAGE_RE, ZORA_IDS, ZORA_LA_IDS


CONTROL_RE = re.compile(r"\{[^}]+\}")


def visible_text(text: str) -> str:
    return CONTROL_RE.sub("", text).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reviewed", type=Path, required=True)
    parser.add_argument("--supplemental", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    messages: dict[str, str] = {}
    # Match generate_mod_data.py precedence: supplemental messages override the
    # reviewed source when both define the same message ID.
    for source in (args.reviewed, args.supplemental):
        for line in source.read_text(encoding="utf-8").splitlines():
            match = MESSAGE_RE.match(line)
            if match:
                messages[match.group(2)] = match.group(3)

    ids = sorted(ZORA_IDS | ZORA_LA_IDS, key=lambda value: int(value, 16))
    missing = [text_id for text_id in ids if text_id not in messages]
    if missing:
        raise ValueError(f"missing Zora message IDs: {', '.join(missing)}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as output_file:
        writer = csv.writer(output_file, delimiter="\t", lineterminator="\n")
        writer.writerow(("消息ID", "当前分类", "当前中文文本", "审定语气词", "备注"))
        for text_id in ids:
            current_class = "卓啦" if text_id in ZORA_LA_IDS else "卓"
            writer.writerow(
                (text_id, current_class, visible_text(messages[text_id]), "", "")
            )

    print(
        f"exported={len(ids)} zora={sum(i not in ZORA_LA_IDS for i in ids)} "
        f"zora_la={sum(i in ZORA_LA_IDS for i in ids)} output={args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
