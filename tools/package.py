#!/usr/bin/env python3
"""Build the portable ZIP using an explicit file list and stable timestamps."""
from pathlib import Path
import hashlib
import zipfile

root = Path(__file__).resolve().parents[1]
skill = root / "skills" / "appstore-localized-shots"
out = root / "dist"
out.mkdir(exist_ok=True)
archive = out / (skill.name + ".zip")
files = ["SKILL.md", "agents/openai.yaml", "assets/LocaleShot.swift", "references/adapt.md",
         "scripts/shotkit", "scripts/test_shotkit.py", "scripts/export_raw.py", "LICENSE"]
with zipfile.ZipFile(archive, "w") as z:
    for rel in files:
        source = (root if rel == "LICENSE" else skill) / rel
        entry = zipfile.ZipInfo(skill.name + "/" + rel, date_time=(2026, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = (0o100755 if rel in ("scripts/shotkit", "scripts/export_raw.py") else 0o100644) << 16
        z.writestr(entry, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
print(digest, archive.name)
(out / "SHA256SUMS").write_text(f"{digest}  {archive.name}\n")
