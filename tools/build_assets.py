#!/usr/bin/env python3
"""Build the localized Unity assets for TIS-100.

The script patches only display strings, Lua puzzle descriptions, and the legacy
bitmap font atlas. It never touches puzzle logic, layouts, streams, or save keys.

Requires: UnityPy 1.26.x and Pillow (see tools/requirements.txt).
Usage:
    python tools/build_assets.py --original .tis100-zh/backup/tis100_Data/sharedassets0.assets
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

try:
    import UnityPy
except ImportError:  # pragma: no cover
    raise SystemExit("缺少 UnityPy。请先执行: python -m pip install -r tools/requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets/fonts/fusion-pixel-12px-proportional-zh_hans.ttf"
UI = json.loads((ROOT / "translations/ui.json").read_text("utf-8"))
ASSEMBLY_UI = json.loads((ROOT / "translations/assembly_ui.json").read_text("utf-8"))
LEVELS = json.loads((ROOT / "translations/levels.json").read_text("utf-8"))["levels"]
BY_TITLE = {l["title"]["en"]: l for l in LEVELS if l["id"] >= 26}


def required_glyphs() -> set[str]:
    chars: set[str] = set()
    chars.update("".join(UI.values()))
    chars.update("".join(ASSEMBLY_UI.values()))
    for level in LEVELS:
        for field in ("title", "goal", "journal"):
            chars.update(level[field]["zh"])
    return {c for c in chars if ord(c) >= 32}


def patch_bitmap_font(font_obj, required: set[str]) -> dict:
    """Append missing glyphs to this Unity 5.1 font's bitmap atlas.

    The original font has no embedded TTF (m_FontData is empty); it is a legacy
    pre-baked bitmap font. Injecting a TTF into that layout does not render in
    Unity 5.1, so this builder draws the missing glyphs into the atlas and adds
    CharacterInfo entries. Existing glyphs (including the original 8x12 ASCII
    face) are kept untouched.
    """
    font = font_obj.read()
    if getattr(font, "m_FontData", None):
        raise ValueError("expected the original bitmap font (m_FontData must be empty)")
    tex_obj = font_obj.assets_file.objects[font.m_Texture.m_PathID]
    tex = tex_obj.read()
    original_img = tex.image.convert("RGBA")
    old_w, old_h = original_img.size
    if (old_w, old_h) != (256, 256):
        raise ValueError(f"unexpected original font atlas size: {old_w}x{old_h}")
    rects = list(font.m_CharacterRects)
    existing = {int(r.index) for r in rects}
    if len(existing) != len(rects):
        raise ValueError("duplicate glyph indexes in the original font")
    missing = sorted(c for c in required if ord(c) not in existing)
    if not missing:
        return {"injected": 0, "total": len(rects), "atlas": [old_w, old_h]}

    new_w = 512
    cell, margin = 12, 1
    stride = cell + margin
    cols = new_w // stride
    rows_needed = (len(missing) + cols - 1) // cols
    top_height_needed = rows_needed * stride
    new_h = old_h
    while new_h - old_h < top_height_needed:
        new_h *= 2
    at_w, at_h = new_w, new_h
    top_pixels = at_h - old_h
    # Original atlas goes at the bottom-left; new glyph rows go above it.
    new_img = Image.new("RGBA", (at_w, at_h), (0, 0, 0, 0))
    new_img.paste(original_img, (0, top_pixels))

    sx, sy = old_w / at_w, old_h / at_h
    for rect in rects:
        rect.uv.x *= sx
        rect.uv.width *= sx
        rect.uv.y *= sy
        rect.uv.height *= sy

    template = next((r for r in rects if int(r.index) == 65), None)
    if template is None or template.flipped:
        raise ValueError("could not find the upright 'A' glyph template")
    pil_font = ImageFont.truetype(str(FONT), cell)
    rendered = []
    for n, ch in enumerate(missing):
        # Render upright in a 12x12 cell with baseline at y=10, then store the
        # cell vertically flipped. In this old atlas the UV uses a negative
        # height and the engine flips the cell when sampling it.
        mask = Image.new("L", (cell, cell), 0)
        ImageDraw.Draw(mask).text((0, 10), ch, font=pil_font, fill=255, anchor="ls")
        mask = mask.point(lambda p: 255 if p >= 128 else 0)
        if not mask.getbbox():
            raise ValueError(f"font renders an empty glyph for U+{ord(ch):04X}")
        col, row = n % cols, n // cols
        x, y = col * stride, row * stride
        preflipped = mask.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        new_img.paste((0, 0, 0, 255), (x, y, x + cell, y + cell), preflipped)
        entry = copy.deepcopy(template)
        entry.index = ord(ch)
        entry.uv.x = x / at_w
        entry.uv.y = (at_h - y) / at_h
        entry.uv.width = cell / at_w
        entry.uv.height = -cell / at_h
        entry.vert.x = 0.0
        entry.vert.y = 0.0
        entry.vert.width = float(cell)
        entry.vert.height = -float(cell)
        entry.width = float(cell)
        entry.flipped = False
        rects.append(entry)
        rendered.append(ch)

    rects.sort(key=lambda r: int(r.index))
    font.m_CharacterRects = rects
    font.save()
    tex.image = new_img
    tex.save()
    return {
        "injected": len(rendered),
        "total": len(rects),
        "atlas": [at_w, at_h],
        "missing": missing,
    }


def extract_get_name(text: str) -> str:
    m = re.search(r"function\s+get_name\s*\(\s*\)(.*?)\bend\b", text, re.S)
    if not m:
        raise ValueError("get_name() not found")
    body = re.sub(r"--[^\r\n]*", "", m.group(1))
    r = re.search(r'\breturn\s*"((?:[^"\\]|\\.)*)"', body)
    if not r:
        raise ValueError("get_name() return value not found")
    return json.loads('"' + r.group(1) + '"')


def find_description_braces(text: str) -> tuple[int, int]:
    m = re.search(r"function\s+get_description\s*\(\s*\)", text)
    if not m:
        raise ValueError("get_description() not found")
    r = re.search(r"\breturn\s*", text[m.end():])
    if not r:
        raise ValueError("get_description() return not found")
    start = text.find("{", m.end() + r.end())
    if start < 0:
        raise ValueError("description table not found")
    depth, i, quote = 0, start, None
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif text.startswith("--", i):
            nl = text.find("\n", i)
            if nl < 0:
                break
            i = nl + 1
            continue
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return start, i
        i += 1
    raise ValueError("unbalanced description table")


def lua_goal_items(goal: str) -> list[str]:
    items: list[str] = []
    for line in goal.splitlines():
        if line.startswith("> "):
            items.append(line[2:].strip())
        elif line.strip():
            if not items:
                raise ValueError("continuation line without a leading bullet: " + line)
            items[-1] += line.strip()
    return items


def patch_lua(text: str, level: dict) -> str:
    title = level["title"]["zh"]
    pattern = re.compile(r'(function\s+get_name\s*\(\s*\)[\s\S]*?\breturn\s*)"((?:[^"\\]|\\.)*)"')
    text2, n = pattern.subn(lambda m: m.group(1) + json.dumps(title, ensure_ascii=False), text, count=1)
    if n != 1:
        raise ValueError("unexpected get_name patch count: " + str(n))
    start, end = find_description_braces(text2)
    nl = "\r\n" if "\r\n" in text2 else "\n"
    items = lua_goal_items(level["goal"]["zh"])
    table = "{" + nl + nl.join("\t\t" + json.dumps(item, ensure_ascii=False) + "," for item in items) + nl + "\t}"
    text3 = text2[:start] + table + text2[end + 1:]
    if extract_get_name(text3) != title:
        raise AssertionError("get_name verification failed")
    return text3


def rebuild_text_asset(raw: bytes, script_bytes: bytes) -> bytes:
    """Repack a Unity 5.1 TextAsset raw object.

    Layout: m_Name (aligned string), m_Script (aligned string), m_PathName (empty aligned string).
    """
    nlen = struct.unpack_from("<I", raw, 0)[0]
    off = (4 + nlen + 3) & ~3
    new_raw = raw[:off] + struct.pack("<I", len(script_bytes)) + script_bytes
    new_raw += b"\0" * ((-len(new_raw)) % 4)
    new_raw += b"\0\0\0\0"  # m_PathName: empty aligned string
    return new_raw


def build(original: Path, outdir: Path) -> Path:
    if not original.is_file():
        raise SystemExit(f"找不到原始资源: {original}")
    if not FONT.is_file():
        raise SystemExit(f"找不到字体: {FONT}")
    env = UnityPy.load(str(original))

    changed_ui = 0
    changed_lua = 0
    font_obj = None
    for obj in list(env.objects):
        if obj.type.name == "MonoBehaviour":
            raw = obj.get_raw_data()
            sid = struct.unpack_from("<Q", raw, 20)[0]
            if sid != 283:  # UnityEngine.UI.Text in this exact build
                continue
            ln = struct.unpack_from("<I", raw, 112)[0]
            old = raw[116:116 + ln].decode("utf-8")
            if old not in UI:
                continue
            nb = UI[old].encode("utf-8")
            new_raw = raw[:112] + struct.pack("<I", len(nb)) + nb
            new_raw += b"\0" * ((-len(new_raw)) % 4)
            obj.set_raw_data(new_raw)
            changed_ui += 1
        elif obj.type.name == "TextAsset":
            a = obj.read()
            script = a.m_Script
            if isinstance(script, bytes):
                script = script.decode("utf-8-sig")
            title = extract_get_name(script)
            if title not in BY_TITLE:
                raise ValueError(f"no level matches Lua title {title!r} in TextAsset {a.m_Name!r}")
            new_text = patch_lua(script, BY_TITLE[title])
            obj.set_raw_data(rebuild_text_asset(obj.get_raw_data(), new_text.encode("utf-8")))
            changed_lua += 1
        elif obj.type.name == "Font":
            font_obj = obj

    if changed_lua != 25:
        raise ValueError(f"expected 25 TIS-NET TextAssets, got {changed_lua}")
    if font_obj is None:
        raise ValueError("font object not found")
    required = required_glyphs()
    font_report = patch_bitmap_font(font_obj, required)

    outdir.mkdir(parents=True, exist_ok=True)
    env.save(out_path=str(outdir))
    outfile = outdir / original.name
    if not outfile.exists():
        raise RuntimeError("UnityPy did not create " + str(outfile))

    # Reload and verify the saved file rather than trusting the in-memory tree.
    check = UnityPy.load(str(outfile))
    counts = Counter(o.type.name for o in check.objects)
    if counts.get("Font") != 1 or counts.get("TextAsset") != 25 or counts.get("MonoBehaviour") != 1055:
        raise AssertionError("object counts changed: " + repr(dict(counts)))
    targets = set(UI.values())
    translated = 0
    for obj in check.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        if struct.unpack_from("<Q", raw, 20)[0] != 283:
            continue
        ln = struct.unpack_from("<I", raw, 112)[0]
        if raw[116:116 + ln].decode("utf-8") in targets:
            translated += 1
    if translated != changed_ui:
        raise AssertionError(f"translated Text count mismatch: {translated} != {changed_ui}")
    checked_names = set()
    reloaded_font = None
    required_indexes = {ord(c) for c in required}
    for obj in check.objects:
        if obj.type.name == "TextAsset":
            a = obj.read()
            text = a.m_Script if isinstance(a.m_Script, str) else a.m_Script.decode("utf-8-sig")
            checked_names.add(extract_get_name(text))
        elif obj.type.name == "Font":
            reloaded_font = obj.read()
            if reloaded_font.m_FontData:
                raise AssertionError("font unexpectedly contains embedded TTF data")
            have = {int(r.index) for r in reloaded_font.m_CharacterRects}
            if required_indexes - have:
                raise AssertionError(
                    "font atlas still misses glyphs: "
                    + "".join(chr(i) for i in sorted(required_indexes - have))
                )
    if checked_names != {l["title"]["zh"] for l in LEVELS if l["id"] >= 26}:
        raise AssertionError("Lua title set mismatch after save")
    if reloaded_font is None:
        raise AssertionError("font verification failed")
    boxes = {o.path_id: o for o in check.objects}
    reloaded_tex = boxes[reloaded_font.m_Texture.m_PathID].read()
    if [reloaded_tex.m_Width, reloaded_tex.m_Height] != font_report["atlas"]:
        raise AssertionError("font atlas dimensions verification failed")
    if reloaded_tex.m_TextureFormat not in (4, 5):
        raise AssertionError("unexpected font atlas texture format: " + str(reloaded_tex.m_TextureFormat))

    print(f"UI Text components rewritten: {changed_ui}")
    print(f"Lua puzzle descriptions rewritten: {changed_lua}")
    print(f"Font glyphs added to atlas: {font_report['injected']} (total {font_report['total']})")
    print(f"Font atlas size: {font_report['atlas'][0]}x{font_report['atlas'][1]}")
    print(f"Saved: {outfile} ({outfile.stat().st_size} bytes)")
    return outfile


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", default=str(ROOT / ".tis100-zh/backup/tis100_Data/sharedassets0.assets"))
    parser.add_argument(
        "--output-dir",
        default=str(ROOT / "直接复制到游戏目录/tis100_Data"),
    )
    args = parser.parse_args()
    build(Path(args.original).resolve(), Path(args.output_dir).resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
