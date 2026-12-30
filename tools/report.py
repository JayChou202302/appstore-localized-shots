#!/usr/bin/env python3
"""Recalculate the two example comparisons offline from public measurements."""
from pathlib import Path
import json
import sys

DATA = Path(__file__).resolve().parents[1] / "benchmarks"


def check(row):
    n, s = len(row["languages"]), len(row["scenes"])
    launches = n if row["mode"] == "native" else 1
    if (n < 2 or s < 1 or row["launches"] != launches or row["frames"] != n * s or
            row["transitions"] != launches * (s - 1) or row["source_changes"]):
        raise ValueError("Check frame count, route, launches or original files")
    if "images" in row:
        expected = {f"{scene}--{code}.png" for scene in row["scenes"] for code in row["languages"]}
        names = [f["file"] for f in row["images"]]
        if len(names) != n * s or set(names) != expected:
            raise ValueError("Frame manifest differs from the app language list")


def compare(paths):
    sums = {}
    for path in paths:
        data = json.loads(path.read_text())
        if not data:
            raise ValueError(f"Empty record in {path}")
        count = len(data) // 2
        for i in range(0, len(data), 2):
            pair = data[i:i+2]
            if len(pair) != 2 or {r["mode"] for r in pair} != {"native", "batch"}:
                raise ValueError(f"Incomplete pair in {path}")
            for field in ("languages", "scenes", "source_files", "frames"):
                if pair[0][field] != pair[1][field]:
                    raise ValueError(f"Different {field} in control and batch")
            for r in pair:
                check(r)
                for key in ("launches", "transitions", "frames", "ledger_seconds",
                            "directory_to_last_event_seconds", "command_seconds"):
                    if r.get(key) is None:
                        continue
                    totals = sums.setdefault(key, {"native": 0, "batch": 0, "records": 0})
                    totals[r["mode"]] += r[key] / count
                    totals["records"] += 1 / count
    print("Metric                                 Per language    One pass     Change")
    for key, t in sums.items():
        before, after = t["native"], t["batch"]
        if abs(t["records"] - 2 * len(paths)) > 1e-6:
            raise ValueError(f"Inconsistent field {key}")
        change = f"{(after / before - 1):+.1%}" if before else "n/a"
        print(f"{key:38s} {before:12.3f} {after:11.3f} {change:>10s}")


if __name__ == "__main__":
    paths = [Path(p) for p in sys.argv[1:]] or [DATA / "Notify.json", DATA / "HabitTracker.json"]
    compare(paths)
