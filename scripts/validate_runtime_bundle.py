#!/usr/bin/env python3
"""Validate one frozen island runtime bundle before Unreal import."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from runtime_bundle import BundleValidationError, verify_bundle  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact_dir", type=Path)
    args = parser.parse_args()
    try:
        manifest = verify_bundle(args.artifact_dir.resolve())
    except BundleValidationError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("RUNTIME_BUNDLE_VALID", manifest["build_id"],
          manifest["render_sector_count"], "sectors",
          manifest["render_triangle_count"], "render triangles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
