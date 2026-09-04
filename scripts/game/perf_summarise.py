"""Summarise a CSV-profiler capture into perf/latest.json.

Usage: python perf_summarise.py <capture.csv> <out.json> [--warmup 300] [--label text]

The CSV profiler's timing columns are matched by name pattern rather than hard-coded, and the
names it actually found are written into the JSON, so a rename in a future engine version shows
up as "column missing" instead of as a silently wrong number. Times are milliseconds.
"""
import csv
import json
import os
import statistics
import subprocess
import sys
import datetime

WANTED = {
    "frame":  ("frametime",),
    "game":   ("gamethreadtime",),
    "render": ("renderthreadtime",),
    "rhi":    ("rhithreadtime",),
    "gpu":    ("gputime", "gpu/total"),
}


def pct(values, p):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def git_sha(path):
    try:
        return subprocess.check_output(["git", "-C", path, "rev-parse", "--short", "HEAD"],
                                       text=True).strip()
    except Exception:
        return None


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return 2
    src, out = args[0], args[1]
    warmup = 300
    label = ""
    if "--warmup" in args:
        warmup = int(args[args.index("--warmup") + 1])
    if "--label" in args:
        label = args[args.index("--label") + 1]

    with open(src, newline="") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        print("empty csv")
        return 1
    header = [h.strip() for h in rows[0]]
    lower = [h.lower() for h in header]
    data = rows[1:]

    found = {}
    for key, pats in WANTED.items():
        idx = None
        for pat in pats:
            for i, name in enumerate(lower):
                if name == pat or name.endswith("/" + pat) or name.split("/")[-1] == pat:
                    idx = i
                    break
            if idx is not None:
                break
        found[key] = (header[idx] if idx is not None else None, idx)

    summary = {
        "source_csv": os.path.abspath(src),
        "captured_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "label": label,
        "frames_total": len(data),
        "frames_used": max(0, len(data) - warmup),
        "warmup_dropped": warmup,
        "columns_found": {k: v[0] for k, v in found.items()},
        "git": {
            "seaplane-vr-game": git_sha(os.path.join(os.path.dirname(__file__), "..", "..")),
            "Seaplanes": git_sha(os.path.join(os.path.dirname(__file__), "..", "..", "..", "Seaplanes")),
        },
        "ms": {},
    }
    for key, (name, idx) in found.items():
        if idx is None:
            summary["ms"][key] = {"missing": True}
            continue
        vals = []
        for r in data[warmup:]:
            try:
                vals.append(float(r[idx]))
            except (ValueError, IndexError):
                continue
        if not vals:
            summary["ms"][key] = {"missing": True, "note": "column present, no numeric rows"}
            continue
        summary["ms"][key] = {
            "median": round(statistics.median(vals), 3),
            "p95": round(pct(vals, 0.95), 3),
            "p99": round(pct(vals, 0.99), 3),
            "max": round(max(vals), 3),
            "n": len(vals),
        }

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(summary, fh, indent=2)
    print(json.dumps(summary["ms"], indent=1))
    print("columns:", summary["columns_found"])
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
