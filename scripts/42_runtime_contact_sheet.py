#!/usr/bin/env python3
"""Assemble the six base-world validation frames into one labeled sheet."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--build-id", required=True)
    args = parser.parse_args()
    artifact = args.artifact_dir.resolve()
    metadata_path = artifact / "contact_sheet" / "render_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if metadata.get("build_id") != args.build_id:
        raise RuntimeError("contact-sheet metadata build ID mismatch")

    cell_width, cell_height, label_height = 560, 340, 34
    sheet = Image.new("RGB", (cell_width * 3, (cell_height + label_height) * 2),
                      (15, 18, 22))
    draw = ImageDraw.Draw(sheet)
    for index, camera in enumerate(metadata["cameras"]):
        source = Image.open(
            artifact / "contact_sheet" / "views" / f"{camera}.png").convert("RGB")
        frame = ImageOps.contain(source, (cell_width, cell_height))
        x = (index % 3) * cell_width + (cell_width - frame.width) // 2
        row_top = (index // 3) * (cell_height + label_height)
        y = row_top + (cell_height - frame.height) // 2
        sheet.paste(frame, (x, y))
        draw.text(((index % 3) * cell_width + 12, row_top + cell_height + 9),
                  camera, fill=(230, 235, 242))
    output = artifact / f"runtime_single_world_{args.build_id}.png"
    sheet.save(output, optimize=True)
    print("RUNTIME_CONTACT_SHEET_DONE", args.build_id, output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
