#!/usr/bin/env python3
"""Apply the Chinese string map to a deobfuscated TIS-100 Assembly-CSharp.dll.

The base assembly must have been deobfuscated with de4dot (Eazfuscator.NET 3.3)
first. The patcher only rewrites ldstr operands and writes a new assembly; it
does not ship or reproduce the original game assembly.

Usage:
    python tools/build_assembly.py .build/Assembly-CSharp.clean.dll "直接复制到游戏目录/tis100_Data/Managed/Assembly-CSharp.dll"
"""
from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATCHER = ROOT / "tools/bin/PatchAssembly.exe"


def make_map() -> dict[str, str]:
    levels = json.loads((ROOT / "translations/levels.json").read_text("utf-8"))["levels"]
    ui = json.loads((ROOT / "translations/assembly_ui.json").read_text("utf-8"))
    mapping: dict[str, str] = {}

    def add(src: str, dst: str) -> None:
        if not src or not dst:
            return
        if src in mapping and mapping[src] != dst:
            raise ValueError("conflicting translations for source string: " + repr(src[:80]))
        mapping[src] = dst

    for level in levels:
        # Assembly holds main-campaign titles/goals; TIS-NET ones live in Lua TextAssets.
        # Adding them anyway is harmless and lets the same map document every level.
        add(level["title"]["en"], level["title"]["zh"])
        add(level["goal"]["en"], level["goal"]["zh"])
        journal_en = level["journal"].get("assembly_source") or level["journal"]["en"]
        journal_zh = level["journal"]["zh"]
        if journal_en and journal_zh:
            add(journal_en, journal_zh)
    for source, target in ui.items():
        add(source, target)
    return mapping


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="deobfuscated Assembly-CSharp.dll (strings still English)")
    parser.add_argument("output", help="translated Assembly-CSharp.dll to write")
    args = parser.parse_args()

    base = Path(args.base).resolve()
    output = Path(args.output).resolve()
    if not base.is_file():
        raise SystemExit("找不到解密后的基础程序集。请先按 tools/README.md 运行 de4dot。")
    if not PATCHER.is_file():
        raise SystemExit("找不到补丁工具 tools/bin/PatchAssembly.exe")
    mapping = make_map()
    build_dir = ROOT / ".build"
    build_dir.mkdir(exist_ok=True)
    map_path = build_dir / "assembly-map.tsv"
    rows = [
        base64.b64encode(src.encode("utf-8")).decode("ascii")
        + "\t"
        + base64.b64encode(dst.encode("utf-8")).decode("ascii")
        for src, dst in sorted(mapping.items())
    ]
    map_path.write_text("\n".join(rows) + "\n", encoding="ascii")
    output.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([str(PATCHER), str(base), str(map_path), str(output)], text=True)
    if proc.returncode != 0:
        return proc.returncode
    print(f"Saved translated assembly: {output} ({output.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
