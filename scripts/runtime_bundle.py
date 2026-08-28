#!/usr/bin/env python3
"""Command-line entry point for runtime bundle IDs and finalization."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
from runtime_bundle import (  # noqa: E402
    BundleValidationError,
    deterministic_build_id,
    finalize_bundle,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    build_id = sub.add_parser("build-id")
    build_id.add_argument("--quality", default="final")
    build_id.add_argument("--query-ratio", type=float, default=0.10)
    build_id.add_argument("--vehicle-ratio", type=float, default=0.015)

    finalize = sub.add_parser("finalize")
    finalize.add_argument("--artifact-dir", type=Path, required=True)
    finalize.add_argument("--exports-dir", type=Path, default=Path("exports"))

    args = parser.parse_args()
    try:
        if args.command == "build-id":
            print(deterministic_build_id(
                args.quality, args.query_ratio, args.vehicle_ratio))
        else:
            manifest = finalize_bundle(
                args.artifact_dir.resolve(), args.exports_dir.resolve())
            print("BUNDLE_FINALIZED", manifest["build_id"],
                  len(manifest["artifact_hashes"]), "hashed artifacts")
    except BundleValidationError as exc:
        print(f"RUNTIME_BUNDLE_ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
