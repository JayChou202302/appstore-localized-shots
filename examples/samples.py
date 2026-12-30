"""Reproduce the two examples from pinned public GitHub commits."""
from pathlib import Path
import argparse
import subprocess
import zipfile

SAMPLES = {
    "notify": ("jpcasas/ntfy-app", "d0b0326d87de2c237fd7129cc089880b3dec1c72"),
    "habit": ("Breadenbilly/HabitTracker", "10900e13e53a2d5db35ae118ed6ba6c1e3c1d5bf"),
}
args = argparse.ArgumentParser(description=__doc__)
args.add_argument("sample", choices=SAMPLES)
args.add_argument("directory", type=Path)
opts = args.parse_args()
repo, sha = SAMPLES[opts.sample]
out = opts.directory.resolve()
out.mkdir(parents=True, exist_ok=False)
archive = out / "archive.zip"
subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-time", "90",
                f"https://codeload.github.com/{repo}/zip/{sha}", "-o", archive], check=True)
with zipfile.ZipFile(archive) as z:
    if z.comment.decode() != sha:
        raise ValueError("GitHub archive commit mismatch")
    z.extractall(out)
(out / (repo.split("/")[1] + "-" + sha)).rename(out / "source")
print(repo, sha, out / "source")
