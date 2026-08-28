"""Deterministic helpers for the island runtime artifact bundle.

This module deliberately depends only on the Python standard library so the same
validation code runs in Blender's Python, macOS system Python, Windows build
agents, and Unreal import preflight scripts.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_VERSION = 1
NON_BIT_EXACT_DERIVED_SOURCES = {"blender/Island_Master.blend"}

# Source inputs which define the approved base runtime world. Camera-only render
# scripts and T3 assets are intentionally absent.
SOURCE_FILES = (
    "scripts/00_bootstrap.py",
    "scripts/03_macro_blockout.py",
    "scripts/07_materials.py",
    "scripts/08_vegetation.py",
    "scripts/10_unreal_export.py",
    "scripts/12_lighting.py",
    "scripts/15_quality.py",
    "scripts/16_shoreline.py",
    "scripts/17_lagoon_props.py",
    "scripts/40_runtime_export.sh",
    "scripts/41_runtime_views.py",
    "scripts/42_runtime_contact_sheet.py",
    "scripts/runtime_bundle.py",
    "scripts/validate_runtime_bundle.py",
    "scripts/lib/blender_common.py",
    "scripts/lib/foliage.py",
    "scripts/lib/island_field.py",
    "scripts/lib/noise.py",
    "scripts/lib/params.py",
    "scripts/lib/rebuild.py",
    "scripts/lib/scatter.py",
    "scripts/lib/seabed.py",
    "scripts/lib/sectors.py",
    "scripts/lib/water.py",
    "scripts/lib/runtime_bundle.py",
    "schemas/runtime_manifest.schema.json",
    "blender/Island_Master.blend",
    "blender/export/island_final.npz",
    "blender/export/seabed_final.npz",
    "blender/export/meta_final.json",
    "exports/textures/material_spec.json",
    "assets/Seaplane_S21.blend",
    "assets/source/Seaplane_Source.glb",
)

REQUIRED_TOP_LEVEL = {
    "schema_version": int,
    "build_id": str,
    "git_commit": str,
    "dirty_worktree": bool,
    "seed": int,
    "blender_version": str,
    "python_version": str,
    "units": str,
    "up_axis": str,
    "island_entrance_direction": str,
    "sea_level_m": (int, float),
    "bounds_m": list,
    "render_sector_count": int,
    "render_triangle_count": int,
    "collision_triangle_count": int,
    "foliage_counts": dict,
    "prop_counts": dict,
    "source_hashes": dict,
    "artifact_hashes": dict,
    "camera_specific_content": bool,
    "contact_sheet": str,
    "render_sectors": dict,
    "collision": list,
    "placements": dict,
}


class BundleValidationError(RuntimeError):
    """Raised when an artifact bundle violates the frozen runtime contract."""


def sha256_file(path: os.PathLike[str] | str, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True) + "\n").encode("utf-8")


def write_json(path: os.PathLike[str] | str, value: Any) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(canonical_json_bytes(value))


def read_json(path: os.PathLike[str] | str) -> Any:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def repo_relative(path: os.PathLike[str] | str, root: Path = ROOT) -> str:
    return Path(path).resolve().relative_to(root.resolve()).as_posix()


def git_value(args: list[str], root: Path = ROOT, default: str = "unknown") -> str:
    try:
        return subprocess.check_output(
            ["git", *args], cwd=root, stderr=subprocess.DEVNULL, text=True
        ).strip() or default
    except (OSError, subprocess.CalledProcessError):
        return default


def git_state(root: Path = ROOT) -> tuple[str, bool]:
    commit = git_value(["rev-parse", "HEAD"], root)
    dirty = git_value(["status", "--porcelain"], root, default="") != ""
    return commit, dirty


def source_hashes(root: Path = ROOT, require_all: bool = True) -> dict[str, str]:
    result: dict[str, str] = {}
    missing: list[str] = []
    for relative in SOURCE_FILES:
        path = root / relative
        if path.is_file():
            result[relative] = sha256_file(path)
        else:
            missing.append(relative)
    if require_all and missing:
        raise BundleValidationError("missing authoritative source files: " + ", ".join(missing))
    return dict(sorted(result.items()))


def deterministic_build_id(quality: str, query_ratio: float,
                           vehicle_ratio: float, root: Path = ROOT) -> str:
    hashes = source_hashes(root)
    # Island_Master.blend is a generated assembly and Blender updates internal
    # save metadata on every equivalent rebuild. It remains fingerprinted in the
    # final manifest, but canonical deterministic inputs—not that container—own
    # the content-derived directory ID.
    hashes.pop("blender/Island_Master.blend", None)
    payload = {
        "schema_version": SCHEMA_VERSION,
        "quality": quality,
        "query_ratio": round(float(query_ratio), 8),
        "vehicle_ratio": round(float(vehicle_ratio), 8),
        "sources": hashes,
    }
    return "island-" + hashlib.sha256(canonical_json_bytes(payload)).hexdigest()[:16]


def count_csv_rows(path: os.PathLike[str] | str) -> int:
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise BundleValidationError(f"empty placement CSV: {path}") from exc
        expected = ["x", "y", "z", "yaw_deg", "tilt_deg", "tilt_dir_deg", "scale"]
        if header != expected:
            raise BundleValidationError(
                f"unexpected placement columns in {path}: {header!r}; expected {expected!r}")
        count = 0
        for line_number, row in enumerate(reader, start=2):
            if len(row) != len(expected):
                raise BundleValidationError(f"{path}:{line_number}: expected 7 values")
            try:
                values = [float(item) for item in row]
            except ValueError as exc:
                raise BundleValidationError(f"{path}:{line_number}: non-numeric value") from exc
            if not all(abs(value) < float("inf") for value in values):
                raise BundleValidationError(f"{path}:{line_number}: non-finite value")
            if values[-1] <= 0.0:
                raise BundleValidationError(f"{path}:{line_number}: scale must be positive")
            count += 1
    return count


def copy_file(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise BundleValidationError(f"required artifact input does not exist: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def _copy_placements(bundle: Path, exports_dir: Path) -> tuple[dict[str, Any], dict[str, int]]:
    source_manifest = read_json(exports_dir / "foliage" / "manifest.json")
    if not isinstance(source_manifest, dict) or not source_manifest:
        raise BundleValidationError("placement manifest is empty")

    declared_csvs = {str(value["csv"]).split("/")[-1] for value in source_manifest.values()}
    actual_csvs = {path.name for path in (exports_dir / "foliage").glob("*.csv")}
    if actual_csvs != declared_csvs:
        raise BundleValidationError(
            "placement directory/manifest disagreement; extra="
            f"{sorted(actual_csvs - declared_csvs)}, missing={sorted(declared_csvs - actual_csvs)}")

    placements: dict[str, Any] = {}
    counts: dict[str, int] = {}
    for name, record in sorted(source_manifest.items()):
        source = exports_dir / "foliage" / Path(record["csv"]).name
        measured = count_csv_rows(source)
        declared = int(record["count"])
        if measured != declared:
            raise BundleValidationError(
                f"placement count mismatch for {name}: manifest={declared}, csv={measured}")
        relative = Path("foliage") / source.name
        copy_file(source, bundle / relative)
        placements[name] = {
            **record,
            "csv": relative.as_posix(),
            "count": measured,
            "sha256": sha256_file(bundle / relative),
        }
        counts[name] = measured
    return placements, counts


def _copy_materials(bundle: Path, exports_dir: Path) -> list[str]:
    copied: list[str] = []
    texture_dir = exports_dir / "textures"
    required = [texture_dir / "material_spec.json", *sorted(texture_dir.glob("*.png"))]
    for source in required:
        relative = Path("materials") / source.name
        copy_file(source, bundle / relative)
        copied.append(relative.as_posix())
    return copied


def artifact_hashes(bundle: Path) -> dict[str, str]:
    excluded = {"manifest.json", "manifest.partial.json", "SHA256SUMS"}
    result = {
        path.relative_to(bundle).as_posix(): sha256_file(path)
        for path in bundle.rglob("*")
        if path.is_file() and path.name not in excluded
    }
    return dict(sorted(result.items()))


def finalize_bundle(bundle: Path, exports_dir: Path = ROOT / "exports",
                    root: Path = ROOT) -> dict[str, Any]:
    partial_path = bundle / "manifest.partial.json"
    final_path = bundle / "manifest.json"
    source_manifest_path = partial_path if partial_path.is_file() else final_path
    if not source_manifest_path.is_file():
        raise BundleValidationError(f"missing Blender export manifest: {partial_path}")
    manifest = read_json(source_manifest_path)

    placements, placement_counts = _copy_placements(bundle, exports_dir)
    _copy_materials(bundle, exports_dir)
    manifest["placements"] = placements
    contact_sheet = bundle / f"runtime_single_world_{manifest['build_id']}.png"
    if not contact_sheet.is_file():
        raise BundleValidationError(f"missing single-world contact sheet: {contact_sheet}")
    metadata = read_json(bundle / "contact_sheet" / "render_metadata.json")
    if metadata.get("build_id") != manifest["build_id"]:
        raise BundleValidationError("contact-sheet metadata build ID mismatch")
    if any(metadata.get(key) is not expected for key, expected in {
        "camera_specific_geometry": False,
        "camera_specific_visibility": False,
        "camera_specific_materials": False,
        "view_independent_grade": True,
    }.items()):
        raise BundleValidationError("contact-sheet render used a camera-specific world state")
    manifest["contact_sheet"] = contact_sheet.name
    manifest["foliage_counts"] = {
        name: count for name, count in placement_counts.items()
        if placements[name].get("placement_kind") == "foliage"
    }
    manifest["shoreline_counts"] = {
        name: count for name, count in placement_counts.items()
        if placements[name].get("placement_kind") == "shoreline"
    }
    manifest["source_hashes"] = source_hashes(root)
    manifest["reproducibility"] = {
        "deterministic_build_id_excludes": sorted(NON_BIT_EXACT_DERIVED_SOURCES),
        "reason": (
            "Blender rewrites container/save metadata during equivalent assembly; "
            "canonical scripts, NPZ geometry, counts, bounds, and manifest contracts "
            "are deterministic, while this generated .blend hash is build-record only."
        ),
        "bit_exact_artifact_hashes_apply_to_this_frozen_bundle": True,
    }
    commit, dirty = git_state(root)
    manifest["git_commit"] = commit
    manifest["dirty_worktree"] = dirty
    manifest["host"] = {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python_executable": sys.executable,
    }
    if partial_path.is_file():
        partial_path.unlink()
    manifest["artifact_hashes"] = artifact_hashes(bundle)
    write_json(final_path, manifest)

    sums = {
        path.relative_to(bundle).as_posix(): sha256_file(path)
        for path in bundle.rglob("*")
        if path.is_file() and path.name not in {"manifest.partial.json", "SHA256SUMS"}
    }
    lines = [f"{digest}  {relative}" for relative, digest in sorted(sums.items())]
    (bundle / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _finite_vec(value: Any, length: int) -> bool:
    return (isinstance(value, list) and len(value) == length
            and all(_is_number(item) and abs(float(item)) < float("inf") for item in value))


def validate_manifest_shape(manifest: dict[str, Any]) -> list[str]:
    """Self-contained validation mirroring runtime_manifest.schema.json.

    The repository also ships the formal JSON Schema, but this validator remains
    usable on clean Windows machines without installing the jsonschema package.
    """
    errors: list[str] = []
    for key, expected_type in REQUIRED_TOP_LEVEL.items():
        if key not in manifest:
            errors.append(f"missing required property: {key}")
        elif not isinstance(manifest[key], expected_type):
            errors.append(f"{key}: expected {expected_type}, got {type(manifest[key]).__name__}")
    if errors:
        return errors
    if manifest["schema_version"] != SCHEMA_VERSION:
        errors.append(f"unsupported schema_version: {manifest['schema_version']}")
    if manifest["units"] != "metres":
        errors.append("units must be metres")
    if manifest["up_axis"] != "Z":
        errors.append("up_axis must be Z")
    if manifest["island_entrance_direction"] != "-Y":
        errors.append("island_entrance_direction must be -Y")
    if float(manifest["sea_level_m"]) != 0.0:
        errors.append("sea_level_m must be exactly 0.0")
    bounds = manifest["bounds_m"]
    if not (isinstance(bounds, list) and len(bounds) == 2
            and _finite_vec(bounds[0], 3) and _finite_vec(bounds[1], 3)):
        errors.append("bounds_m must contain two finite XYZ vectors")
    if manifest["camera_specific_content"] is not False:
        errors.append("camera_specific_content must be false")
    if manifest["render_sector_count"] != len(manifest["render_sectors"]):
        errors.append("render_sector_count disagrees with render_sectors")
    render_tris = sum(int(record.get("triangles", -1))
                      for record in manifest["render_sectors"].values())
    if render_tris != manifest["render_triangle_count"]:
        errors.append("render_triangle_count disagrees with sector sum")
    collision_names: set[str] = set()
    collision_tris = 0
    for index, record in enumerate(manifest["collision"]):
        if not isinstance(record, dict):
            errors.append(f"collision[{index}] must be an object")
            continue
        name = record.get("object", "")
        layer = record.get("collision_layer")
        expected_prefix = "COLQ_" if layer == "TraversalQuery" else "COLV_" if layer == "AircraftSafety" else ""
        if not expected_prefix:
            errors.append(f"collision {name}: invalid collision_layer {layer!r}")
        elif not name.startswith(expected_prefix):
            errors.append(f"collision {name}: expected prefix {expected_prefix}")
        if name.startswith("COL_") or name.startswith("UCX_"):
            errors.append(f"collision {name}: legacy ambiguous prefix is forbidden")
        if name in collision_names:
            errors.append(f"duplicate collision object: {name}")
        collision_names.add(name)
        collision_tris += int(record.get("triangles", 0))
        if not (isinstance(record.get("bounds_m"), list)
                and len(record["bounds_m"]) == 2):
            errors.append(f"collision {name}: missing bounds_m")
    if collision_tris != manifest["collision_triangle_count"]:
        errors.append("collision_triangle_count disagrees with collision sum")
    for name, record in manifest["placements"].items():
        if int(record.get("count", -1)) < 0 or not record.get("csv"):
            errors.append(f"placement {name}: invalid count/csv")
        if not record.get("source_prefix"):
            errors.append(f"placement {name}: missing source_prefix")
    return errors


def verify_bundle(bundle: Path, root: Path = ROOT) -> dict[str, Any]:
    manifest_path = bundle / "manifest.json"
    if not manifest_path.is_file():
        raise BundleValidationError(f"missing manifest: {manifest_path}")
    manifest = read_json(manifest_path)
    errors = validate_manifest_shape(manifest)
    if manifest.get("build_id") != bundle.name:
        errors.append("build_id does not match artifact directory name")

    # Run the formal Draft 2020-12 schema when the optional package is present;
    # the self-contained shape validator above always runs and enforces the same
    # runtime-critical invariants on clean machines without third-party modules.
    try:
        import jsonschema  # type: ignore
        schema = read_json(root / "schemas" / "runtime_manifest.schema.json")
        jsonschema.Draft202012Validator(schema).validate(manifest)
    except ImportError:
        pass
    except Exception as exc:
        errors.append(f"formal JSON Schema validation failed: {exc}")

    for relative, expected in manifest.get("artifact_hashes", {}).items():
        path = bundle / relative
        if not path.is_file():
            errors.append(f"missing artifact: {relative}")
        elif sha256_file(path) != expected:
            errors.append(f"artifact hash mismatch: {relative}")
    for relative, expected in manifest.get("source_hashes", {}).items():
        path = root / relative
        if not path.is_file():
            errors.append(f"missing source: {relative}")
        elif (relative not in NON_BIT_EXACT_DERIVED_SOURCES
              and sha256_file(path) != expected):
            errors.append(f"source hash mismatch: {relative}")
    for name, record in manifest.get("placements", {}).items():
        path = bundle / record["csv"]
        if path.is_file():
            measured = count_csv_rows(path)
            if measured != int(record["count"]):
                errors.append(f"placement count mismatch: {name}")
        else:
            errors.append(f"missing placement CSV: {record['csv']}")

    required_artifacts = {
        manifest.get("geometry", {}).get("fbx"),
        manifest.get("geometry", {}).get("usd"),
        manifest.get("foliage_sources", {}).get("file"),
        manifest.get("props", {}).get("file"),
        "quality_report.json",
        "QUALITY_REPORT.md",
        "materials/material_spec.json",
        manifest.get("contact_sheet"),
    }
    for relative in sorted(item for item in required_artifacts if item):
        if not (bundle / relative).is_file():
            errors.append(f"missing required output: {relative}")

    quality_path = bundle / "quality_report.json"
    if quality_path.is_file():
        quality = read_json(quality_path)
        if quality.get("build_id") != manifest.get("build_id"):
            errors.append("quality report build_id disagrees with manifest")
        totals = quality.get("totals", {})
        for key in ("loose", "zero_area", "missing_uv", "missing_lightmap_uv", "non_identity"):
            if int(totals.get(key, -1)) != 0:
                errors.append(f"quality gate {key} is not zero: {totals.get(key)}")
        if not quality.get("scene", {}).get("winding_outward", False):
            errors.append("quality gate reports inward/unknown island winding")
        scene = quality.get("scene", {})
        for role in ("render", "vehicle"):
            clearance = scene.get(f"arch_clearance_{role}", {})
            height = clearance.get("centre_clear_height_m")
            span = clearance.get("clear_spans_m", {}).get("z_3_m")
            if height is None or float(height) < 15.5:
                errors.append(f"{role} arch centre clearance is below 15.5 m")
            if span is None or float(span) < 14.0:
                errors.append(f"{role} arch span at Z=3 m is below 14.0 m")

    proxies = manifest.get("scale_proxies_m", {})
    expected_proxies = {"unit_cube": 1.0, "player_height": 1.8, "seaplane_wingspan": 11.5}
    for key, expected in expected_proxies.items():
        if abs(float(proxies.get(key, -999.0)) - expected) > 1e-6:
            errors.append(f"scale proxy {key} is not {expected} m")

    # The final manifest's measured bounds must match the authoritative NPZs to
    # one centimetre. NumPy is already a geometry-pipeline prerequisite.
    try:
        import numpy as np  # type: ignore
        for stem, field in (("island", "island_bounds_m"), ("seabed", "seabed_bounds_m")):
            with np.load(root / "blender" / "export" / f"{stem}_final.npz") as data:
                vertices = data["verts"]
                measured = np.asarray([vertices.min(axis=0), vertices.max(axis=0)])
            declared = np.asarray(manifest.get(field, []), dtype=float)
            if declared.shape != (2, 3) or np.max(np.abs(declared - measured)) > 0.01:
                errors.append(f"{field} disagrees with final NPZ by more than 1 cm")
    except ImportError:
        errors.append("NumPy is required for authoritative NPZ bounds validation")
    except Exception as exc:
        errors.append(f"failed to validate final NPZ bounds: {exc}")
    if errors:
        raise BundleValidationError("runtime bundle validation failed:\n- " + "\n- ".join(errors))
    return manifest


def iter_files(paths: Iterable[Path]) -> Iterable[Path]:
    for path in paths:
        if path.is_file():
            yield path
