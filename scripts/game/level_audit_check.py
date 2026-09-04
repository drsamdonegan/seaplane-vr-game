#!/usr/bin/env python3
"""Create and consume the fail-closed evidence envelope for LEVEL.audit."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Iterable


RAW_INTEGRITY_CHECKS = (
    "full_renderer_d3d11_sm5",
    "baseline_loaded_before_preload",
    "exact_project",
    "exact_map_loaded",
    "actors_present",
    "primitive_enumeration_complete",
    "render_components_present",
    "material_slots_present",
    "all_level_material_statistics_recorded",
    "preload_inventory_complete",
    "no_transient_materials",
    "nonce_present",
)
SURFACE_CHECKS = (
    "all_render_materials_resolved",
    "all_render_materials_nondefault",
    "all_used_statistics_available",
    "all_pixel_instruction_counts_positive",
    "all_sampler_counts_nonnegative",
    "all_required_surface_roles_present",
    "all_material_packages_clean",
)
FOLIAGE_CHECKS = (
    "hism_components_present",
    "hism_instances_present",
    "all_hism_meshes_resolved",
    "all_hism_components_nonempty",
    "all_hism_materials_resolved",
    "all_hism_collision_disabled",
    "all_hism_render_eligible",
    "all_hism_usage_serialized",
    "all_hism_packages_clean",
    "all_hism_lods_present",
    "all_hism_cull_values_valid",
)
FINAL_CHECKS = (
    "raw_schema_exact",
    "raw_check_inventory_exact",
    "raw_integrity_pass",
    "section_check_inventories_exact",
    "section_statuses_recomputed",
    "material_table_well_formed",
    "hism_table_well_formed",
    "inventory_counts_match",
    "full_renderer_d3d11_sm5",
    "renderer_log_confirms_d3d11_sm5",
    "engine_version_5_8",
    "process_exit_zero",
    "fresh_outputs",
    "exact_pass_marker",
    "no_log_errors",
    "content_packages_unchanged",
    "all_project_assets_resolved",
    "all_project_assets_match_snapshot",
    "harness_current",
)
STAT_FIELDS = {
    "pixel_shader_instructions",
    "vertex_shader_instructions",
    "samplers",
    "vertex_texture_samples",
    "pixel_texture_samples",
    "virtual_texture_samples",
    "uv_scalars",
    "interpolator_scalars",
}
MATERIAL_DOMAINS = {
    "MD_SURFACE",
    "MD_DEFERRED_DECAL",
    "MD_LIGHT_FUNCTION",
    "MD_VOLUME",
    "MD_POST_PROCESS",
    "MD_UI",
    "MD_VIRTUAL_TEXTURE",
}
INVENTORY_FIELDS = {
    "actors",
    "render_components",
    "material_slots",
    "render_material_slots",
    "render_material_interfaces",
    "used_material_interfaces",
    "preloaded_project_materials",
    "hism_components",
    "hism_instances",
    "hism_unique_meshes",
    "hism_shadow_casting_components",
    "hism_collision_enabled_components",
    "surface_role_counts",
    "dirty_content_packages_before",
    "dirty_content_packages_after",
}
RAW_FIELDS = {
    "schema_version", "result", "ok", "started_utc", "completed_utc", "run", "checks",
    "sections", "inventory", "materials", "hisms", "exclusions", "diagnostics",
}
RUN_FIELDS = {
    "engine_version", "project_file", "initial_world_package", "command_line", "requested_map",
    "loaded_world", "loaded_world_package", "renderer_contract", "nonce", "raw_path",
}
DIAGNOSTIC_FIELDS = {
    "preload_errors", "enumeration_errors", "unresolved_all_slots", "unresolved_render_slots",
}
ROLE_PACKAGES = {
    "rock": ("/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island",),
    "sand": ("/Game/SeaplaneVR/Environment/Materials/MI_Sand_Island",),
    "water": ("/Game/SeaplaneVR/Environment/Materials/MI_Water_Island",),
    "bark": ("/Game/SeaplaneVR/Environment/Materials/MI_Bark_Island",),
    "leaves": (
        "/Game/SeaplaneVR/Environment/Materials/MI_Leaves_Mid",
        "/Game/SeaplaneVR/Environment/Materials/MI_Needle_Card",
        "/Game/SeaplaneVR/Environment/Materials/M_Leaves_Island",
    ),
}
RED_PATTERNS = {
    "fatal": r"Fatal error:",
    "assertion": r"Assertion failed:",
    "ensure": r"Ensure condition failed",
    "python_error": r"LogPython:\s*Error",
    "traceback": r"Traceback \(most recent call last\)",
    "audit_failure": r"LEVEL_AUDIT_FAIL",
    "shader_failure": r"(?:failed to compile material|shader compilation failures)",
    "usage_autofix": r"(?:needed to set|missing) usage flag InstancedStaticMeshes",
    "mapcheck_fixup": r"(?:MapCheck:\s+Error:|MapCheck[^\r\n]*(?:applied|requires|performing) fixup)",
    "generic_log_error": r"Log[^:\r\n]+:\s*(?:Error|Fatal):",
    "generic_error": r"(?:^|\s)Error:\s",
    "unhandled_exception": r"(?:Unhandled Exception|EXCEPTION_ACCESS_VIOLATION|LowLevelFatalError|GPU Crashed)",
    "missing_asset": r"(?:Failed to load (?:map|package|asset|object|file)|Unable to load package|Can't find file|Could not find file|Missing package|Failed to find object)",
    "non_finite": r"(?:\bNaN\b|non-finite|\binfinite\b)",
    "out_of_memory": r"(?:Out of video memory|Ran out of memory|Out of memory|\bOOM\b|DXGI_ERROR_DEVICE)",
}


def is_int(value: object) -> bool:
    return type(value) is int


def is_number(value: object) -> bool:
    return type(value) in (int, float)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def artifact(path: Path) -> dict[str, Any]:
    path = path.absolute()
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "mtime_utc_ns": path.stat().st_mtime_ns,
        "sha256": sha256(path),
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def project_content_roots(content: Path) -> list[Path]:
    roots = [content.absolute()]
    plugins = content.parent / "Plugins"
    if plugins.is_dir():
        for descriptor in plugins.rglob("*.uplugin"):
            plugin_content = descriptor.parent / "Content"
            if plugin_content.is_dir():
                roots.append(plugin_content.absolute())
    return sorted(set(roots), key=lambda value: str(value).lower())


def content_files(content: Path) -> list[Path]:
    files = {
        path.absolute()
        for root in project_content_roots(content)
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in {".uasset", ".umap"}
    }
    return sorted(files, key=lambda value: str(value).lower())


def make_snapshot(content: Path, output: Path) -> int:
    files = content_files(content)
    result = {
        "schema_version": 1,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "content_root": str(content.absolute()),
        "roots": [str(root) for root in project_content_roots(content)],
        "file_count": len(files),
        "files": [artifact(path) for path in files],
    }
    write_json(output, result)
    print(f"LEVEL_AUDIT_SNAPSHOT files={len(files)} output={output}")
    return 0 if files else 1


def exact_bool_inventory(value: object, names: tuple[str, ...]) -> bool:
    return isinstance(value, dict) and set(value) == set(names) and all(type(value[name]) is bool for name in names)


def plugin_mounts(plugin_root: Path) -> dict[str, tuple[Path, Path]]:
    mounts: dict[str, tuple[Path, Path]] = {}
    if plugin_root.is_dir():
        for descriptor in plugin_root.rglob("*.uplugin"):
            root = descriptor.parent / "Content"
            if root.is_dir():
                mounts.setdefault(descriptor.stem.lower(), (root.absolute(), descriptor.absolute()))
    return mounts


def resolve_object_path(
    content: Path, engine_root: Path, mounts: dict[str, tuple[Path, Path]], object_path: str
) -> tuple[Path | None, Path | None]:
    if not object_path.startswith("/") or object_path.startswith("/Script/"):
        return None, None
    package = object_path.split(".", 1)[0]
    pieces = package.strip("/").split("/")
    if len(pieces) < 2:
        return None, None
    mount, relative = pieces[0], pieces[1:]
    if mount.lower() == "game":
        return content.joinpath(*relative).with_suffix(".uasset"), None
    if mount.lower() == "engine":
        return (engine_root / "Content").joinpath(*relative).with_suffix(".uasset"), None
    match = mounts.get(mount.lower())
    if match is None:
        return None, None
    root, descriptor = match
    return root.joinpath(*relative).with_suffix(".uasset"), descriptor


def iter_object_paths(raw: dict[str, Any]) -> Iterable[str]:
    for material in raw.get("materials", []):
        for key in ("interface", "base"):
            value = material.get(key)
            if isinstance(value, str) and value.startswith("/"):
                yield value
        for value in material.get("parents", []):
            if isinstance(value, str) and value.startswith("/"):
                yield value
        for consumer in material.get("consumers", []):
            value = consumer.get("mesh")
            if isinstance(value, str) and value.startswith("/"):
                yield value
    for hism in raw.get("hisms", []):
        value = hism.get("mesh")
        if isinstance(value, str) and value.startswith("/"):
            yield value
        for value in hism.get("materials", []):
            if isinstance(value, str) and value.startswith("/"):
                yield value


def material_schema(row: object) -> bool:
    if not isinstance(row, dict):
        return False
    required = {
        "interface", "class", "package", "base", "parents", "domain", "transient", "default_material",
        "statistics", "statistics_error", "preload", "postload", "consumers", "roles",
    }
    if set(row) != required:
        return False
    if not all(isinstance(row[name], str) and row[name] for name in ("interface", "class", "package", "base")):
        return False
    if not isinstance(row["parents"], list) or not all(isinstance(value, str) for value in row["parents"]):
        return False
    if row["domain"] not in MATERIAL_DOMAINS:
        return False
    if type(row["transient"]) is not bool or type(row["default_material"]) is not bool:
        return False
    stats = row["statistics"]
    if not (
        stats is None
        or isinstance(stats, dict) and set(stats) == STAT_FIELDS
        and all(is_int(stats[name]) and stats[name] >= 0 for name in STAT_FIELDS)
    ):
        return False
    if stats is None and not isinstance(row["statistics_error"], str):
        return False
    if stats is not None and row["statistics_error"] is not None:
        return False
    if not isinstance(row["roles"], list) or not all(isinstance(role, str) for role in row["roles"]):
        return False
    if not isinstance(row["consumers"], list) or not row["consumers"]:
        return False
    consumer_fields = {
        "kind", "actor", "actor_path", "component", "component_class", "slot", "mesh", "hism",
        "render_eligible",
    }
    for consumer in row["consumers"]:
        if not isinstance(consumer, dict):
            return False
        if set(consumer) not in (consumer_fields, consumer_fields | {"binding_kind"}):
            return False
        if not all(isinstance(consumer.get(name), str) and consumer[name] for name in ("kind", "actor", "actor_path", "component", "component_class")):
            return False
        if type(consumer.get("hism")) is not bool or type(consumer.get("render_eligible")) is not bool:
            return False
        if consumer.get("mesh") is not None and not isinstance(consumer.get("mesh"), str):
            return False
        if not (is_int(consumer.get("slot")) or isinstance(consumer.get("slot"), str)):
            return False
    for snapshot_name in ("preload", "postload"):
        snapshot = row[snapshot_name]
        if snapshot is not None and not isinstance(snapshot, dict):
            return False
        if isinstance(snapshot, dict):
            snapshot_fields = {
                "path", "class", "package", "base", "base_instanced_static_meshes",
                "effective_instanced_static_meshes", "effective_usage_source", "package_dirty",
            }
            if set(snapshot) != snapshot_fields:
                return False
            if not all(isinstance(snapshot[name], str) and snapshot[name] for name in ("path", "class", "package", "base", "effective_usage_source")):
                return False
            if type(snapshot["package_dirty"]) is not bool:
                return False
            if snapshot["base_instanced_static_meshes"] is not None and type(snapshot["base_instanced_static_meshes"]) is not bool:
                return False
            if snapshot["effective_instanced_static_meshes"] is not None and type(snapshot["effective_instanced_static_meshes"]) is not bool:
                return False
    return True


def hism_schema(row: object) -> bool:
    if not isinstance(row, dict):
        return False
    expected = {
        "actor", "actor_path", "component", "component_class", "mesh", "materials",
        "instance_count", "collision_enabled", "collision_disabled", "cull", "cast_shadow",
        "flags", "lod", "lod_error",
    }
    if set(row) != expected:
        return False
    if not all(isinstance(row.get(name), str) and row[name] for name in ("actor", "actor_path", "component", "component_class", "collision_enabled")):
        return False
    if row.get("mesh") is not None and not isinstance(row.get("mesh"), str):
        return False
    if not isinstance(row.get("materials"), list) or not all(
        value is None or isinstance(value, str) for value in row["materials"]
    ):
        return False
    if not is_int(row.get("instance_count")) or type(row.get("collision_disabled")) is not bool or type(row.get("cast_shadow")) is not bool:
        return False
    flags = row.get("flags")
    expected_flags = {"visible", "hidden_in_game", "render_in_main_pass", "owner_hidden", "owner_editor_only", "component_editor_only", "render_eligible"}
    if not isinstance(flags, dict) or set(flags) != expected_flags or not all(type(flags[name]) is bool for name in expected_flags):
        return False
    cull = row.get("cull")
    expected_cull = {"start_cm", "end_cm", "raw_start_cm", "raw_end_cm", "min_draw_distance_cm", "ld_max_draw_distance_cm", "cached_max_draw_distance_cm", "error"}
    if not isinstance(cull, dict) or set(cull) != expected_cull:
        return False
    if not all(cull[name] is None or is_int(cull[name]) for name in ("start_cm", "end_cm", "raw_start_cm", "raw_end_cm")):
        return False
    if not all(is_number(cull[name]) for name in ("min_draw_distance_cm", "ld_max_draw_distance_cm", "cached_max_draw_distance_cm")):
        return False
    if cull["error"] is not None and not isinstance(cull["error"], str):
        return False
    lod = row.get("lod")
    if not isinstance(lod, dict) or set(lod) != {"count", "lods"} or not is_int(lod["count"]) or not isinstance(lod["lods"], list):
        return False
    for level in lod["lods"]:
        if not isinstance(level, dict) or set(level) != {"lod", "vertices", "triangles", "sections"}:
            return False
        if not all(is_int(level[name]) and level[name] >= 0 for name in level):
            return False
    if row.get("lod_error") is not None and not isinstance(row.get("lod_error"), str):
        return False
    return True


def raw_schema(raw: object) -> bool:
    if not isinstance(raw, dict) or set(raw) != RAW_FIELDS:
        return False
    if not (is_int(raw.get("schema_version")) and raw["schema_version"] == 2):
        return False
    if raw.get("result") not in {"PASS", "FAIL"} or type(raw.get("ok")) is not bool:
        return False
    if not all(isinstance(raw.get(name), str) and raw[name] for name in ("started_utc", "completed_utc")):
        return False
    run = raw.get("run")
    if not isinstance(run, dict) or set(run) != RUN_FIELDS:
        return False
    if not all(isinstance(run[name], str) and run[name] for name in RUN_FIELDS):
        return False
    sections = raw.get("sections")
    if not isinstance(sections, dict) or set(sections) != {"surfaces", "foliage"}:
        return False
    for section in sections.values():
        if not isinstance(section, dict) or set(section) != {"status", "checks"}:
            return False
        if section["status"] not in {"PASS", "FAIL"}:
            return False
    diagnostics = raw.get("diagnostics")
    if not isinstance(diagnostics, dict) or set(diagnostics) != DIAGNOSTIC_FIELDS:
        return False
    if not all(isinstance(diagnostics[name], list) for name in ("preload_errors", "enumeration_errors")):
        return False
    if not all(is_int(diagnostics[name]) and diagnostics[name] >= 0 for name in ("unresolved_all_slots", "unresolved_render_slots")):
        return False
    return (
        isinstance(raw.get("inventory"), dict)
        and set(raw["inventory"]) == INVENTORY_FIELDS
        and isinstance(raw.get("materials"), list)
        and isinstance(raw.get("hisms"), list)
        and isinstance(raw.get("exclusions"), list)
        and isinstance(raw.get("checks"), dict)
    )


def role_counts(materials: list[dict[str, Any]]) -> dict[str, int]:
    result = {role: 0 for role in ROLE_PACKAGES}
    for row in materials:
        package = row["package"].lower()
        for role, packages in ROLE_PACKAGES.items():
            if package in {candidate.lower() for candidate in packages}:
                result[role] += 1
    return result


def pixel_instruction_rows_pass(materials: list[dict[str, Any]]) -> bool:
    """Representative BasePass pixel counts are meaningful only for surface materials."""
    return bool(materials) and all(
        row.get("domain") != "MD_SURFACE"
        or isinstance(row.get("statistics"), dict)
        and is_int(row["statistics"].get("pixel_shader_instructions"))
        and row["statistics"]["pixel_shader_instructions"] > 0
        for row in materials
    )


def recompute_claims(raw: dict[str, Any], nonce: str, project: Path) -> tuple[dict[str, bool], dict[str, bool], dict[str, bool], bool]:
    materials = raw.get("materials", [])
    hisms = raw.get("hisms", [])
    inventory = raw.get("inventory", {})
    diagnostics = raw.get("diagnostics", {})
    run = raw.get("run", {})
    command = str(run.get("command_line", "")).lower()
    material_map = {row["interface"]: row for row in materials if isinstance(row, dict) and isinstance(row.get("interface"), str)}
    render_materials = [row for row in materials if any(consumer.get("render_eligible") is True for consumer in row.get("consumers", []))]
    roles = role_counts(render_materials) if all(material_schema(row) for row in render_materials) else {role: 0 for role in ROLE_PACKAGES}

    raw_claims = {
        "full_renderer_d3d11_sm5": "-d3d11" in command and "-sm5" in command and "-nullrhi" not in command and "-run=pythonscript" not in command,
        "baseline_loaded_before_preload": run.get("initial_world_package") == "/Game/SeaplaneVR/Maps/L_VRTemplateBaseline",
        "exact_project": os.path.normcase(str(Path(str(run.get("project_file", ""))).absolute())) == os.path.normcase(str(project)),
        "exact_map_loaded": run.get("loaded_world_package") == "/Game/SeaplaneVR/Maps/L_Island",
        "actors_present": is_int(inventory.get("actors")) and inventory["actors"] > 0,
        "primitive_enumeration_complete": diagnostics.get("enumeration_errors") == [],
        "render_components_present": is_int(inventory.get("render_components")) and inventory["render_components"] > 0,
        "material_slots_present": is_int(inventory.get("material_slots")) and inventory["material_slots"] > 0,
        "all_level_material_statistics_recorded": diagnostics.get("unresolved_all_slots") == 0
        and bool(materials) and all(isinstance(row.get("statistics"), dict) for row in materials),
        "preload_inventory_complete": is_int(inventory.get("preloaded_project_materials"))
        and inventory["preloaded_project_materials"] > 0 and diagnostics.get("preload_errors") == [],
        "no_transient_materials": bool(materials) and all(row.get("transient") is False for row in materials),
        "nonce_present": run.get("nonce") == nonce and Path(str(run.get("raw_path", ""))).is_absolute(),
    }
    surface_claims = {
        "all_render_materials_resolved": diagnostics.get("unresolved_render_slots") == 0,
        "all_render_materials_nondefault": bool(render_materials) and all(row.get("default_material") is False for row in render_materials),
        "all_used_statistics_available": bool(render_materials) and all(isinstance(row.get("statistics"), dict) for row in render_materials),
        "all_pixel_instruction_counts_positive": pixel_instruction_rows_pass(render_materials),
        "all_sampler_counts_nonnegative": bool(render_materials) and all(
            isinstance(row.get("statistics"), dict)
            and is_int(row["statistics"].get("samplers")) and row["statistics"]["samplers"] >= 0
            for row in render_materials
        ),
        "all_required_surface_roles_present": all(roles[role] > 0 for role in ROLE_PACKAGES),
        "all_material_packages_clean": bool(render_materials) and all(
            row["interface"].startswith("/Engine/")
            or isinstance(row.get("preload"), dict) and row["preload"].get("package_dirty") is False
            and isinstance(row.get("postload"), dict) and row["postload"].get("package_dirty") is False
            for row in render_materials
        ),
    }
    hism_material_paths = sorted({path for row in hisms for path in row.get("materials", []) if isinstance(path, str)})
    foliage_claims = {
        "hism_components_present": bool(hisms),
        "hism_instances_present": bool(hisms) and all(is_int(row.get("instance_count")) for row in hisms)
        and sum(row["instance_count"] for row in hisms) > 0,
        "all_hism_meshes_resolved": bool(hisms) and all(isinstance(row.get("mesh"), str) and row["mesh"] for row in hisms),
        "all_hism_components_nonempty": bool(hisms) and all(is_int(row.get("instance_count")) and row["instance_count"] > 0 for row in hisms),
        "all_hism_materials_resolved": bool(hisms) and all(
            isinstance(row.get("materials"), list) and bool(row["materials"])
            and all(isinstance(path, str) and path for path in row["materials"]) for row in hisms
        ),
        "all_hism_collision_disabled": bool(hisms) and all(row.get("collision_disabled") is True for row in hisms),
        "all_hism_render_eligible": bool(hisms) and all(row.get("flags", {}).get("render_eligible") is True for row in hisms),
        "all_hism_usage_serialized": bool(hism_material_paths) and all(
            path in material_map
            and isinstance(material_map[path].get("preload"), dict)
            and material_map[path]["preload"].get("effective_instanced_static_meshes") is True
            and isinstance(material_map[path].get("postload"), dict)
            and material_map[path]["postload"].get("effective_instanced_static_meshes") is True
            for path in hism_material_paths
        ),
        "all_hism_packages_clean": bool(hism_material_paths) and all(
            path in material_map
            and isinstance(material_map[path].get("preload"), dict)
            and material_map[path]["preload"].get("package_dirty") is False
            and isinstance(material_map[path].get("postload"), dict)
            and material_map[path]["postload"].get("package_dirty") is False
            for path in hism_material_paths
        ),
        "all_hism_lods_present": bool(hisms) and all(
            isinstance(row.get("lod"), dict) and is_int(row["lod"].get("count")) and row["lod"]["count"] >= 1
            and isinstance(row["lod"].get("lods"), list) and len(row["lod"]["lods"]) == row["lod"]["count"]
            and row.get("lod_error") is None for row in hisms
        ),
        "all_hism_cull_values_valid": bool(hisms) and all(
            isinstance(row.get("cull"), dict) and row["cull"].get("error") is None
            and is_int(row["cull"].get("start_cm")) and is_int(row["cull"].get("end_cm"))
            and row["cull"]["start_cm"] >= 0
            and (row["cull"]["end_cm"] == 0 or row["cull"]["end_cm"] >= row["cull"]["start_cm"])
            and row["cull"].get("raw_start_cm") == row["cull"]["start_cm"]
            and row["cull"].get("raw_end_cm") == row["cull"]["end_cm"] for row in hisms
        ),
    }

    counts_ok = isinstance(inventory, dict) and set(inventory) == INVENTORY_FIELDS
    if counts_ok and all(material_schema(row) for row in materials) and all(hism_schema(row) for row in hisms):
        slot_consumers = [consumer for row in materials for consumer in row["consumers"] if consumer["kind"] == "slot"]
        render_slots = [consumer for consumer in slot_consumers if consumer["render_eligible"]]
        render_components = {consumer["component"] for consumer in render_slots}
        counts_ok = (
            is_int(inventory["actors"]) and inventory["actors"] >= len({row["actor_path"] for row in hisms})
            and inventory["render_components"] == len(render_components)
            and inventory["material_slots"] == len(slot_consumers)
            and inventory["render_material_slots"] == len(render_slots)
            and inventory["render_material_interfaces"] == len(render_materials)
            and inventory["used_material_interfaces"] == len(materials)
            and is_int(inventory["preloaded_project_materials"]) and inventory["preloaded_project_materials"] > 0
            and inventory["hism_components"] == len(hisms)
            and inventory["hism_instances"] == sum(row["instance_count"] for row in hisms)
            and inventory["hism_unique_meshes"] == len({row["mesh"] for row in hisms if row["mesh"]})
            and inventory["hism_shadow_casting_components"] == sum(1 for row in hisms if row["cast_shadow"])
            and inventory["hism_collision_enabled_components"] == sum(1 for row in hisms if not row["collision_disabled"])
            and inventory["surface_role_counts"] == roles
            and isinstance(inventory["dirty_content_packages_before"], list)
            and isinstance(inventory["dirty_content_packages_after"], list)
            and all(isinstance(value, str) for value in inventory["dirty_content_packages_before"] + inventory["dirty_content_packages_after"])
        )
    else:
        counts_ok = False
    return raw_claims, surface_claims, foliage_claims, counts_ok


def read_text(paths: list[Path]) -> str:
    return "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in paths if path.is_file())


def parse_started(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def parse_marker(primary_log: str, raw_path: Path, raw: dict[str, Any], nonce: str) -> bool:
    matches = re.findall(r"LEVEL_AUDIT_PASS\s+(\{[^\r\n]+\})", primary_log)
    if len(matches) != 1:
        return False
    try:
        marker = json.loads(matches[0])
    except json.JSONDecodeError:
        return False
    inventory = raw.get("inventory", {})
    return (
        set(marker) == {"raw", "nonce", "materials", "hism_components", "hism_instances"}
        and Path(str(marker["raw"])).absolute() == raw_path
        and marker["nonce"] == nonce
        and is_int(marker["materials"]) and marker["materials"] == inventory.get("used_material_interfaces")
        and is_int(marker["hism_components"]) and marker["hism_components"] == inventory.get("hism_components")
        and is_int(marker["hism_instances"]) and marker["hism_instances"] == inventory.get("hism_instances")
        and raw.get("run", {}).get("nonce") == nonce
        and Path(str(raw.get("run", {}).get("raw_path", ""))).absolute() == raw_path
    )


def finalize(args: argparse.Namespace) -> int:
    raw_path = Path(args.raw).absolute()
    snapshot_path = Path(args.snapshot).absolute()
    expected_hashes_path = Path(args.expected_hashes).absolute()
    content = Path(args.content).absolute()
    map_path = Path(args.map).absolute()
    baseline_path = Path(args.baseline).absolute()
    project_path = Path(args.project).absolute()
    editor_path = Path(args.editor).absolute()
    engine_root = editor_path.parents[2]
    output = Path(args.out).absolute()
    log_paths = [Path(value).absolute() for value in args.log]
    harness_paths = {
        "audit_python": Path(args.script).absolute(),
        "checker": Path(args.checker).absolute(),
        "audit_bridge_header": Path(args.audit_bridge_header).absolute(),
        "audit_bridge_source": Path(args.audit_bridge_source).absolute(),
        "test_module": Path(args.test_module).absolute(),
        "wrapper": Path(args.wrapper).absolute(),
        "gate_runner": Path(args.gate_runner).absolute(),
        "environment": Path(args.env).absolute(),
        "project": project_path,
        "editor": editor_path,
    }
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    expected_hashes = json.loads(expected_hashes_path.read_text(encoding="utf-8"))
    started = parse_started(args.started_utc)
    combined_log = read_text(log_paths)
    primary_log = read_text(log_paths[:1])
    command_line = str(raw.get("run", {}).get("command_line", ""))
    command_lower = command_line.lower()

    materials = raw.get("materials", [])
    hisms = raw.get("hisms", [])
    material_ok = isinstance(materials, list) and bool(materials) and all(material_schema(row) for row in materials)
    if material_ok:
        paths = [row["interface"] for row in materials]
        material_ok = len(paths) == len(set(paths))
    hism_ok = isinstance(hisms, list) and bool(hisms) and all(hism_schema(row) for row in hisms)
    raw_recomputed, surface_recomputed, foliage_recomputed, counts_ok = recompute_claims(raw, args.nonce, project_path)

    raw_checks = raw.get("checks")
    surface = raw.get("sections", {}).get("surfaces", {})
    foliage = raw.get("sections", {}).get("foliage", {})
    surface_checks = surface.get("checks")
    foliage_checks = foliage.get("checks")
    raw_inventory_exact = exact_bool_inventory(raw_checks, RAW_INTEGRITY_CHECKS)
    surface_inventory_exact = exact_bool_inventory(surface_checks, SURFACE_CHECKS)
    foliage_inventory_exact = exact_bool_inventory(foliage_checks, FOLIAGE_CHECKS)
    surface_status = "PASS" if all(surface_recomputed.values()) else "FAIL"
    foliage_status = "PASS" if all(foliage_recomputed.values()) else "FAIL"
    section_matches = (
        surface_inventory_exact and foliage_inventory_exact
        and surface_checks == surface_recomputed and foliage_checks == foliage_recomputed
        and surface.get("status") == surface_status and foliage.get("status") == foliage_status
    )

    snapshot_rows = {
        str(Path(row["path"]).absolute()).lower(): row
        for row in snapshot.get("files", []) if isinstance(row, dict) and isinstance(row.get("path"), str)
    }
    current_files = content_files(content)
    current_paths = {str(path).lower() for path in current_files}
    expected_roots = [str(root) for root in project_content_roots(content)]
    content_unchanged = (
        set(snapshot) == {"schema_version", "created_utc", "content_root", "roots", "file_count", "files"}
        and is_int(snapshot.get("schema_version")) and snapshot.get("schema_version") == 1
        and isinstance(snapshot.get("created_utc"), str) and bool(snapshot["created_utc"])
        and snapshot.get("content_root") == str(content)
        and snapshot.get("roots") == expected_roots
        and snapshot.get("file_count") == len(snapshot_rows) == len(current_files)
        and current_paths == set(snapshot_rows)
        and all(
            path.stat().st_size == snapshot_rows[str(path).lower()].get("bytes")
            and sha256(path) == str(snapshot_rows[str(path).lower()].get("sha256", "")).upper()
            for path in current_files
        )
    )

    referenced_paths: dict[str, Path] = {str(map_path).lower(): map_path, str(baseline_path).lower(): baseline_path}
    unresolved_objects: list[str] = []
    mounts = plugin_mounts(content.parent / "Plugins")
    mounts.update({key: value for key, value in plugin_mounts(engine_root / "Plugins").items() if key not in mounts})
    for object_name in sorted(set(iter_object_paths(raw))):
        local, descriptor = resolve_object_path(content, engine_root, mounts, object_name)
        if local is None or not local.is_file():
            unresolved_objects.append(object_name)
            continue
        referenced_paths[str(local.absolute()).lower()] = local.absolute()
        if descriptor is not None:
            referenced_paths[str(descriptor).lower()] = descriptor
    referenced_resolved = bool(referenced_paths) and not unresolved_objects and all(path.is_file() for path in referenced_paths.values())
    referenced_match = referenced_resolved and all(
        key not in snapshot_rows or sha256(path) == str(snapshot_rows[key]["sha256"]).upper()
        for key, path in referenced_paths.items()
    )

    red_matches = {
        name: sorted(set(match.group(0) for match in re.finditer(pattern, combined_log, re.IGNORECASE | re.MULTILINE)))
        for name, pattern in RED_PATTERNS.items()
    }
    red_matches = {name: values for name, values in red_matches.items() if values}
    harness_rows = {name: artifact(path) for name, path in harness_paths.items()}
    expected_rows = expected_hashes.get("files", {})
    harness_matches_prelaunch = (
        isinstance(expected_hashes, dict)
        and set(expected_hashes) == {"schema_version", "nonce", "created_utc", "files"}
        and isinstance(expected_hashes.get("created_utc"), str) and bool(expected_hashes["created_utc"])
        and is_int(expected_hashes.get("schema_version"))
        and expected_hashes.get("schema_version") == 1
        and expected_hashes.get("nonce") == args.nonce
        and isinstance(expected_rows, dict)
        and set(expected_rows) == set(harness_paths)
        and all(
            isinstance(expected_rows[name], dict)
            and os.path.normcase(str(Path(str(expected_rows[name].get("path", ""))).absolute()))
            == os.path.normcase(str(harness_paths[name]))
            and is_int(expected_rows[name].get("bytes"))
            and expected_rows[name]["bytes"] == harness_rows[name]["bytes"]
            and str(expected_rows[name].get("sha256", "")).upper() == harness_rows[name]["sha256"]
            for name in harness_paths
        )
    )

    fresh_paths = [raw_path, snapshot_path, expected_hashes_path, *log_paths]
    fresh_outputs = all(path.is_file() and path.stat().st_mtime >= started - 2.0 for path in fresh_paths)
    checks = {
        "raw_schema_exact": raw_schema(raw),
        "raw_check_inventory_exact": raw_inventory_exact,
        "raw_integrity_pass": raw_inventory_exact and raw_checks == raw_recomputed
        and all(raw_recomputed.values()) and raw.get("ok") is True and raw.get("result") == "PASS",
        "section_check_inventories_exact": surface_inventory_exact and foliage_inventory_exact,
        "section_statuses_recomputed": section_matches,
        "material_table_well_formed": material_ok,
        "hism_table_well_formed": hism_ok,
        "inventory_counts_match": counts_ok,
        "full_renderer_d3d11_sm5": raw_recomputed["full_renderer_d3d11_sm5"],
        "renderer_log_confirms_d3d11_sm5": re.search(r"LogRHI: Using (?:Forced|Default) RHI: D3D11", primary_log) is not None
        and re.search(r"LogRHI: (?:Using Forced Feature Level in Editor:|Using Highest Feature Level of D3D11:) SM5", primary_log) is not None
        and "Loading RHI module D3D11RHI" in primary_log
        and "RHI D3D11 with Feature Level SM5 is supported and will be used." in primary_log,
        "engine_version_5_8": str(raw.get("run", {}).get("engine_version", "")).startswith("5.8"),
        "process_exit_zero": int(args.exit_code) == 0,
        "fresh_outputs": fresh_outputs,
        "exact_pass_marker": parse_marker(primary_log, raw_path, raw, args.nonce),
        "no_log_errors": not red_matches,
        "content_packages_unchanged": content_unchanged,
        "all_project_assets_resolved": referenced_resolved,
        "all_project_assets_match_snapshot": referenced_match,
        "harness_current": harness_matches_prelaunch,
    }
    assert set(checks) == set(FINAL_CHECKS)
    ok = all(checks.values())

    evidence_rows = {f"log_{index}": artifact(path) for index, path in enumerate(log_paths)}
    evidence_rows.update({
        "raw": artifact(raw_path),
        "pre_snapshot": artifact(snapshot_path),
        "pre_harness": artifact(expected_hashes_path),
    })
    result = {
        "schema_version": 2,
        "composite": True,
        "result": "PASS" if ok else "FAIL",
        "ok": ok,
        "started_utc": args.started_utc,
        "completed_utc": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
        "sections": {
            "surfaces": {"status": surface_status, "checks": surface_recomputed},
            "foliage": {"status": foliage_status, "checks": foliage_recomputed},
        },
        "run": {**raw.get("run", {}), "process_exit_code": int(args.exit_code), "full_renderer": True},
        "inventory": raw.get("inventory", {}),
        "materials": materials,
        "hisms": hisms,
        "exclusions": raw.get("exclusions", []),
        "diagnostics": raw.get("diagnostics", {}),
        "evidence": evidence_rows,
        "harness": harness_rows,
        "asset_files": [artifact(path) for path in sorted(referenced_paths.values(), key=lambda value: str(value).lower()) if path.is_file()],
        "unresolved_object_paths": unresolved_objects,
        "content_snapshot": {"roots": expected_roots, "file_count": len(snapshot_rows), "unchanged": content_unchanged},
        "log_scan": {"red_matches": red_matches},
    }
    write_json(output, result)
    print(
        f"LEVEL_AUDIT_FINAL result={result['result']} surfaces={surface_status} foliage={foliage_status} "
        f"materials={len(materials)} hism={result['inventory'].get('hism_components')} output={output}"
    )
    if not ok:
        print("failed checks: " + ", ".join(name for name, value in checks.items() if not value), file=sys.stderr)
    return 0 if ok else 1


def self_test() -> int:
    def row(domain: str, pixels: int) -> dict[str, Any]:
        return {"domain": domain, "statistics": {"pixel_shader_instructions": pixels}}

    cases = (
        ([], False, "empty inventory fails closed"),
        ([row("MD_SURFACE", 0)], False, "zero-instruction surface fails"),
        ([row("MD_SURFACE", 1)], True, "positive-instruction surface passes"),
        ([row("MD_POST_PROCESS", 0)], True, "valid non-BasePass domain may report zero"),
        ([row("MD_SURFACE", 1), row("MD_LIGHT_FUNCTION", 0)], True, "mixed domains stay valid"),
    )
    for materials, expected, label in cases:
        actual = pixel_instruction_rows_pass(materials)
        if actual is not expected:
            print(f"LEVEL_AUDIT_SELF_TEST_FAIL {label}: got {actual}, expected {expected}", file=sys.stderr)
            return 1
    print(f"LEVEL_AUDIT_SELF_TEST_PASS cases={len(cases)}")
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser()
    sub = root.add_subparsers(dest="command", required=True)
    sub.add_parser("self-test")
    snapshot = sub.add_parser("snapshot")
    snapshot.add_argument("--content", required=True)
    snapshot.add_argument("--out", required=True)
    final = sub.add_parser("finalize")
    for name in ("raw", "snapshot", "expected_hashes", "content", "map", "baseline", "script", "checker", "audit_bridge_header", "audit_bridge_source", "test_module", "wrapper", "gate_runner", "env", "project", "editor", "nonce", "started_utc", "out"):
        final.add_argument("--" + name.replace("_", "-"), required=True)
    final.add_argument("--log", action="append", required=True)
    final.add_argument("--exit-code", required=True, type=int)
    return root


def main() -> int:
    args = parser().parse_args()
    if args.command == "self-test":
        return self_test()
    if args.command == "snapshot":
        return make_snapshot(Path(args.content).absolute(), Path(args.out).absolute())
    return finalize(args)


if __name__ == "__main__":
    raise SystemExit(main())
