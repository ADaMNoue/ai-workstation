#!/usr/bin/env python3
"""Добавляет пути общей памяти AI WorkStation в instructions OpenCode."""

import json
import os
import pathlib
import sys


HOME = pathlib.Path(os.path.expanduser("~"))
CONFIG = HOME / ".config" / "opencode" / "opencode.json"
INSTRUCTIONS = [
    "~/AI Memory/MEMORY.md",
    "~/AI Memory/JOURNAL.md",
    "~/AI Memory/DSH-LATEST.md",
    "~/AI Memory/AIW-LATEST.md",
    "~/AI Memory/PHONE-LATEST.md",
    "~/AI Memory/MINT-LATEST.md",
]


def main():
    cfg = {}
    if CONFIG.is_file():
        try:
            cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"AIWL memory: cannot parse {CONFIG}: {exc}", file=sys.stderr)
            return 1
    if not isinstance(cfg, dict):
        print(f"AIWL memory: {CONFIG} is not a JSON object", file=sys.stderr)
        return 1
    instructions = cfg.get("instructions")
    if instructions is None:
        instructions = []
    if not isinstance(instructions, list):
        print(f"AIWL memory: instructions in {CONFIG} is not an array", file=sys.stderr)
        return 1
    changed = False
    for entry in INSTRUCTIONS:
        if entry not in instructions:
            instructions.append(entry)
            changed = True
    if not changed:
        return 0
    cfg["instructions"] = instructions
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_name(CONFIG.name + ".tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except Exception:
        pass
    os.replace(tmp, CONFIG)
    print("AIWL memory: instructions updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
