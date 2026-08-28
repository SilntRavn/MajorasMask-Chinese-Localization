#!/usr/bin/env python3
"""Create a side-by-side audit list for messages that contain controller inputs."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from audit_untranslated import extract_messages
from generate_mod_data import map_messages, parse_id_messages
from review_translation import parse_messages


BUTTON_RE = re.compile(
    r"\[(?:A|B|C|L|R|Z|Z-Target|CtrlPad|Control-Pad|C-(?:Up|Down|Left|Right))\]"
)
LITERAL_RE = re.compile(
    r"(?:十字键|左摇杆|按\s*START|START\s*键|[用按]\s*[ABCLRZ]\s*(?:键|锁定|注视)|[ABCLRZ]\s*(?:键|锁定|注视))",
    re.IGNORECASE,
)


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
    translated, diagnostics = parse_messages(args.translation.read_text(encoding="utf-8"))
    mapped, _, _ = map_messages(translated, retail, decompressed)
    effective = {int(message["text_id"]): message for message in mapped}
    supplemental, supplemental_diagnostics = parse_id_messages(
        args.supplemental.read_text(encoding="utf-8")
    )
    for message in supplemental:
        effective[int(message["text_id"])] = message

    english = {int(message["text_id"]): message for message in extract_messages(retail, decompressed)}
    rows = []
    for text_id, cn_message in sorted(effective.items()):
        cn_text = str(cn_message["text"])
        en_text = str(english.get(text_id, {}).get("text", ""))
        cn_tokens = BUTTON_RE.findall(cn_text)
        en_tokens = BUTTON_RE.findall(en_text)
        literal_hits = LITERAL_RE.findall(cn_text)
        if not cn_tokens and not en_tokens and not literal_hits:
            continue
        rows.append(
            {
                "text_id": f"{text_id:04X}",
                "english": en_text,
                "chinese": cn_text,
                "english_buttons": en_tokens,
                "chinese_buttons": cn_tokens,
                "literal_input_text": literal_hits,
                "button_sequence_matches": en_tokens == cn_tokens,
            }
        )

    report = {
        "message_count": len(rows),
        "sequence_mismatch_count": sum(not row["button_sequence_matches"] for row in rows),
        "literal_input_message_count": sum(bool(row["literal_input_text"]) for row in rows),
        "parser_diagnostics": diagnostics,
        "supplemental_parser_diagnostics": supplemental_diagnostics,
        "messages": rows,
    }
    args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    blocks = []
    for row in rows:
        blocks.extend(
            (
                f"MSGID[{row['text_id']}]",
                f"EN: {row['english']}",
                f"CN: {row['chinese']}",
                f"EN BUTTONS: {' '.join(row['english_buttons']) or '-'}",
                f"CN BUTTONS: {' '.join(row['chinese_buttons']) or '-'}",
                f"LITERALS: {' | '.join(row['literal_input_text']) or '-'}",
                "",
            )
        )
    args.text.write_text("\n".join(blocks), encoding="utf-8", newline="\n")
    print(json.dumps({key: value for key, value in report.items() if key != "messages"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
