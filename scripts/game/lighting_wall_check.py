#!/usr/bin/env python3
"""Prove the P0.C1 sun by its cove-wall consequence, not only actor readback."""
import argparse
import hashlib
import json
import os

import numpy as np
from PIL import Image


ROI = {
    "left": (0.000, 0.278, 0.375, 0.667),
    "right": (0.615, 0.278, 1.000, 0.667),
}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def measure(path):
    image = np.asarray(Image.open(path).convert("RGB"))
    height, width = image.shape[:2]
    values = {}
    for name, (x0, y0, x1, y1) in ROI.items():
        crop = image[int(y0 * height):int(y1 * height), int(x0 * width):int(x1 * width)]
        luma = 0.2126 * crop[..., 0] + 0.7152 * crop[..., 1] + 0.0722 * crop[..., 2]
        values[name + "_luma"] = round(float(luma.mean()), 3)
    values["left_minus_right"] = round(values["left_luma"] - values["right_luma"], 3)
    values["left_over_right"] = round(values["left_luma"] / max(values["right_luma"], 1e-9), 5)
    values["path"] = os.path.abspath(path)
    values["sha256"] = sha256(path)
    values["size"] = [width, height]
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--flip", required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = {
        "schema_version": 1,
        "roi_fractional_xyxy": ROI,
        "baseline": measure(args.baseline),
        "candidate": measure(args.candidate),
        "flip": measure(args.flip),
        "reference": measure(args.reference),
    }
    result["gates"] = {
        "baseline_is_opposite": result["baseline"]["left_minus_right"] < 0.0,
        "reference_left_is_lit": result["reference"]["left_minus_right"] > 0.0,
        "candidate_matches_reference_side": result["candidate"]["left_minus_right"] > 0.0,
        "flip_reverses_candidate": (
            result["candidate"]["left_minus_right"]
            * result["flip"]["left_minus_right"] < 0.0),
        "all_images_usable": all(row["size"][0] >= 1000 and row["size"][1] >= 500
                                 for row in (result["baseline"], result["candidate"],
                                             result["flip"], result["reference"])),
    }
    result["ok"] = all(result["gates"].values())
    result["result"] = "PASS" if result["ok"] else "FAIL"
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    temporary = os.path.abspath(args.out) + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(temporary, os.path.abspath(args.out))
    print(json.dumps({"result": result["result"], "gates": result["gates"]}, sort_keys=True))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
