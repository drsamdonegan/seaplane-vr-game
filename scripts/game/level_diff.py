"""Compare two normalized P0.B2 world-build reports.

Unreal package bytes and process metadata are deliberately excluded.  The idempotence contract
is semantic: the same canonical actor labels/classes/transforms/meshes, HISM batches and counts.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import sys


def load(path: str) -> dict:
    with open(path, encoding="utf-8-sig") as handle:
        payload = json.load(handle)
    if payload.get("result") != "PASS" or payload.get("phase") != "build" or not payload.get("ok"):
        raise ValueError("not a passing build report: %s" % path)
    return payload


def retired_row(row: dict) -> dict:
    return {
        key: row.get(key)
        for key in (
            "label", "class", "mesh", "reason", "action", "transform",
            "visible", "render_in_main_pass", "cast_shadow", "collision_enabled",
        )
    }


def canonical(payload: dict) -> dict:
    imports = payload["imports"]
    return {
        "schema_version": payload["schema_version"],
        "bundle": payload["bundle"],
        "coordinate_conversion": payload["coordinate_conversion"],
        "map": {
            "package": payload["map"]["package"],
            "world_to_metres": payload["map"]["world_to_metres"],
        },
        "imports": {
            key: imports[key]
            for key in (
                "sectors_root", "props_root", "foliage_root", "render_sector_count",
                "collision_count", "prop_render_count", "foliage_source_count",
                "render_sector_bounds",
            )
        },
        "foliage_policy": payload["foliage_policy"],
        "counts_by_tag": payload["counts_by_tag"],
        "actors": sorted(payload["actors"], key=lambda row: row["id"]),
        "hism_batches": sorted(payload["hism_batches"], key=lambda row: row["id"]),
        "retired_untagged": sorted(
            (retired_row(row) for row in payload.get("retired_untagged", [])),
            key=lambda row: (row.get("label") or "", row.get("mesh") or "")),
        "sea": payload["sea"],
        "verification": payload["verification"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("first")
    parser.add_argument("second")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    first = canonical(load(args.first))
    second = canonical(load(args.second))
    first_text = json.dumps(first, indent=2, sort_keys=True).splitlines()
    second_text = json.dumps(second, indent=2, sort_keys=True).splitlines()
    same = first_text == second_text
    diff = list(difflib.unified_diff(
        first_text, second_text, fromfile=os.path.abspath(args.first),
        tofile=os.path.abspath(args.second), lineterm=""))
    payload = {
        "schema_version": 1,
        "result": "PASS" if same else "FAIL",
        "ok": same,
        "first": os.path.abspath(args.first),
        "second": os.path.abspath(args.second),
        "actor_count": len(first["actors"]),
        "hism_batch_count": len(first["hism_batches"]),
        "differences": diff[:400],
        "compared": [
            "bundle", "coordinate_conversion", "map contract", "import counts/bounds",
            "foliage policy", "tag counts", "actors", "HISM batches", "retired actors",
            "sea", "verification",
        ],
        "excluded": [
            "map binary SHA-256", "save return diagnostics", "Interchange task diagnostics",
            "process IDs", "timestamps", "log paths", "transient UObject names",
        ],
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print("WORLD_DIFF %s actors=%d hism_batches=%d differences=%d" %
          (payload["result"], payload["actor_count"], payload["hism_batch_count"], len(diff)))
    if diff:
        print("\n".join(diff[:80]))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())

