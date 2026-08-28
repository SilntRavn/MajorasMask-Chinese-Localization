#!/usr/bin/env python3
"""Compare translated page boundaries with the US ROM message boundaries."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from audit_untranslated import extract_messages
from generate_mod_data import map_messages, parse_id_messages, parse_pages
from review_translation import parse_messages


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--translation", type=Path, required=True)
    parser.add_argument("--supplemental", type=Path)
    parser.add_argument("--retail-rom", type=Path, required=True)
    parser.add_argument("--decompressed-rom", type=Path, required=True)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()

    retail = args.retail_rom.read_bytes()
    decompressed = args.decompressed_rom.read_bytes()
    legacy, _ = parse_messages(args.translation.read_text(encoding="utf-8"))
    mapped, _, _ = map_messages(legacy, retail, decompressed)
    translated = {int(message["text_id"]): message for message in mapped}

    if args.supplemental is not None and args.supplemental.exists():
        supplemental, _ = parse_id_messages(args.supplemental.read_text(encoding="utf-8"))
        translated.update({int(message["text_id"]): message for message in supplemental})

    originals = {
        int(message["text_id"]): message
        for message in extract_messages(retail, decompressed)
    }
    mismatches = []
    unknown_tokens: set[str] = set()
    for text_id, translated_message in sorted(translated.items()):
        original = originals.get(text_id)
        if original is None:
            continue
        original_pages = len(parse_pages(str(original["text"]), set()))
        translated_pages = len(parse_pages(str(translated_message["text"]), unknown_tokens))
        if original_pages != translated_pages:
            mismatches.append(
                {
                    "text_id": f"{text_id:04X}",
                    "original_pages": original_pages,
                    "translated_pages": translated_pages,
                    "original_text": original["text"],
                    "translated_text": translated_message["text"],
                }
            )

    report = {
        "translated_message_count": len(translated),
        "page_mismatch_count": len(mismatches),
        "unknown_tokens": sorted(unknown_tokens),
        "mismatches": mismatches,
    }
    args.json.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {key: value for key, value in report.items() if key != "mismatches"},
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
