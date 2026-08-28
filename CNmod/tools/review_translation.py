#!/usr/bin/env python3
"""Apply audited terminology changes and validate the MM Chinese message dump."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


HEADER_RE = re.compile(r"^MSG\[([0-9A-Fa-f]+)\]:\s?(.*)$")


def parse_messages(text: str) -> tuple[list[dict[str, object]], list[str]]:
    messages: list[dict[str, object]] = []
    diagnostics: list[str] = []
    current: dict[str, object] | None = None

    for line_number, line in enumerate(text.splitlines(), 1):
        match = HEADER_RE.match(line)
        if match:
            current = {
                "address": int(match.group(1), 16),
                "address_hex": match.group(1).upper(),
                "source_line": line_number,
                "parts": [match.group(2)],
            }
            messages.append(current)
            continue

        if not line:
            continue
        if current is None:
            diagnostics.append(f"line {line_number}: content before first MSG header")
            continue
        parts = current["parts"]
        assert isinstance(parts, list)
        previous = parts[-1]
        if previous.endswith("{") and line.startswith("}"):
            parts[-1] = previous[:-1] + r"{\n}" + line[1:]
        else:
            parts[-1] = previous + line

    for message in messages:
        parts = message.pop("parts")
        assert isinstance(parts, list)
        message["text"] = "".join(parts)

    return messages, diagnostics


def apply_glossary(
    messages: list[dict[str, object]], glossary: dict[str, object]
) -> tuple[Counter[str], dict[str, list[int]]]:
    counts: Counter[str] = Counter()
    lines: dict[str, list[int]] = defaultdict(list)

    for entry in glossary["applied"]:
        old = entry["from"]
        new = entry["to"]
        for message in messages:
            text = str(message["text"])
            count = text.count(old)
            if count:
                message["text"] = text.replace(old, new)
                counts[f"{old} -> {new}"] += count
                lines[f"{old} -> {new}"].append(int(message["source_line"]))

    for entry in glossary.get("syntax_replacements", []):
        old = entry["from"]
        new = entry["to"]
        for message in messages:
            text = str(message["text"])
            count = text.count(old)
            if count:
                message["text"] = text.replace(old, new)
                counts[f"{old} -> {new}"] += count
                lines[f"{old} -> {new}"].append(int(message["source_line"]))

    by_address = {str(message["address_hex"]): message for message in messages}
    for address, replacements in glossary.get("address_replacements", {}).items():
        message = by_address.get(address)
        if message is None:
            continue
        for entry in replacements:
            old = entry["from"]
            new = entry["to"]
            text = str(message["text"])
            count = text.count(old)
            if count:
                message["text"] = text.replace(old, new)
                counts[f"{address}: {old} -> {new}"] += count
                lines[f"{address}: {old} -> {new}"].append(int(message["source_line"]))

    return counts, lines


def write_reviewed(messages: list[dict[str, object]], output: Path) -> None:
    lines = [f'MSG[{message["address_hex"]}]: {message["text"]}' for message in messages]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--glossary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    source = args.input.read_text(encoding="utf-8")
    glossary = json.loads(args.glossary.read_text(encoding="utf-8"))
    messages, diagnostics = parse_messages(source)
    replacement_counts, replacement_lines = apply_glossary(messages, glossary)

    address_counts = Counter(int(message["address"]) for message in messages)
    duplicate_addresses = {
        f"{address:06X}": count for address, count in address_counts.items() if count > 1
    }
    addresses = [int(message["address"]) for message in messages]
    nonascending = [
        {
            "previous": f"{addresses[index - 1]:06X}",
            "current": f"{addresses[index]:06X}",
            "source_line": int(messages[index]["source_line"]),
        }
        for index in range(1, len(addresses))
        if addresses[index] <= addresses[index - 1]
    ]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_reviewed(messages, args.output)
    report = {
        "source": str(args.input),
        "output": str(args.output),
        "message_count": len(messages),
        "physical_line_count": len(source.splitlines()),
        "replacement_counts": dict(replacement_counts),
        "replacement_source_lines": replacement_lines,
        "duplicate_addresses": duplicate_addresses,
        "nonascending_addresses": nonascending,
        "parser_diagnostics": diagnostics,
        "needs_review": glossary["needs_review"],
    }
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"messages: {len(messages)}")
    for replacement, count in replacement_counts.items():
        print(f"{replacement}: {count}")
    print(f"duplicate addresses: {len(duplicate_addresses)}")
    print(f"nonascending addresses: {len(nonascending)}")
    print(f"parser diagnostics: {len(diagnostics)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
