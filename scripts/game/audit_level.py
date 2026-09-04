#!/usr/bin/env python3
"""Full-renderer, read-only material and HISM audit for P0.D1/P0.F1.

This file is intentionally run by UnrealEditor.exe through ``-ExecCmds=py``.
MaterialEditingLibrary shader statistics are not trustworthy under NullRHI or the
Python commandlet.  Nothing in this script saves, recompiles, or mutates an asset.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import traceback
from typing import Any

import unreal


SCHEMA_VERSION = 2
MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"
RAW_ENV = "SEAPLANE_LEVEL_AUDIT_RAW"
NONCE_ENV = "SEAPLANE_LEVEL_AUDIT_NONCE"
USAGE_INSTANCED_STATIC_MESHES_MASK = 1 << 7
STAT_FIELDS = {
    "pixel_shader_instructions": "num_pixel_shader_instructions",
    "vertex_shader_instructions": "num_vertex_shader_instructions",
    "samplers": "num_samplers",
    "vertex_texture_samples": "num_vertex_texture_samples",
    "pixel_texture_samples": "num_pixel_texture_samples",
    "virtual_texture_samples": "num_virtual_texture_samples",
    "uv_scalars": "num_uv_scalars",
    "interpolator_scalars": "num_interpolator_scalars",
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

# UMaterial::GetDefaultMaterial resolves these four configured UE 5.8 domain
# defaults (surface also backs volume/UI/virtual texture). Keep the legacy
# DefaultMaterial path in the deny-list because older assets can still refer to
# it directly even though BaseEngine.ini now selects WorldGridMaterial.
DEFAULT_MATERIAL_PATHS = {
    "/Engine/EngineMaterials/WorldGridMaterial.WorldGridMaterial",
    "/Engine/EngineMaterials/DefaultDeferredDecalMaterial.DefaultDeferredDecalMaterial",
    "/Engine/EngineMaterials/DefaultLightFunctionMaterial.DefaultLightFunctionMaterial",
    "/Engine/EngineMaterials/DefaultPostProcessMaterial.DefaultPostProcessMaterial",
    "/Engine/EngineMaterials/DefaultMaterial.DefaultMaterial",
}
DEFAULT_DEFERRED_DECAL_PATH = (
    "/Engine/EngineMaterials/DefaultDeferredDecalMaterial.DefaultDeferredDecalMaterial"
)
MATERIAL_DOMAINS = (
    "MD_SURFACE",
    "MD_DEFERRED_DECAL",
    "MD_LIGHT_FUNCTION",
    "MD_VOLUME",
    "MD_POST_PROCESS",
    "MD_UI",
    "MD_VIRTUAL_TEXTURE",
)
INTEGRITY_CHECKS = (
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


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def object_path(value: object | None) -> str | None:
    if value is None:
        return None
    try:
        return str(value.get_path_name())
    except Exception:
        return str(value)


_MISSING = object()


def prop(value: object, name: str, default: object = _MISSING) -> object:
    try:
        return value.get_editor_property(name)
    except Exception:
        if default is _MISSING:
            raise
        return default


def struct_field(value: object, *names: str) -> object:
    for name in names:
        try:
            return getattr(value, name)
        except Exception:
            pass
        try:
            return value.get_editor_property(name)
        except Exception:
            pass
    raise AttributeError("missing reflected field: " + "/".join(names))


def dirty_content_packages() -> set[str]:
    return {
        str(package.get_path_name())
        for package in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    }


def package_name(value: object) -> str:
    try:
        return str(value.get_outermost().get_path_name())
    except Exception:
        path = object_path(value) or ""
        return path.split(".", 1)[0]


def effective_instanced_usage(interface: object, seen: set[str] | None = None) -> tuple[bool | None, str]:
    """Read the serialized/effective usage bit without calling mutating CheckMaterialUsage."""
    material_usage = getattr(unreal, "MaterialUsage", None)
    if material_usage is not None:
        for enum_name in (
            "MATUSAGE_INSTANCED_STATIC_MESHES",
            "INSTANCED_STATIC_MESHES",
            "INSTANCED_STATIC_MESH",
        ):
            usage_value = getattr(material_usage, enum_name, None)
            if usage_value is not None:
                try:
                    return bool(
                        unreal.MaterialEditingLibrary.has_material_usage(interface, usage_value)
                    ), "MaterialEditingLibrary.has_material_usage"
                except Exception:
                    break

    seen = set() if seen is None else seen
    path = object_path(interface) or "<unknown>"
    if path in seen:
        return None, "parent cycle"
    seen.add(path)

    class_name = str(interface.get_class().get_name())
    if class_name == "Material":
        try:
            return bool(prop(interface, "used_with_instanced_static_meshes")), "material flag"
        except Exception as exc:
            return None, f"base flag unavailable: {exc}"

    parent = prop(interface, "parent", None)
    if parent is None:
        try:
            base = interface.get_base_material()
            return bool(prop(base, "used_with_instanced_static_meshes")), "base fallback"
        except Exception as exc:
            return None, f"parent/base unavailable: {exc}"

    inherited, inherited_source = effective_instanced_usage(parent, seen)
    try:
        overrides = prop(interface, "base_property_overrides")
        override_flags = int(struct_field(overrides, "override_usage_flags", "b_override_usage_flags"))
        if not (override_flags & USAGE_INSTANCED_STATIC_MESHES_MASK):
            return inherited, f"inherited ({inherited_source})"
        flags = int(struct_field(overrides, "usage_flags"))
        return bool(flags & USAGE_INSTANCED_STATIC_MESHES_MASK), "instance usage_flags override"
    except Exception as exc:
        # UE builds that do not expose the struct cannot honestly prove the instance bit.
        return None, f"instance usage reflection unavailable: {exc}; inherited={inherited}"


def usage_snapshot(interface: object, dirty: set[str]) -> dict[str, Any]:
    base = interface.get_base_material()
    effective, source = effective_instanced_usage(interface)
    try:
        base_flag: bool | None = bool(prop(base, "used_with_instanced_static_meshes"))
    except Exception:
        base_flag = None
    return {
        "path": object_path(interface),
        "class": str(interface.get_class().get_name()),
        "package": package_name(interface),
        "base": object_path(base),
        "base_instanced_static_meshes": base_flag,
        "effective_instanced_static_meshes": effective,
        "effective_usage_source": source,
        "package_dirty": package_name(interface) in dirty,
    }


def project_material_mounts() -> list[str]:
    project = Path(
        unreal.Paths.convert_relative_path_to_full(unreal.Paths.get_project_file_path())
    ).resolve()
    bridge = getattr(unreal, "SeaplaneAuditLibrary", None)
    if bridge is None:
        raise RuntimeError("SeaplaneAuditLibrary is unavailable while enumerating mounted roots")
    mounted = {str(root).rstrip("/") for root in bridge.get_mounted_content_roots()}
    if "/Game" not in mounted:
        raise RuntimeError(f"/Game is absent from mounted content roots: {sorted(mounted)}")
    mounts = ["/Game"]
    plugins = project.parent / "Plugins"
    if plugins.is_dir():
        mounts.extend(
            candidate for candidate in ("/" + descriptor.stem for descriptor in plugins.rglob("*.uplugin"))
            if candidate in mounted
        )
    return sorted(set(mounts), key=str.lower)


def project_package(package: str, mounts: list[str]) -> bool:
    return any(package == mount or package.startswith(mount + "/") for mount in mounts)


def level_reachable_project_packages(registry: object, mounts: list[str]) -> set[str]:
    options = unreal.AssetRegistryDependencyOptions(
        include_soft_package_references=True,
        include_hard_package_references=True,
        include_game_package_references=True,
        include_editor_only_package_references=False,
        include_searchable_names=False,
        include_soft_management_references=False,
        include_hard_management_references=False,
    )
    reachable = {MAP_PATH}
    pending = [MAP_PATH]
    while pending:
        package = pending.pop()
        for dependency in registry.get_dependencies(unreal.Name(package), options):
            candidate = str(dependency)
            if candidate in reachable or not project_package(candidate, mounts):
                continue
            reachable.add(candidate)
            pending.append(candidate)
    return reachable


def preload_materials() -> tuple[dict[str, dict[str, Any]], list[str]]:
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    mounts = project_material_mounts()
    registry.scan_paths_synchronous(mounts, True)
    registry.wait_for_completion()
    rows: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    dirty = dirty_content_packages()
    try:
        reachable = level_reachable_project_packages(registry, mounts)
    except Exception as exc:
        return {}, [f"level dependency traversal: {type(exc).__name__}: {exc}"]
    assets: dict[str, object] = {}
    for mount in mounts:
        for data in registry.get_assets_by_path(mount, True):
            try:
                package = str(data.package_name)
            except Exception:
                package = str(prop(data, "package_name", ""))
            if package in reachable:
                assets[object_path(data) or str(data)] = data
    for data in sorted(assets.values(), key=lambda value: object_path(value) or str(value)):
        try:
            class_name = str(data.asset_class_path.asset_name)
        except Exception:
            class_name = str(prop(data, "asset_class", ""))
        if "Material" not in class_name:
            continue
        try:
            asset = data.get_asset()
            if asset is None or not isinstance(asset, unreal.MaterialInterface):
                continue
            row = usage_snapshot(asset, dirty)
            rows[str(row["path"])] = row
        except Exception as exc:
            errors.append(f"{object_path(data)}: {type(exc).__name__}: {exc}")
    return rows, errors


def material_domain(interface: object) -> str:
    base = interface.get_base_material()
    raw = str(prop(base, "material_domain", "")).upper()
    for domain in MATERIAL_DOMAINS:
        if domain in raw:
            return domain
    raise RuntimeError(f"unrecognised material domain {raw!r} for {object_path(interface)}")


def material_parent_chain(interface: object) -> list[str]:
    chain: list[str] = []
    seen: set[str] = set()
    current = interface
    while current is not None:
        current_path = object_path(current) or ""
        if current_path in seen:
            chain.append("<cycle>")
            break
        seen.add(current_path)
        parent = prop(current, "parent", None)
        if parent is None:
            break
        chain.append(object_path(parent) or "<unresolved>")
        current = parent
    return chain


def shader_statistics(interface: object) -> tuple[dict[str, int] | None, str | None]:
    try:
        result = unreal.MaterialEditingLibrary.get_statistics(interface)
        values = {label: int(result.get_editor_property(field)) for label, field in STAT_FIELDS.items()}
        return values, None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def component_flags(actor: object, component: object) -> dict[str, Any]:
    visible = bool(prop(component, "visible", True))
    hidden = bool(prop(component, "hidden_in_game", False))
    main_pass = bool(prop(component, "render_in_main_pass", True))
    actor_hidden = bool(prop(actor, "hidden", False))
    editor_only = bool(prop(actor, "is_editor_only_actor", False))
    component_editor_only = bool(prop(component, "is_editor_only", False))
    return {
        "visible": visible,
        "hidden_in_game": hidden,
        "render_in_main_pass": main_pass,
        "owner_hidden": actor_hidden,
        "owner_editor_only": editor_only,
        "component_editor_only": component_editor_only,
        "render_eligible": visible and not hidden and main_pass and not actor_hidden and not editor_only
        and not component_editor_only,
    }


def mesh_path(component: object) -> str | None:
    for name in ("static_mesh", "skeletal_mesh", "mesh"):
        candidate = prop(component, name, None)
        if candidate is not None:
            return object_path(candidate)
    try:
        candidate = component.get_skinned_asset()
        if candidate is not None:
            return object_path(candidate)
    except Exception:
        pass
    return None


def default_slot_overlays(component: object) -> list[object | None]:
    """Return asset-authored per-slot overlays for static and skinned meshes."""
    mesh = prop(component, "static_mesh", None)
    material_structs: list[object] = []
    if mesh is not None:
        material_structs = list(prop(mesh, "static_materials", []))
    elif isinstance(component, unreal.SkinnedMeshComponent):
        asset = component.get_skinned_asset()
        if asset is not None:
            try:
                material_structs = list(asset.get_materials())
            except Exception:
                material_structs = list(prop(asset, "materials", []))
    return [struct_field(row, "overlay_material_interface") for row in material_structs]


def weighted_post_process_materials(settings: object, owner: str, errors: list[str]) -> list[tuple[int, object]]:
    if settings is None:
        return []
    try:
        weighted = struct_field(settings, "weighted_blendables")
        entries = list(struct_field(weighted, "array"))
    except Exception as exc:
        errors.append(f"{owner}: weighted blendables: {type(exc).__name__}: {exc}")
        return []
    result: list[tuple[int, object]] = []
    for index, entry in enumerate(entries):
        try:
            weight = float(struct_field(entry, "weight"))
            candidate = struct_field(entry, "object")
            if weight > 0.0 and isinstance(candidate, unreal.MaterialInterface):
                result.append((index, candidate))
        except Exception as exc:
            errors.append(f"{owner}: weighted blendable {index}: {type(exc).__name__}: {exc}")
    return result


def as_material_interface(candidate: object | None) -> object | None:
    if isinstance(candidate, unreal.MaterialInterface):
        return candidate
    if candidate is None:
        return None
    try:
        loaded = unreal.load_asset(str(candidate))
        return loaded if isinstance(loaded, unreal.MaterialInterface) else None
    except Exception:
        return None


def primitive_used_materials(component: object, errors: list[str]) -> list[object]:
    """Call the native virtual; GetUsedMaterials is not reflected on PrimitiveComponent."""
    component_path = object_path(component) or "<unknown>"
    bridge = getattr(unreal, "SeaplaneAuditLibrary", None)
    if bridge is None:
        errors.append(f"{component_path}: SeaplaneAuditLibrary is unavailable")
        return []
    try:
        return [
            material for material in bridge.get_primitive_used_materials(component)
            if isinstance(material, unreal.MaterialInterface)
        ]
    except Exception as exc:
        errors.append(f"{component_path}: native GetUsedMaterials: {type(exc).__name__}: {exc}")
        return []


def nonprimitive_bindings(component: object, errors: list[str]) -> list[tuple[str, str, object]]:
    """Enumerate material-bearing scene components that are not PrimitiveComponents."""
    result: list[tuple[str, str, object]] = []
    component_path = object_path(component) or "<unknown>"

    decal_class = getattr(unreal, "DecalComponent", None)
    if decal_class is not None and isinstance(component, decal_class):
        try:
            configured = component.get_decal_material()
            effective = None
            if configured is not None:
                base = configured.get_base_material()
                domain = str(prop(base, "material_domain", "")) if base is not None else ""
                if "DEFERRED_DECAL" in domain.upper():
                    effective = configured
            if effective is None:
                effective = as_material_interface(unreal.load_asset(DEFAULT_DEFERRED_DECAL_PATH))
            if effective is None:
                raise RuntimeError(f"could not load effective default {DEFAULT_DEFERRED_DECAL_PATH}")
            result.append(("decal", "decal:0", effective))
        except Exception as exc:
            errors.append(f"{component_path}: decal material: {type(exc).__name__}: {exc}")

    cloud_class = getattr(unreal, "VolumetricCloudComponent", None)
    if cloud_class is not None and isinstance(component, cloud_class):
        candidate = as_material_interface(prop(component, "material", None))
        if candidate is not None:
            result.append(("volumetric_cloud", "cloud:0", candidate))

    candidate = as_material_interface(prop(component, "light_function_material", None))
    if candidate is not None:
        result.append(("light_function", "light:0", candidate))

    post_process_classes = tuple(
        candidate for candidate in (
            getattr(unreal, "PostProcessComponent", None),
            getattr(unreal, "CameraComponent", None),
            getattr(unreal, "SceneCaptureComponent", None),
        ) if candidate is not None
    )
    if post_process_classes and isinstance(component, post_process_classes):
        settings = prop(component, "settings", None)
        if settings is None:
            settings = prop(component, "post_process_settings", None)
        for index, candidate in weighted_post_process_materials(settings, component_path, errors):
            result.append(("post_process", f"blendable:{index}", candidate))
    return result


def used_material_slots(component: object, slot_count: int, errors: list[str]) -> list[int]:
    """Return only slots referenced by a rendered LOD section for static meshes."""
    mesh = prop(component, "static_mesh", None)
    if mesh is None or not isinstance(component, unreal.StaticMeshComponent):
        return list(range(slot_count))
    try:
        subsystem = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        slots: set[int] = set()
        for lod_index in range(int(mesh.get_num_lods())):
            for section_index in range(int(mesh.get_num_sections(lod_index))):
                slot = int(subsystem.get_lod_material_slot(mesh, lod_index, section_index))
                if slot < 0 or slot >= slot_count:
                    raise RuntimeError(
                        f"LOD {lod_index} section {section_index} returned invalid slot {slot}/{slot_count}"
                    )
                slots.add(slot)
        if not slots and slot_count:
            raise RuntimeError("static mesh has material slots but no LOD section uses one")
        return sorted(slots)
    except Exception as exc:
        errors.append(f"{object_path(component)}: used LOD material slots: {type(exc).__name__}: {exc}")
        return list(range(slot_count))


def add_consumer(materials: dict[str, dict[str, Any]], interface: object, consumer: dict[str, Any]) -> None:
    path = object_path(interface) or "<unresolved>"
    if path not in materials:
        stats, stats_error = shader_statistics(interface)
        base = interface.get_base_material()
        materials[path] = {
            "interface": path,
            "class": str(interface.get_class().get_name()),
            "package": package_name(interface),
            "base": object_path(base),
            "parents": material_parent_chain(interface),
            "domain": material_domain(interface),
            "transient": "/Engine/Transient" in path or "MaterialInstanceDynamic" in str(interface.get_class().get_name()),
            "default_material": path in DEFAULT_MATERIAL_PATHS or object_path(base) in DEFAULT_MATERIAL_PATHS,
            "statistics": stats,
            "statistics_error": stats_error,
            "preload": None,
            "postload": None,
            "consumers": [],
        }
    materials[path]["consumers"].append(consumer)

def lod_inventory(mesh: object) -> tuple[dict[str, Any], str | None]:
    try:
        count = int(mesh.get_num_lods())
        lods: list[dict[str, int]] = []
        for index in range(count):
            lods.append(
                {
                    "lod": index,
                    "vertices": int(mesh.get_num_vertices(index)),
                    "triangles": int(mesh.get_num_triangles(index)),
                    "sections": int(mesh.get_num_sections(index)),
                }
            )
        return {"count": count, "lods": lods}, None
    except Exception as exc:
        return {"count": 0, "lods": []}, f"{type(exc).__name__}: {exc}"


def roles_for(material: dict[str, Any]) -> list[str]:
    package = str(material.get("package", "")).lower()
    return sorted(
        role for role, packages in ROLE_PACKAGES.items()
        if package in {candidate.lower() for candidate in packages}
    )


def build_report() -> dict[str, Any]:
    started = utc_now()
    command_line = str(unreal.SystemLibrary.get_command_line())
    lower_command = command_line.lower()
    initial_world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    initial_world_package = str(initial_world.get_outermost().get_path_name())
    project_file = str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.get_project_file_path())).resolve())

    # Snapshot every project material before L_Island is loaded. Loading a HISM is allowed to
    # auto-set a missing usage bit in memory; comparing this snapshot prevents that false pass.
    preloaded, preload_errors = preload_materials()
    dirty_before = dirty_content_packages()

    level_subsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not level_subsystem.load_level(MAP_PATH):
        raise RuntimeError(f"could not load {MAP_PATH}")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world_package = str(world.get_outermost().get_path_name())
    actors = list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())

    materials: dict[str, dict[str, Any]] = {}
    hisms: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []
    enumeration_errors: list[str] = []
    render_component_count = 0
    material_slot_count = 0
    render_material_slot_count = 0
    unresolved_slots = 0
    unresolved_render_slots = 0

    for actor in actors:
        actor_label = actor.get_actor_label()
        actor_path = object_path(actor)
        try:
            components = list(actor.get_components_by_class(unreal.ActorComponent))
        except Exception as exc:
            enumeration_errors.append(f"{actor_label}: component enumeration: {exc}")
            continue
        primitive_components = [
            component for component in components if isinstance(component, unreal.PrimitiveComponent)
        ]
        for component in primitive_components:
            flags = component_flags(actor, component)
            component_path = object_path(component)
            component_class = str(component.get_class().get_name())
            source_mesh = mesh_path(component)
            component_overlay_paths: list[str] = []
            component_material_paths: set[str] = set()
            try:
                slot_count = int(component.get_num_materials())
            except Exception as exc:
                if flags["render_eligible"]:
                    enumeration_errors.append(f"{component_path}: get_num_materials: {exc}")
                slot_count = 0

            is_hism = isinstance(component, unreal.HierarchicalInstancedStaticMeshComponent)
            slots = used_material_slots(component, slot_count, enumeration_errors)
            if slots:
                material_slot_count += len(slots)
                if flags["render_eligible"]:
                    render_component_count += 1
                    render_material_slot_count += len(slots)
                for slot in slots:
                    try:
                        interface = component.get_material(slot)
                    except Exception as exc:
                        interface = None
                        enumeration_errors.append(f"{component_path}[{slot}]: get_material: {exc}")
                    if interface is None:
                        unresolved_slots += 1
                        if flags["render_eligible"]:
                            unresolved_render_slots += 1
                        continue
                    component_material_paths.add(object_path(interface) or "<unresolved>")
                    add_consumer(
                        materials,
                        interface,
                        {
                            "kind": "slot",
                            "actor": actor_label,
                            "actor_path": actor_path,
                            "component": component_path,
                            "component_class": component_class,
                            "slot": slot,
                            "mesh": source_mesh,
                            "hism": is_hism,
                            "render_eligible": flags["render_eligible"],
                        },
                    )
                if isinstance(component, unreal.MeshComponent):
                    overlays: list[tuple[str, object]] = []
                    overlay_max_draw_distance = None
                    overlay_render_eligible = False
                    try:
                        overlay_max_draw_distance = float(component.get_overlay_material_max_draw_distance())
                        overlay_render_eligible = (
                            flags["render_eligible"] and overlay_max_draw_distance >= 0.0
                        )
                        component_slot_overlays = list(prop(component, "material_slots_overlay_material", []))
                        asset_slot_overlays = default_slot_overlays(component)
                        needs_global = False
                        for slot in slots:
                            slot_overlay = component_slot_overlays[slot] if slot < len(component_slot_overlays) else None
                            source = "component"
                            if slot_overlay is None and slot < len(asset_slot_overlays):
                                slot_overlay = asset_slot_overlays[slot]
                                source = "asset"
                            if slot_overlay is None and not asset_slot_overlays:
                                slot_overlay = component.get_overlay_material(True, slot)
                                source = "effective"
                            if slot_overlay is not None:
                                overlays.append((f"slot:{slot}:{source}", slot_overlay))
                            else:
                                needs_global = True
                        if needs_global:
                            global_overlay = component.get_overlay_material(False, 0)
                            if global_overlay is not None:
                                overlays.append(("global", global_overlay))
                    except Exception as exc:
                        enumeration_errors.append(f"{component_path}: overlay enumeration: {exc}")
                    seen_overlays: set[tuple[str, str]] = set()
                    for overlay_slot, overlay in overlays:
                        overlay_key = (overlay_slot, object_path(overlay) or "")
                        if overlay_key in seen_overlays:
                            continue
                        seen_overlays.add(overlay_key)
                        component_material_paths.add(overlay_key[1])
                        if overlay_render_eligible:
                            component_overlay_paths.append(overlay_key[1])
                        add_consumer(
                            materials,
                            overlay,
                            {
                                "kind": "overlay" if overlay_slot == "global" else "slot_overlay",
                                "actor": actor_label,
                                "actor_path": actor_path,
                                "component": component_path,
                                "component_class": component_class,
                                "slot": overlay_slot,
                                "mesh": source_mesh,
                                "hism": is_hism,
                                "render_eligible": overlay_render_eligible,
                            },
                        )
            missing_native_materials: list[tuple[int, object]] = []
            for native_index, interface in enumerate(primitive_used_materials(component, enumeration_errors)):
                interface_path = object_path(interface) or "<unresolved>"
                if interface_path in component_material_paths:
                    continue
                component_material_paths.add(interface_path)
                missing_native_materials.append((native_index, interface))
                add_consumer(
                    materials,
                    interface,
                    {
                        "kind": "slot",
                        "binding_kind": "native_used_material",
                        "actor": actor_label,
                        "actor_path": actor_path,
                        "component": component_path,
                        "component_class": component_class,
                        "slot": f"used:{native_index}",
                        "mesh": source_mesh,
                        "hism": is_hism,
                        "render_eligible": flags["render_eligible"],
                    },
                )
            if missing_native_materials:
                material_slot_count += len(missing_native_materials)
                if flags["render_eligible"]:
                    if not slots:
                        render_component_count += 1
                    render_material_slot_count += len(missing_native_materials)
            if slots and not flags["render_eligible"]:
                exclusions.append(
                    {
                        "actor": actor_label,
                        "component": component_path,
                        "component_class": component_class,
                        "mesh": source_mesh,
                        "material_slots": len(slots),
                        "unused_declared_slots": sorted(set(range(slot_count)) - set(slots)),
                        "reason": "not render-eligible in the main pass",
                        "flags": flags,
                    }
                )

            if is_hism:
                mesh = prop(component, "static_mesh", None)
                try:
                    cull_start, cull_end = component.get_cull_distances()
                    cull_error = None
                except Exception as exc:
                    cull_start = prop(component, "instance_start_cull_distance", None)
                    cull_end = prop(component, "instance_end_cull_distance", None)
                    cull_error = f"{type(exc).__name__}: {exc}"
                lod, lod_error = lod_inventory(mesh) if mesh is not None else ({"count": 0, "lods": []}, "mesh missing")
                hism_materials: list[str | None] = []
                for slot in slots:
                    try:
                        hism_materials.append(object_path(component.get_material(slot)))
                    except Exception:
                        hism_materials.append(None)
                hism_materials.extend(component_overlay_paths)
                hism_materials = list(dict.fromkeys(hism_materials))
                hisms.append(
                    {
                        "actor": actor_label,
                        "actor_path": actor_path,
                        "component": component_path,
                        "component_class": component_class,
                        "mesh": object_path(mesh),
                        "materials": hism_materials,
                        "instance_count": int(component.get_instance_count()),
                        "collision_enabled": str(component.get_collision_enabled()),
                        "collision_disabled": component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION,
                        "cull": {
                            "start_cm": int(cull_start) if cull_start is not None else None,
                            "end_cm": int(cull_end) if cull_end is not None else None,
                            "raw_start_cm": prop(component, "instance_start_cull_distance", None),
                            "raw_end_cm": prop(component, "instance_end_cull_distance", None),
                            "min_draw_distance_cm": float(prop(component, "min_draw_distance", 0.0)),
                            "ld_max_draw_distance_cm": float(prop(component, "ld_max_draw_distance", 0.0)),
                            "cached_max_draw_distance_cm": float(prop(component, "cached_max_draw_distance", 0.0)),
                            "error": cull_error,
                        },
                        "cast_shadow": bool(prop(component, "cast_shadow", False)),
                        "flags": flags,
                        "lod": lod,
                        "lod_error": lod_error,
                    }
                )

        for component in components:
            if isinstance(component, unreal.PrimitiveComponent):
                continue
            bindings = nonprimitive_bindings(component, enumeration_errors)
            if not bindings:
                continue
            flags = component_flags(actor, component)
            enabled = bool(prop(component, "enabled", True))
            weight_value = prop(component, "blend_weight", prop(component, "post_process_blend_weight", 1.0))
            try:
                active_weight = float(weight_value) > 0.0
            except Exception:
                active_weight = False
                enumeration_errors.append(f"{object_path(component)}: invalid blend weight {weight_value!r}")
            render_eligible = flags["render_eligible"] and enabled and active_weight
            component_path = object_path(component) or "<unknown>"
            component_class = str(component.get_class().get_name())
            material_slot_count += len(bindings)
            if render_eligible:
                render_component_count += 1
                render_material_slot_count += len(bindings)
            for kind, slot, interface in bindings:
                add_consumer(
                    materials,
                    interface,
                    {
                        "kind": "slot",
                        "binding_kind": kind,
                        "actor": actor_label,
                        "actor_path": actor_path,
                        "component": component_path,
                        "component_class": component_class,
                        "slot": slot,
                        "mesh": None,
                        "hism": False,
                        "render_eligible": render_eligible,
                    },
                )
            if not render_eligible:
                exclusions.append(
                    {
                        "actor": actor_label,
                        "component": component_path,
                        "component_class": component_class,
                        "mesh": None,
                        "material_slots": len(bindings),
                        "unused_declared_slots": [],
                        "reason": "non-primitive material consumer is not render-eligible",
                        "flags": {**flags, "enabled": enabled, "active_weight": active_weight},
                    }
                )

        post_process_class = getattr(unreal, "PostProcessVolume", None)
        if post_process_class is not None and isinstance(actor, post_process_class):
            bindings = weighted_post_process_materials(
                prop(actor, "settings", None), actor_path or actor_label, enumeration_errors
            )
            enabled = bool(prop(actor, "enabled", True))
            try:
                active_weight = float(prop(actor, "blend_weight", 1.0)) > 0.0
            except Exception:
                active_weight = False
                enumeration_errors.append(f"{actor_path}: invalid post-process volume blend weight")
            # APostProcessVolume derives from ABrush and is deliberately hidden;
            # actor hidden state does not disable its post-process settings.
            render_eligible = enabled and active_weight
            if bindings:
                volume_path = (actor_path or actor_label) + ":PostProcessSettings"
                material_slot_count += len(bindings)
                if render_eligible:
                    render_component_count += 1
                    render_material_slot_count += len(bindings)
                for index, interface in bindings:
                    add_consumer(
                        materials,
                        interface,
                        {
                            "kind": "slot",
                            "binding_kind": "post_process_volume",
                            "actor": actor_label,
                            "actor_path": actor_path,
                            "component": volume_path,
                            "component_class": str(actor.get_class().get_name()),
                            "slot": f"blendable:{index}",
                            "mesh": None,
                            "hism": False,
                            "render_eligible": render_eligible,
                        },
                    )

    # Bind the before/after usage state and package dirtiness after every audit read has completed.
    dirty_after = dirty_content_packages()
    for path, row in materials.items():
        interface = unreal.load_asset(path)
        row["preload"] = preloaded.get(path)
        row["postload"] = usage_snapshot(interface, dirty_after) if interface is not None else None
        row["roles"] = roles_for(row)
        row["consumers"].sort(key=lambda item: (str(item["actor"]), str(item["component"]), str(item["slot"])))

    material_rows = [materials[path] for path in sorted(materials)]
    render_material_rows = [
        row for row in material_rows
        if any(bool(consumer.get("render_eligible")) for consumer in row["consumers"])
    ]
    hisms.sort(key=lambda item: (str(item["actor"]), str(item["component"])))
    role_counts = {
        role: sum(1 for row in render_material_rows if role in row["roles"])
        for role in ROLE_PACKAGES
    }
    hism_material_paths = sorted(
        {path for row in hisms for path in row["materials"] if path is not None}
    )
    material_by_path = {row["interface"]: row for row in material_rows}

    integrity = {
        "full_renderer_d3d11_sm5": "-d3d11" in lower_command and "-sm5" in lower_command
        and "-nullrhi" not in lower_command and "-run=pythonscript" not in lower_command,
        "baseline_loaded_before_preload": initial_world_package == "/Game/SeaplaneVR/Maps/L_VRTemplateBaseline",
        "exact_project": project_file.lower().endswith("/unreal/seaplanevr/seaplanevr.uproject".replace("/", os.sep).lower()),
        "exact_map_loaded": world_package == MAP_PATH,
        "actors_present": len(actors) > 0,
        "primitive_enumeration_complete": not enumeration_errors,
        "render_components_present": render_component_count > 0,
        "material_slots_present": material_slot_count > 0,
        "all_level_material_statistics_recorded": unresolved_slots == 0
        and all(row["statistics"] is not None for row in material_rows),
        "preload_inventory_complete": len(preloaded) > 0 and not preload_errors,
        "no_transient_materials": all(not row["transient"] for row in material_rows),
        "nonce_present": bool(os.environ.get(NONCE_ENV, "")),
    }
    surface = {
        "all_render_materials_resolved": unresolved_render_slots == 0,
        "all_render_materials_nondefault": all(not row["default_material"] for row in render_material_rows),
        "all_used_statistics_available": all(row["statistics"] is not None for row in render_material_rows),
        "all_pixel_instruction_counts_positive": all(
            row["domain"] != "MD_SURFACE"
            or row["statistics"] is not None and row["statistics"]["pixel_shader_instructions"] > 0
            for row in render_material_rows
        ),
        "all_sampler_counts_nonnegative": all(
            row["statistics"] is not None and row["statistics"]["samplers"] >= 0
            for row in render_material_rows
        ),
        "all_required_surface_roles_present": all(role_counts[role] > 0 for role in ROLE_PACKAGES),
        "all_material_packages_clean": all(
            row["preload"] is not None
            and not row["preload"]["package_dirty"]
            and row["postload"] is not None
            and not row["postload"]["package_dirty"]
            for row in render_material_rows
            if not str(row["interface"]).startswith("/Engine/")
        ),
    }
    foliage = {
        "hism_components_present": len(hisms) > 0,
        "hism_instances_present": sum(row["instance_count"] for row in hisms) > 0,
        "all_hism_meshes_resolved": all(row["mesh"] is not None for row in hisms),
        "all_hism_components_nonempty": all(row["instance_count"] > 0 for row in hisms),
        "all_hism_materials_resolved": all(row["materials"] and all(row["materials"]) for row in hisms),
        "all_hism_collision_disabled": all(row["collision_disabled"] for row in hisms),
        "all_hism_render_eligible": all(row["flags"]["render_eligible"] for row in hisms),
        "all_hism_usage_serialized": all(
            path in material_by_path
            and material_by_path[path]["preload"] is not None
            and material_by_path[path]["preload"]["effective_instanced_static_meshes"] is True
            and material_by_path[path]["postload"] is not None
            and material_by_path[path]["postload"]["effective_instanced_static_meshes"] is True
            for path in hism_material_paths
        ),
        "all_hism_packages_clean": all(
            path in material_by_path
            and material_by_path[path]["preload"] is not None
            and not material_by_path[path]["preload"]["package_dirty"]
            and material_by_path[path]["postload"] is not None
            and not material_by_path[path]["postload"]["package_dirty"]
            for path in hism_material_paths
        ),
        "all_hism_lods_present": all(row["lod"]["count"] >= 1 and row["lod_error"] is None for row in hisms),
        "all_hism_cull_values_valid": all(
            row["cull"]["error"] is None
            and row["cull"]["start_cm"] is not None
            and row["cull"]["end_cm"] is not None
            and row["cull"]["start_cm"] >= 0
            and (row["cull"]["end_cm"] == 0 or row["cull"]["end_cm"] >= row["cull"]["start_cm"])
            and row["cull"]["start_cm"] == row["cull"]["raw_start_cm"]
            and row["cull"]["end_cm"] == row["cull"]["raw_end_cm"]
            for row in hisms
        ),
    }

    return {
        "schema_version": SCHEMA_VERSION,
        "result": "PASS" if all(integrity.values()) else "FAIL",
        "ok": all(integrity.values()),
        "started_utc": started,
        "completed_utc": utc_now(),
        "run": {
            "engine_version": str(unreal.SystemLibrary.get_engine_version()),
            "project_file": project_file,
            "initial_world_package": initial_world_package,
            "command_line": command_line,
            "requested_map": MAP_PATH,
            "loaded_world": str(world.get_path_name()),
            "loaded_world_package": world_package,
            "renderer_contract": "D3D11 SM5 full editor; active/default material quality",
        },
        "checks": integrity,
        "sections": {
            "surfaces": {"status": "PASS" if all(surface.values()) else "FAIL", "checks": surface},
            "foliage": {"status": "PASS" if all(foliage.values()) else "FAIL", "checks": foliage},
        },
        "inventory": {
            "actors": len(actors),
            "render_components": render_component_count,
            "material_slots": material_slot_count,
            "render_material_slots": render_material_slot_count,
            "render_material_interfaces": len(render_material_rows),
            "used_material_interfaces": len(material_rows),
            "preloaded_project_materials": len(preloaded),
            "hism_components": len(hisms),
            "hism_instances": sum(row["instance_count"] for row in hisms),
            "hism_unique_meshes": len({row["mesh"] for row in hisms if row["mesh"]}),
            "hism_shadow_casting_components": sum(1 for row in hisms if row["cast_shadow"]),
            "hism_collision_enabled_components": sum(1 for row in hisms if not row["collision_disabled"]),
            "surface_role_counts": role_counts,
            "dirty_content_packages_before": sorted(dirty_before),
            "dirty_content_packages_after": sorted(dirty_after),
        },
        "materials": material_rows,
        "hisms": hisms,
        "exclusions": exclusions,
        "diagnostics": {
            "preload_errors": preload_errors,
            "enumeration_errors": enumeration_errors,
            "unresolved_all_slots": unresolved_slots,
            "unresolved_render_slots": unresolved_render_slots,
        },
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def main() -> None:
    raw_value = os.environ.get(RAW_ENV, "")
    nonce = os.environ.get(NONCE_ENV, "")
    if not raw_value:
        raise RuntimeError(f"{RAW_ENV} is required")
    if not nonce:
        raise RuntimeError(f"{NONCE_ENV} is required")
    output = Path(raw_value).resolve()
    try:
        report = build_report()
        report["run"]["nonce"] = nonce
        report["run"]["raw_path"] = str(output)
    except Exception as exc:
        report = {
            "schema_version": SCHEMA_VERSION,
            "result": "FAIL",
            "ok": False,
            "completed_utc": utc_now(),
            "error": f"{type(exc).__name__}: {exc}",
            "traceback": traceback.format_exc(),
            "run": {"nonce": nonce, "raw_path": str(output)},
        }
    write_json(output, report)
    if report.get("ok"):
        unreal.log(
            "LEVEL_AUDIT_PASS "
            + json.dumps(
                {
                    "raw": str(output),
                    "nonce": nonce,
                    "materials": report["inventory"]["used_material_interfaces"],
                    "hism_components": report["inventory"]["hism_components"],
                    "hism_instances": report["inventory"]["hism_instances"],
                },
                sort_keys=True,
            )
        )
    else:
        unreal.log_error("LEVEL_AUDIT_FAIL " + json.dumps({"raw": str(output), "error": report.get("error")}, sort_keys=True))
    unreal.SystemLibrary.quit_editor()


main()
