#!/usr/bin/env python3
"""Assemble manifest.json and a clean, installable release ZIP.

Run after tools/build_assembly.py and tools/build_assets.py have populated
直接复制到游戏目录/. The release contains only the project files and modified
localization files; it never contains the original game executable, original
assets, or backup copies.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"
RELEASE_NAME = f"TIS-100-zh-CN-v{VERSION}"
PAYLOAD_FILES = [
    "TIS-100 Reference Manual.pdf",
    "tis100_Data/Managed/Assembly-CSharp.dll",
    "tis100_Data/sharedassets0.assets",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    payload = ROOT / "直接复制到游戏目录"
    manual_source = ROOT / "manual/TIS-100-zh-CN.pdf"
    if not manual_source.is_file():
        raise SystemExit("manual PDF is missing: " + str(manual_source))
    (payload / "TIS-100 Reference Manual.pdf").parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(manual_source, payload / "TIS-100 Reference Manual.pdf")

    files = []
    for rel in PAYLOAD_FILES:
        p = payload / rel
        if not p.is_file():
            raise SystemExit("patch file missing: " + rel)
        files.append({"path": rel, "size": p.stat().st_size, "sha256": sha256(p)})

    manifest = {
        "name": "TIS-100 Simplified Chinese Localization",
        "version": VERSION,
        "base_game": "TIS-100 (Steam, Unity 5.1.2f1)",
        "project": "非官方社区汉化",
        "files": files,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    release = dist / RELEASE_NAME
    if release.exists():
        shutil.rmtree(release)
    (release / "tools").mkdir(parents=True)
    (release / "直接复制到游戏目录").mkdir()
    (release / "docs").mkdir()
    (release / "assets/fonts").mkdir(parents=True)
    (release / "licenses").mkdir()

    readme = (ROOT / "docs/使用说明.md").read_text("utf-8")
    # The end-user guide lives under docs/ in the repository and at the release root
    # inside the ZIP, so adapt its relative links for the release layout.
    readme = readme.replace("](manual-cover.png)", "](docs/manual-cover.png)")
    readme = readme.replace("](../CHANGELOG.md)", "](CHANGELOG.md)")
    readme = readme.replace("](../NOTICE.md)", "](NOTICE.md)")
    readme = readme.replace("](../LICENSE)", "](LICENSE)")
    (release / "README.md").write_text(readme, encoding="utf-8")
    for name in ("CHANGELOG.md", "NOTICE.md", "LICENSE"):
        shutil.copyfile(ROOT / name, release / name)
    for name in ("install.ps1", "uninstall.ps1"):
        shutil.copyfile(ROOT / "tools" / name, release / "tools" / name)
    for name in ("一键安装汉化.bat", "一键还原英文.bat"):
        shutil.copyfile(ROOT / name, release / name)
    shutil.copyfile(ROOT / "manifest.json", release / "manifest.json")
    shutil.copyfile(ROOT / "assets/fonts/OFL.txt", release / "assets/fonts/OFL.txt")
    for license_file in (ROOT / "licenses").iterdir():
        if license_file.is_file():
            shutil.copyfile(license_file, release / "licenses" / license_file.name)
    for doc in (ROOT / "docs").iterdir():
        if doc.is_file() and doc.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            shutil.copyfile(doc, release / "docs" / doc.name)
    for rel in PAYLOAD_FILES:
        src = payload / rel
        dst = release / "直接复制到游戏目录" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    zip_path = dist / f"{RELEASE_NAME}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for file in sorted(release.rglob("*")):
            if file.is_file():
                z.write(file, (Path(RELEASE_NAME) / file.relative_to(release)).as_posix())
    digest = sha256(zip_path)
    (dist / "SHA256SUMS.txt").write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    print("manifest.json generated")
    for item in files:
        print(f"  {item['path']}: {item['size']} bytes  sha256={item['sha256']}")
    print(f"Release folder: {release}")
    print(f"Release ZIP:    {zip_path} ({zip_path.stat().st_size} bytes)")
    print(f"SHA-256:        {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
