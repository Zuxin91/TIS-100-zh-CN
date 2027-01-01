#!/usr/bin/env python3
"""Set Chinese PDF metadata and verify the rendered manual before publishing.

Usage:
    python tools/finalize_manual.py .work/manual-final-raw.pdf manual/TIS-100-zh-CN.pdf
"""
from __future__ import annotations

import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject

METADATA = {
    "/Title": "TIS-100 参考手册（简体中文非官方版）",
    "/Author": "TIS-100 非官方社区汉化",
    "/Subject": "《TIS-100》参考手册的简体中文社区译本，独立翻译并重排版",
    "/Keywords": "TIS-100, Zachtronics, 中文手册, 汉化, 非官方",
    "/Creator": "TIS-100 简体中文汉化项目",
}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    if not src.is_file():
        raise SystemExit(f"找不到待处理的 PDF: {src}")
    reader = PdfReader(str(src))
    writer = PdfWriter(clone_from=reader)
    writer.add_metadata(METADATA)
    writer.root_object.update({NameObject("/Lang"): TextStringObject("zh-CN")})
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as f:
        writer.write(f)

    check = PdfReader(str(out))
    text = "\n".join((p.extract_text() or "") for p in check.pages)
    if len(check.pages) != 13:
        raise AssertionError(f"expected 13 pages, got {len(check.pages)}")
    if "\ufffd" in text:
        raise AssertionError("replacement character found in PDF text layer")
    for needle in ("栅格智能系统", "参考手册", "指令速查表", "可视化模块", "Valve 或 Zachtronics"):
        if needle not in text:
            raise AssertionError("expected searchable text not found: " + needle)
    if str(check.trailer["/Root"].get("/Lang")) != "zh-CN":
        raise AssertionError("PDF language tag was not saved")
    print(f"Finalized {out} ({out.stat().st_size} bytes, {len(check.pages)} pages, {len(text)} text characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
