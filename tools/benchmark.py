#!/usr/bin/env python3
"""Measure the full capture command for a prepared simulator build, in both orders."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time


RUNNER = Path(__file__).resolve().parents[1] / "skills/appstore-localized-shots/scripts/shotkit"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def summarize(directory, elapsed):
    audit = load(directory / "audit.json")
    log = directory / "events.jsonl"
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    frames = [row["event"]["file"] for row in rows if "file" in row.get("event", {})]
    launches = sum("launch" in row for row in rows)
    expected = {f"{s}--{c}.png" for s in audit["scenes"] for c in audit["languages"]}
    if (set(frames) != expected or len(frames) != len(expected)
            or launches != len(audit["launches"]) or audit["source"]["changedAddedRemoved"]):
        raise ValueError("Incomplete run or changed input")
    result = {
        "mode": directory.name,
        "launches": launches,
        "transitions": sum(row.get("op") == "next" for row in rows),
        "scenes": audit["scenes"],
        "languages": audit["languages"],
        "frames": len(frames),
        "source_files": audit["source"]["files"],
        "source_changes": 0,
        "command_seconds": round(elapsed, 3) if elapsed is not None else None,
    }
    # The CLI appends the first row after simctl launch and the last after the last PNG.
    # Read only on the original filesystem. File copies may have a different birth time.
    stat = log.stat()
    if hasattr(stat, "st_birthtime"):
        result["ledger_seconds"] = round(stat.st_mtime - stat.st_birthtime, 3)
    return result


def run(work, output, udid, display, first):
    source = Path(load(work / "plan.json")["source"]).resolve()
    if output == source or source in output.parents:
        raise ValueError("Use an output directory outside the source checkout")
    output.mkdir(parents=True, exist_ok=False)
    order = ["native", "batch"] if first == "native" else ["batch", "native"]
    results = []
    for i, modes in enumerate((order, order[::-1]), 1):
        pair = output / f"pair-{i}"
        pair.mkdir()
        for item in ["app.json", "plan.json", "baseline.json"]:
            shutil.copyfile(work / item, pair / item)
        for mode in modes:
            command = [sys.executable, str(RUNNER), "capture", str(pair), "--udid", udid]
            if display is not None:
                command += ["--display", str(display)]
            if mode == "native":
                command += ["--native"]
            print(f"Pair {i}, {mode}", flush=True)
            before = time.monotonic()
            subprocess.run(command, check=True)
            elapsed = time.monotonic() - before
            row = summarize(pair / mode, elapsed)
            row["pair"] = i
            print(json.dumps(row), flush=True)
            results.append(row)
            (output / "measurements.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="Existing shotkit build work directory")
    parser.add_argument("output", type=Path, help="Fresh directory for both pairs")
    parser.add_argument("--udid", required=True)
    parser.add_argument("--display", type=int)
    parser.add_argument("--first", choices=["native", "batch"], default="native")
    args = parser.parse_args()
    run(args.work.resolve(), args.output.resolve(), args.udid, args.display, args.first)
