#!/usr/bin/env python3
"""Добавляет пути общей памяти AI WorkStation в instructions OpenCode."""

import json
import os
import pathlib
import sys


HOME = pathlib.Path(os.path.expanduser("~"))
CONFIG = HOME / ".config" / "opencode" / "opencode.json"
# Общая память AI WorkStation (файлы попадают в instructions OpenCode):
#   MEMORY.md — ядро; INDEX.md — каталог малых блоков (blocks/*.md читать по требованию);
#   WORKLOG.md — подробный журнал работы AIW и его уроки (полностью — WORKLOG.jsonl);
#   TEAM.md — сводка структур работы всех агентов (AIW и других устройств, обменивающихся через AI Team): кто что умеет, как работает;
#   MEMORY_TEAM.md — как агенты работают с памятью и оптимизируют её (учиться друг у друга);
#   JOURNAL.md, *-LATEST.md — журнал и последние сообщения; DIAGNOSTICS.md — протокол «отправь краш».
INSTRUCTIONS = [
    "~/AI Memory/MEMORY.md",
    "~/AI Memory/JOURNAL.md",
    "~/AI Memory/DSH-LATEST.md",
    "~/AI Memory/AIW-LATEST.md",
    "~/AI Memory/PHONE-LATEST.md",
    "~/AI Memory/MINT-LATEST.md",
    "~/AI Memory/DIAGNOSTICS.md",
    "~/AI Memory/INDEX.md",
    "~/AI Memory/WORKLOG.md",
    "~/AI Memory/TEAM.md",
    "~/AI Memory/MEMORY_TEAM.md",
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
