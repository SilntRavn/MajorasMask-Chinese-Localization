#!/usr/bin/env python3
"""Audit Chinese message line breaks without treating full-width wrapping as an error."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


HEADER_RE = re.compile(r"^MSGID\[([0-9A-Fa-f]{4})\]:\s?(.*)$")
TOKEN_RE = re.compile(r"(\{[^}]*\}|\[[^]]*\])")
PAGE_RE = re.compile(r"\{(?:BOX_BREAK|BOX_BREAK2|BOX_BREAK_DELAYED)(?::[^}]*)?\}")
NEWLINE_RE = re.compile(r"\{\\[nr]\}")
LEADING_PUNCTUATION = frozenset("，。！？、；：,.!?;:）》】」』")
MAX_VISIBLE_GLYPHS = 19

# These short final beats are deliberate pauses or punch lines, not inherited layout.
INTENTIONAL_SHORT_BREAK_IDS = {
    0x190C, 0x1929, 0x194B, 0x1959, 0x1F44, 0x1F51, 0x1F5F,
    0x1F65, 0x1FA4, 0x1FCC, 0x200E, 0x2013, 0x2017, 0x204C,
    0x2079, 0x232E, 0x2338, 0x2358, 0x235E, 0x2360,
}

# Narrative text in these messages is deliberately split into fixed 19-cell
# rows. Leading punctuation is valid when it lands at a row boundary.
FIXED_GRID_IDS = {
    0x1F52, 0x1F53, 0x1F54, 0x1F55, 0x1F56,
    0x2904, 0x2905, 0x290B, 0x290C,
}

BUTTON_TEXT = {
    "A": "◉",
    "B": "◉",
    "C": "◉",
    "L": "◉",
    "R": "◉",
    "Z": "◉",
    "Z-Target": "◉",
    "CtrlPad": "◉",
    "Control-Pad": "◉",
    "C-Left": "◉",
    "C-Right": "◉",
    "C-Up": "◉",
    "C-Down": "◉",
}


def visible_text(text: str) -> str:
    output: list[str] = []
    for part in TOKEN_RE.split(text):
        if not part or part.startswith("{"):
            continue
        if part.startswith("["):
            token = part[1:-1]
            if re.fullmatch(r"[0-9A-Fa-f]{2}|[0-9A-Fa-f]{6}", token):
                continue
            output.append(BUTTON_TEXT.get(token, token))
        else:
            output.append(part)
    return "".join(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()

    messages = []
    for source_line, line in enumerate(
        args.input.read_text(encoding="utf-8").splitlines(), 1
    ):
        match = HEADER_RE.match(line)
        if match:
            messages.append((int(match.group(1), 16), source_line, match.group(2)))

    findings: list[dict[str, object]] = []
    intentional_short_breaks = 0
    explicit_newlines = 0
    for text_id, source_line, text in messages:
        explicit_newlines += len(NEWLINE_RE.findall(text))

        if re.search(r"(?:——|—)[^{}，]{1,10}，(?:店主|老板|馆长|会长|队长)", text):
            findings.append(
                {
                    "text_id": f"{text_id:04X}",
                    "source_line": source_line,
                    "kind": "signature_uses_comma",
                }
            )

        if "CHOICE}" in text or 0x1C00 <= text_id < 0x1D00:
            continue

        for page in PAGE_RE.split(text):
            raw_lines = NEWLINE_RE.split(page)
            for index in range(1, len(raw_lines)):
                previous = visible_text(raw_lines[index - 1]).rstrip()
                current = visible_text(raw_lines[index]).lstrip()
                if not previous or not current:
                    continue
                if (
                    text_id not in FIXED_GRID_IDS
                    and current[0] in LEADING_PUNCTUATION
                ):
                    findings.append(
                        {
                            "text_id": f"{text_id:04X}",
                            "source_line": source_line,
                            "kind": "line_starts_with_punctuation",
                            "previous": previous,
                            "current": current,
                        }
                    )
                if (
                    len(current) <= 4
                    and len(previous) + len(current) <= MAX_VISIBLE_GLYPHS
                ):
                    if text_id in INTENTIONAL_SHORT_BREAK_IDS:
                        intentional_short_breaks += 1
                    else:
                        findings.append(
                            {
                                "text_id": f"{text_id:04X}",
                                "source_line": source_line,
                                "kind": "mergeable_short_continuation",
                                "previous": previous,
                                "current": current,
                                "combined_glyphs": len(previous) + len(current),
                            }
                        )

    report = {
        "input": str(args.input),
        "message_count": len(messages),
        "explicit_newline_count": explicit_newlines,
        "max_visible_glyphs_per_line": MAX_VISIBLE_GLYPHS,
        "intentional_short_break_count": intentional_short_breaks,
        "finding_count": len(findings),
        "findings": findings,
    }
    args.json.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps({key: value for key, value in report.items() if key != "findings"}, ensure_ascii=False))
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
