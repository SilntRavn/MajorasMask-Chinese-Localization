#!/usr/bin/env python3
"""Install generated title-screen HD assets into an existing RT64 pack."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


ASSETS = (
    ("TitleSubtitle", "塞尔达传说 魔吉拉的面具"),
    ("PressStart", "按 START 继续"),
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", type=Path, required=True)
    parser.add_argument("--generated", type=Path, required=True)
    parser.add_argument("--title-hash", required=True)
    parser.add_argument("--press-start-hash", required=True)
    args = parser.parse_args()

    hashes = (args.title_hash.lower(), args.press_start_hash.lower())
    target_dir = args.pack / "CN" / "Title Screen"
    target_dir.mkdir(parents=True, exist_ok=True)

    database_path = args.pack / "rt64.json"
    database = json.loads(database_path.read_text(encoding="utf-8"))
    textures = database["textures"]
    replaced_hashes = set(hashes)
    textures[:] = [
        entry for entry in textures
        if entry.get("hashes", {}).get("rt64", "").lower() not in replaced_hashes
        and entry.get("path") not in {
            "CN\\Title Screen\\TitleSubtitle",
            "CN\\Title Screen\\PressStart",
        }
    ]

    for (name, _), rt64_hash in zip(ASSETS, hashes):
        shutil.copy2(args.generated / f"{name}.png", target_dir / f"{name}.png")
        textures.append({
            "hashes": {"rice": "", "rt64": rt64_hash},
            "path": f"CN\\Title Screen\\{name}",
            "operation": "stall",
        })
    database_path.write_text(
        json.dumps(database, ensure_ascii=False, indent=4) + "\n", encoding="utf-8"
    )

    report_path = args.pack / "mapping-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["title_screen"] = [
        {
            "source": f"NRM embedded {name} IA8 texture",
            "label": label,
            "status": "accepted",
            "mapping": "mod_embedded_texture",
            "rice": "",
            "rt64": rt64_hash,
        }
        for (name, label), rt64_hash in zip(ASSETS, hashes)
    ]
    report["accepted"] = len(textures)
    report["accepted_sources"] = len(textures)
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"accepted": len(textures), "hashes": hashes}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
