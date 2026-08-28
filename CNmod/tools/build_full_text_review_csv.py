#!/usr/bin/env python3
"""Build the complete English/Chinese message review CSV."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path


MSGID_RE = re.compile(r"^MSGID\[([0-9A-F]{4})\]: (.*)$")


def read_chinese(path: Path) -> dict[str, str]:
    messages: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = MSGID_RE.match(line)
        if match:
            messages[match.group(1)] = match.group(2)
    return messages


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--english", type=Path, required=True)
    parser.add_argument("--chinese", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    english = json.loads(args.english.read_text(encoding="utf-8"))
    chinese = read_chinese(args.chinese)
    rows = []
    for message in english:
        message_id = str(message["id"]).upper().zfill(4)
        rows.append((message_id, message["text"], chinese.get(message_id, ""), ""))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as output_file:
        writer = csv.writer(output_file, lineterminator="\n")
        writer.writerow(("消息ID", "英文", "中文", "修改"))
        writer.writerows(rows)

    missing = sum(not row[2] for row in rows)
    print(f"messages={len(rows)} chinese={len(rows) - missing} missing_chinese={missing} output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
