#!/usr/bin/env python3
"""List effective messages that still use the legacy Chinese draft."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from audit_untranslated import extract_messages
from generate_mod_data import map_messages, parse_id_messages
from review_translation import parse_messages


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--translation", type=Path, required=True)
    parser.add_argument("--supplemental", type=Path, required=True)
    parser.add_argument("--retail-rom", type=Path, required=True)
    parser.add_argument("--decompressed-rom", type=Path, required=True)
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--text", type=Path, required=True)
    args = parser.parse_args()

    retail = args.retail_rom.read_bytes()
    decompressed = args.decompressed_rom.read_bytes()
    legacy, _ = parse_messages(args.translation.read_text(encoding="utf-8"))
    mapped, _, _ = map_messages(legacy, retail, decompressed)
    supplemental, _ = parse_id_messages(args.supplemental.read_text(encoding="utf-8"))
    overridden = {int(message["text_id"]) for message in supplemental}
    originals = {
        int(message["text_id"]): message
        for message in extract_messages(retail, decompressed)
    }

    queue = []
    for message in sorted(mapped, key=lambda item: int(item["text_id"])):
        text_id = int(message["text_id"])
        if text_id in overridden:
            continue
        original = originals.get(text_id)
        queue.append(
            {
                "text_id": text_id,
                "text_id_hex": f"{text_id:04X}",
                "original_text": "" if original is None else original["text"],
                "legacy_text": message["text"],
            }
        )

    report = {
        "remaining_legacy_message_count": len(queue),
        "messages": queue,
    }
    args.json.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    args.text.write_text(
        "\n\n".join(
            "\n".join(
                (
                f'MSGID[{message["text_id_hex"]}]',
                f'EN: {message["original_text"]}',
                f'OLD: {message["legacy_text"]}',
                )
            )
            for message in queue
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"remaining_legacy_message_count": len(queue)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
