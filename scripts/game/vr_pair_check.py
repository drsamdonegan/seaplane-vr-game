"""Strict pixel analyzer for GAME-RUNBOOK G-VR-0.

Usage: python vr_pair_check.py <screenshot.png> <out.json>

The final screenshot must be exactly 2000x1020, with two 1000x1020 eye views.
Both eyes must have raw mean luma > 10 and their raw mean absolute luma
difference must be > 2. The PowerShell harness wraps this child result with
launch, log, build, source, and freshness provenance.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np
from PIL import Image


EXPECTED_WIDTH = 2000
EXPECTED_HEIGHT = 1020
EXPECTED_HALF_WIDTH = 1000
MIN_MEAN_LUMA = 10.0
MIN_MEAN_ABS_DIFF = 2.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: vr_pair_check.py <screenshot.png> <out.json>", file=sys.stderr)
        return 2

    # Keep the launcher's exact logical path in evidence. Path.resolve() would rewrite the
    # workspace junction to its offload target even though both names identify the same file.
    source = Path(sys.argv[1]).absolute()
    output = Path(sys.argv[2]).absolute()
    result: dict[str, Any] = {
        "schema_version": 2,
        "result": "FAIL",
        "ok": False,
        "source": str(source),
        "thresholds": {
            "width": EXPECTED_WIDTH,
            "height": EXPECTED_HEIGHT,
            "half_width": EXPECTED_HALF_WIDTH,
            "mean_luma_strictly_greater_than": MIN_MEAN_LUMA,
            "mean_abs_diff_strictly_greater_than": MIN_MEAN_ABS_DIFF,
        },
    }

    try:
        image = np.asarray(Image.open(source).convert("RGB"), dtype=np.float32)
        height, width, channels = image.shape
        even_width = width % 2 == 0
        half_width = width // 2
        left = image[:, :half_width]
        right = image[:, half_width:]
        comparable = even_width and left.shape == right.shape

        def luma(pixels: np.ndarray) -> np.ndarray:
            return 0.2126 * pixels[..., 0] + 0.7152 * pixels[..., 1] + 0.0722 * pixels[..., 2]

        left_luma = luma(left)
        right_luma = luma(right)
        left_mean = float(left_luma.mean()) if left_luma.size else 0.0
        right_mean = float(right_luma.mean()) if right_luma.size else 0.0
        mean_abs_diff = (
            float(np.abs(left_luma - right_luma).mean())
            if comparable and left_luma.size
            else 0.0
        )
        checks = {
            "decode_rgb": channels == 3,
            "exact_2000x1020": width == EXPECTED_WIDTH and height == EXPECTED_HEIGHT,
            "even_width": even_width,
            "exact_1000x1020_halves": (
                comparable
                and left.shape[:2] == (EXPECTED_HEIGHT, EXPECTED_HALF_WIDTH)
                and right.shape[:2] == (EXPECTED_HEIGHT, EXPECTED_HALF_WIDTH)
            ),
            "left_mean_luma_gt_10": left_mean > MIN_MEAN_LUMA,
            "right_mean_luma_gt_10": right_mean > MIN_MEAN_LUMA,
            "mean_abs_diff_gt_2": mean_abs_diff > MIN_MEAN_ABS_DIFF,
        }
        ok = all(checks.values())
        result.update(
            {
                "result": "PASS" if ok else "FAIL",
                "ok": ok,
                "image": {
                    "sha256": sha256(source),
                    "bytes": source.stat().st_size,
                    "size": [width, height],
                    "half_size": [half_width, height],
                },
                "metrics_raw": {
                    "left_mean_luma": left_mean,
                    "right_mean_luma": right_mean,
                    "mean_abs_diff": mean_abs_diff,
                },
                "metrics_display": {
                    "left_mean_luma": round(left_mean, 3),
                    "right_mean_luma": round(right_mean, 3),
                    "mean_abs_diff": round(mean_abs_diff, 3),
                },
                "checks": checks,
            }
        )
    except Exception as exc:  # The evidence must survive decode and I/O failures.
        result["error"] = f"{type(exc).__name__}: {exc}"

    write_json(output, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
