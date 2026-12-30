#!/usr/bin/env python3
"""Archive an audited batch without starting the simulator or touching PNG pixels."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct


def export(batch, device, output):
    safe = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")
    if not safe.fullmatch(device):
        raise ValueError("Use a short device label, for example iPhone-17-Pro")
    audit = json.loads((batch / "audit.json").read_text())
    scenes, languages = audit["scenes"], audit["languages"]
    if (len(audit["launches"]) != 1 or audit["source"]["changedAddedRemoved"]
            or not all(safe.fullmatch(n) for n in scenes + languages)):
        raise ValueError("Expected a completed batch with unchanged inputs")
    expected = {f"{s}--{c}.png": (s, c) for s in scenes for c in languages}
    files = {}
    for line in (batch / "events.jsonl").read_text().splitlines():
        row = json.loads(line)
        event = row.get("event", {})
        if "file" not in event:
            continue
        name = event["file"]
        if row["op"] != "language" or event["native"] or name in files or name not in expected:
            raise ValueError("Unexpected frame")
        files[name] = event["sha256"]
    if not expected or files.keys() != expected.keys() or len(files) != audit["frames"]:
        raise ValueError("Missing or unexpected frames")
    output.mkdir(parents=True, exist_ok=False)
    entries = []
    for name, (scene, language) in expected.items():
        image = batch / name
        if image.is_symlink():
            raise ValueError("Unexpected symlink")
        data = image.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != files[name] or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Invalid frame {name}")
        path = Path(device) / language / (scene + ".png")
        destination = output / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as f:
            f.write(data)
        entries.append(dict(file=str(path), sha256=digest, pixels=struct.unpack(">II", data[16:24])))
    (output / "manifest.json").write_text(json.dumps(entries, indent=2) + "\n")
    print(f"Archived {len(entries)} verified PNGs in {output}")
    return entries


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", type=Path, help="Audited batch folder containing events.jsonl and audit.json")
    p.add_argument("output", type=Path, help="New archive folder outside the source checkout")
    p.add_argument("--device", required=True, help="Device label, for example iPhone-17-Pro")
    args = p.parse_args()
    export(args.batch, args.device, args.output)
