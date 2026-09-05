"""Build and prove P0.C1's one immutable game-lighting rig in L_Island.

This is intentionally a level transaction, not another look-dev grade.  It removes every
per-shot/fill light, imports the one canonical sun conversion, creates one global manual
exposure, requests one captured-scene skylight recapture, saves, reopens, and writes readback
evidence.  A bearing override exists only for the runbook's one deliberate 180-degree
consequence test; the canonical value remains in game_tunables.json.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import traceback

import unreal


SCHEMA_VERSION = 1
MAP = "/Game/SeaplaneVR/Maps/L_Island"
TAG = "gen:light"
SKY_MATERIAL = "/Game/SeaplaneVR/Environment/Materials/MI_Sky_Island"
ROCK_MATERIAL = "/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island"

PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
TUNABLES_PATH = os.path.abspath(os.environ.get(
    "SEAPLANE_LIGHTING_TUNABLES",
    os.path.join(GAME_ROOT, "scripts", "game", "game_tunables.json")))
EVIDENCE_PATH = os.path.abspath(os.environ.get(
    "SEAPLANE_LIGHTING_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "lighting.json")))
SUN_MATH_PATH = os.path.join(GAME_ROOT, "scripts", "unity_bridge", "sun_math.py")
BEARING_OVERRIDE = os.environ.get("SEAPLANE_LIGHTING_BEARING_OVERRIDE", "").strip()


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(temporary, path)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def load_inputs() -> tuple[dict, object]:
    with open(TUNABLES_PATH, encoding="utf-8") as handle:
        tunables = json.load(handle)
    require(tunables.get("_schema_version") == SCHEMA_VERSION,
            "unsupported game_tunables schema")
    require(tunables.get("_sun_convention", "").startswith("sun_math.py:"),
            "game_tunables must name sun_math.py as the rotation authority")
    require(tunables["exposure"]["mode"] == "manual", "P0.C1 exposure must be manual")
    require(tunables["skylight"]["real_time_capture"] is False,
            "P0.C1 skylight must be captured once, not real-time")
    require(tunables["post"]["bloom_intensity"] <= 0.2, "P0.C1 bloom exceeds 0.2")

    exposure = tunables["exposure"]
    derived_ev100 = math.log2(
        float(exposure["aperture_fstop"]) ** 2
        * float(exposure["shutter_speed_reciprocal"])
        * 100.0 / float(exposure["iso"]))
    require(abs(derived_ev100 - float(exposure["ev100"])) <= 1.0e-6,
            "manual camera settings do not derive the requested EV100")

    spec = importlib.util.spec_from_file_location("seaplane_authoritative_sun_math", SUN_MATH_PATH)
    require(spec is not None and spec.loader is not None, "could not load sun_math.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    require(callable(getattr(module, "rotator_parts", None)),
            "sun_math.py does not expose rotator_parts")
    return tunables, module


def actors() -> list:
    return list(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors())


def component(actor, component_class):
    try:
        return actor.get_component_by_class(component_class)
    except Exception:
        return None


def actor_tags(actor) -> list[str]:
    try:
        return sorted(str(value) for value in actor.get_editor_property("tags"))
    except Exception:
        return []


def add_tag(actor, tag: str = TAG) -> None:
    tags = actor_tags(actor)
    if tag not in tags:
        tags.append(tag)
    actor.set_editor_property("tags", [unreal.Name(value) for value in sorted(set(tags))])


def label(actor) -> str:
    return actor.get_actor_label()


def set_actor_visible(actor, visible: bool) -> None:
    try:
        actor.set_editor_property("hidden", not visible)
    except Exception:
        pass
    try:
        actor.set_actor_hidden_in_game(not visible)
    except Exception:
        pass
    for mesh in actor.get_components_by_class(unreal.StaticMeshComponent):
        mesh.set_editor_property("visible", visible)
        mesh.set_editor_property("hidden_in_game", not visible)
        mesh.set_editor_property("render_in_main_pass", visible)


def choose(candidates: list, preferred_labels: tuple[str, ...]):
    for preferred in preferred_labels:
        for candidate in candidates:
            if label(candidate) == preferred:
                return candidate
    return candidates[0] if candidates else None


def spawn(actor_class, actor_label: str, location=(0.0, 0.0, 0.0)):
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = subsystem.spawn_actor_from_class(
        actor_class, unreal.Vector(*location), unreal.Rotator())
    require(actor is not None, "could not spawn " + actor_label)
    actor.set_actor_label(actor_label)
    return actor


def destroy(actor, reason: str, deleted: list[dict]) -> None:
    row = {"label": label(actor), "class": actor.get_class().get_name(), "reason": reason}
    require(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).destroy_actor(actor), "could not delete " + row["label"])
    deleted.append(row)


def set_required(obj, name: str, value, readback: dict) -> None:
    try:
        obj.set_editor_property(name, value)
        read = obj.get_editor_property(name)
        readback[name] = str(read) if not isinstance(read, (bool, int, float, str)) else read
    except Exception as exc:
        raise RuntimeError("required property %s failed: %s" % (name, exc)) from exc


def configure_sun(tunables: dict, sun_math, deleted: list[dict]) -> tuple[object, dict]:
    found = [actor for actor in actors()
             if component(actor, unreal.DirectionalLightComponent) is not None]
    sun = choose(found, ("Sun", "L_Sun"))
    if sun is None:
        sun = spawn(unreal.DirectionalLight, "Sun", (0.0, 0.0, 20000.0))
    for other in found:
        if other != sun:
            destroy(other, "second_directional_or_fill", deleted)
    sun.set_actor_label("Sun")
    add_tag(sun)

    cfg = tunables["sun"]
    canonical_bearing = float(cfg["bearing_deg"])
    effective_bearing = float(BEARING_OVERRIDE) if BEARING_OVERRIDE else canonical_bearing
    pitch, yaw, roll = sun_math.rotator_parts(effective_bearing, float(cfg["elevation_deg"]))
    rotation = unreal.Rotator()
    rotation.set_editor_property("pitch", float(pitch))
    rotation.set_editor_property("yaw", float(yaw))
    rotation.set_editor_property("roll", float(roll))
    require(sun.set_actor_rotation(rotation, False) is not False, "sun rotation failed")

    light = component(sun, unreal.DirectionalLightComponent)
    require(light is not None, "Sun has no DirectionalLightComponent")
    readback = {}
    for name, value in (
            ("mobility", unreal.ComponentMobility.STATIONARY),
            ("intensity", float(cfg["intensity_lux"])),
            ("light_color", unreal.Color(255, 255, 255, 255)),
            ("use_temperature", True),
            ("temperature", float(cfg["temperature_k"])),
            ("light_source_angle", float(cfg["source_angle_deg"])),
            ("atmosphere_sun_light", True),
            ("cast_shadows", True),
            ("cast_static_shadows", True),
            ("cast_dynamic_shadows", True),
            ("dynamic_shadow_distance_stationary_light",
             float(cfg["shadow_distance_m"]) * 100.0),
            ("dynamic_shadow_cascades", int(cfg["cascades"]))):
        set_required(light, name, value, readback)

    actual = sun.get_actor_rotation()
    forward = sun.get_actor_forward_vector()
    ux, uz = forward.x, -forward.y
    actual_bearing = math.degrees(math.atan2(-ux, -uz)) % 360.0
    bearing_error = abs((actual_bearing - effective_bearing + 180.0) % 360.0 - 180.0)
    require(forward.z < -0.2, "sun does not point downward")
    require(bearing_error <= 0.1, "sun readback bearing differs from requested bearing")
    return sun, {
        "canonical_bearing_deg": canonical_bearing,
        "effective_bearing_deg": effective_bearing,
        "bearing_override": bool(BEARING_OVERRIDE),
        "requested_elevation_deg": float(cfg["elevation_deg"]),
        "rotator_from_sun_math": {"pitch": pitch, "yaw": yaw, "roll": roll},
        "actual_rotator": {"pitch": actual.pitch, "yaw": actual.yaw, "roll": actual.roll},
        "actual_bearing_deg": actual_bearing,
        "bearing_error_deg": bearing_error,
        "forward": {"x": forward.x, "y": forward.y, "z": forward.z},
        "component": readback,
    }


def configure_sky(tunables: dict, deleted: list[dict]) -> tuple[object, dict]:
    found = [actor for actor in actors()
             if component(actor, unreal.SkyLightComponent) is not None]
    sky = choose(found, ("Sky", "L_Sky", "SkyLight"))
    if sky is None:
        sky = spawn(unreal.SkyLight, "Sky", (0.0, 0.0, 15000.0))
    for other in found:
        if other != sky:
            destroy(other, "second_skylight", deleted)
    sky.set_actor_label("Sky")
    add_tag(sky)
    cfg = tunables["skylight"]
    light = component(sky, unreal.SkyLightComponent)
    require(light is not None, "Sky has no SkyLightComponent")
    readback = {}
    for name, value in (
            ("mobility", unreal.ComponentMobility.STATIONARY),
            ("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE),
            ("real_time_capture", False),
            ("intensity", float(cfg["intensity"])),
            ("light_color", unreal.Color(255, 255, 255, 255)),
            ("sky_distance_threshold", float(cfg["distance_threshold_m"]) * 100.0)):
        set_required(light, name, value, readback)
    return sky, readback


def configure_sky_dome(tunables: dict, deleted: list[dict]) -> dict:
    del deleted
    cfg = tunables["sky_dome"]
    sphere = unreal.EditorAssetLibrary.load_asset(cfg["mesh"])
    require(sphere is not None, "configured sky sphere mesh is missing")
    material = unreal.EditorAssetLibrary.load_asset(SKY_MATERIAL)
    require(material is not None, "MI_Sky_Island is missing")
    require(material.get_editor_property("parent").get_editor_property("two_sided"),
            "sky material must render the inside of the sphere")

    # Recover the exact legacy arch accidentally adopted by the old all-actor fallback.
    # Unknown geometry bearing a sky label is an error, never a candidate or a deletion.
    legacy_arch = ("/Game/Generated/Island/Geometry/Island_Sectors_SM_Island_Arch."
                   "Island_Sectors_SM_Island_Arch")
    named = [actor for actor in actors() if label(actor) in ("SkyDome", "ENV_SkySphere")]
    candidates, recovered = [], []
    for actor in named:
        mesh = component(actor, unreal.StaticMeshComponent)
        asset = mesh.get_editor_property("static_mesh") if mesh else None
        path = asset.get_path_name() if asset else None
        if path == cfg["mesh"]:
            candidates.append(actor)
            continue
        require(path == legacy_arch and label(actor) == "SkyDome" and TAG in actor_tags(actor),
                "sky-labelled actor has unexpected geometry: " + str(path))
        rock = unreal.EditorAssetLibrary.load_asset(ROCK_MATERIAL)
        require(rock is not None, "legacy arch restoration material is missing")
        actor.set_actor_label("A_Island_Sectors_SM_Island_Arch")
        actor.set_editor_property("tags", [unreal.Name(value) for value in actor_tags(actor)
                                           if value != TAG])
        mesh.set_material(0, rock)
        mesh.set_collision_profile_name("NoCollision")
        mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        mesh.set_editor_property("cast_shadow", False)
        set_actor_visible(actor, False)
        recovered.append({"label": label(actor), "mesh": path, "hidden": True})
    require(len(candidates) <= 1, "multiple valid sky spheres require explicit reconciliation")
    working = candidates[0] if candidates else spawn(unreal.StaticMeshActor, "SkyDome")
    meshes = list(working.get_components_by_class(unreal.StaticMeshComponent))
    require(len(meshes) == 1, "sky sphere must have exactly one mesh component")
    before_label = label(working)
    working.set_actor_label("SkyDome")
    add_tag(working)
    working.set_actor_location(unreal.Vector(*cfg["location_cm"]), False, False)
    working.set_actor_rotation(unreal.Rotator(), False)
    working.set_actor_scale3d(unreal.Vector(*([float(cfg["scale"])] * 3)))
    set_actor_visible(working, True)
    for mesh in meshes:
        mesh.set_static_mesh(sphere)
        mesh.set_material(0, material)
        mesh.set_collision_profile_name("NoCollision")
        mesh.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        mesh.set_editor_property("cast_shadow", False)

    broken_rows = []
    for actor in actors():
        if label(actor) == "ENV_SkyDome":
            set_actor_visible(actor, False)
            broken_rows.append({"label": label(actor), "hidden": True})
    require(len(broken_rows) == 1,
            "expected exactly one broken ENV_SkyDome actor to remain hidden")
    return {
        "label_before": before_label,
        "label_after": label(working),
        "material": material.get_path_name(),
        "mesh": sphere.get_path_name(),
        "recovered_legacy": recovered,
        "component_count": len(meshes),
        "scale": [working.get_actor_scale3d().x, working.get_actor_scale3d().y,
                  working.get_actor_scale3d().z],
        "broken_geometry": broken_rows,
    }


def configure_fog(tunables: dict, deleted: list[dict]) -> tuple[object, dict]:
    found = [actor for actor in actors()
             if component(actor, unreal.ExponentialHeightFogComponent) is not None]
    fog = choose(found, ("HeightFog", "ENV_HeightFog"))
    if fog is None:
        fog = spawn(unreal.ExponentialHeightFog, "HeightFog")
    for other in found:
        if other != fog:
            destroy(other, "second_height_fog", deleted)
    fog.set_actor_label("HeightFog")
    add_tag(fog)
    cfg = tunables["fog"]
    fog_component = component(fog, unreal.ExponentialHeightFogComponent)
    readback = {}
    for name, value in (
            ("fog_density", float(cfg["density"])),
            ("start_distance", float(cfg["start_distance_m"]) * 100.0),
            ("fog_height_falloff", float(cfg["height_falloff"])),
            ("fog_max_opacity", float(cfg["max_opacity"])),
            ("fog_inscattering_luminance",
             unreal.LinearColor(*[float(v) for v in cfg["inscattering_color_linear"]]))):
        set_required(fog_component, name, value, readback)
    return fog, readback


def configure_post(tunables: dict, deleted: list[dict]) -> tuple[object, dict]:
    found = [actor for actor in actors() if isinstance(actor, unreal.PostProcessVolume)]
    post = choose(found, ("PPV_Game",))
    if post is None:
        post = spawn(unreal.PostProcessVolume, "PPV_Game")
    for other in found:
        if other != post:
            destroy(other, "remove_per_shot_or_legacy_post_process", deleted)
    post.set_actor_label("PPV_Game")
    add_tag(post)
    set_required(post, "unbound", True, {})
    set_required(post, "enabled", True, {})
    set_required(post, "priority", 100.0, {})

    # Start with a fresh struct even when adopting PPV_Game.  This makes repeated runs
    # semantically idempotent and proves no old cinematic colour-grade override survives.
    settings = unreal.PostProcessSettings()
    exposure = tunables["exposure"]
    post_cfg = tunables["post"]
    readback = {}

    def set_post(name: str, value) -> None:
        set_required(settings, "override_" + name, True, readback)
        set_required(settings, name, value, readback)

    set_post("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    set_post("auto_exposure_apply_physical_camera_exposure", True)
    set_post("auto_exposure_bias", float(exposure["compensation_stops"]))
    set_post("camera_shutter_speed", float(exposure["shutter_speed_reciprocal"]))
    set_post("camera_iso", float(exposure["iso"]))
    set_post("depth_of_field_fstop", float(exposure["aperture_fstop"]))
    set_post("bloom_intensity", float(post_cfg["bloom_intensity"]))
    set_post("vignette_intensity", float(post_cfg["vignette_intensity"]))
    set_post("motion_blur_amount", float(post_cfg["motion_blur_amount"]))
    set_post("motion_blur_max", float(post_cfg["motion_blur_max"]))
    for name in ("color_saturation", "color_contrast", "color_gamma", "color_gain"):
        set_post(name, unreal.Vector4(*[float(value) for value in post_cfg[name]]))
    post.set_editor_property("settings", settings)
    return post, readback


def remove_named_fills(deleted: list[dict]) -> None:
    for actor in list(actors()):
        folded = label(actor).lower().replace("_", "")
        if "bouncefill" in folded or "covefill" in folded:
            destroy(actor, "named_fill", deleted)


def parameter_name(value) -> str:
    for attr in ("name", "parameter_name"):
        try:
            return str(value.get_editor_property(attr))
        except Exception:
            try:
                return str(getattr(value, attr))
            except Exception:
                pass
    return str(value)


def inspect_rock_material() -> dict:
    instance = unreal.EditorAssetLibrary.load_asset(ROCK_MATERIAL)
    require(instance is not None, "MI_Rock_Island is missing")
    parent = instance.get_editor_property("parent")
    require(parent is not None, "MI_Rock_Island has no parent")
    library = unreal.MaterialEditingLibrary
    names = set()
    getter_names = (
        "get_scalar_parameter_names", "get_vector_parameter_names",
        "get_texture_parameter_names", "get_static_switch_parameter_names")
    getter_results = {}
    for getter_name in getter_names:
        getter = getattr(library, getter_name, None)
        require(callable(getter), "MaterialEditingLibrary lacks " + getter_name)
        values = [parameter_name(value) for value in getter(instance)]
        getter_results[getter_name] = sorted(values)
        names.update(values)
    forbidden = sorted(name for name in names
                       if any(token in name.lower() for token in ("emissive", "bounce", "fill")))
    require(not forbidden,
            "MI_Rock_Island exposes emissive/bounce/fill parameters: " + repr(forbidden))
    return {
        "instance": instance.get_path_name(),
        "parent": parent.get_path_name(),
        "inspection_method": "inherited parameter names; Material.expressions intentionally unused",
        "parameter_names": sorted(names),
        "by_type": getter_results,
        "forbidden_parameter_names": forbidden,
        "result": "PASS",
    }


def save_and_reopen(level) -> list[dict]:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    calls = []
    for name, callback in (
            ("save_current_level", lambda: level.save_current_level()),
            ("save_map", lambda: unreal.EditorLoadingAndSavingUtils.save_map(world, MAP))):
        result = callback()
        calls.append({"method": name, "returned": None if result is None else bool(result),
                      "ok": result is not False})
    require(all(row["ok"] for row in calls), "one or more map save calls failed")
    require(level.load_level(MAP) is not False, "L_Island did not reopen")
    return calls


def validate_after_reopen(tunables: dict) -> dict:
    current = actors()
    directionals = [actor for actor in current
                    if component(actor, unreal.DirectionalLightComponent) is not None]
    skylights = [actor for actor in current
                 if component(actor, unreal.SkyLightComponent) is not None]
    posts = [actor for actor in current if isinstance(actor, unreal.PostProcessVolume)]
    fills = [label(actor) for actor in current
             if any(token in label(actor).lower().replace("_", "")
                    for token in ("bouncefill", "covefill"))]
    generated = {label(actor): actor_tags(actor) for actor in current if TAG in actor_tags(actor)}
    required_labels = {"Sun", "Sky", "SkyDome", "HeightFog", "PPV_Game"}
    require(len(directionals) == 1 and label(directionals[0]) == "Sun",
            "reopened level does not contain exactly one Sun directional light")
    require(len(skylights) == 1 and label(skylights[0]) == "Sky",
            "reopened level does not contain exactly one Sky skylight")
    require(len(posts) == 1 and label(posts[0]) == "PPV_Game",
            "reopened level does not contain exactly one PPV_Game")
    require(not fills, "named fill actors survived reopen")
    require(required_labels.issubset(generated.keys()),
            "not every lighting actor retained gen:light after reopen")
    domes = [actor for actor in current if label(actor) == "SkyDome"]
    require(len(domes) == 1, "reopened sky sphere is not unique")
    dome = domes[0]
    mesh = component(dome, unreal.StaticMeshComponent)
    cfg = tunables["sky_dome"]
    require(mesh is not None and mesh.get_editor_property("static_mesh").get_path_name() == cfg["mesh"],
            "reopened sky uses the wrong geometry")
    scale, location = dome.get_actor_scale3d(), dome.get_actor_location()
    require(all(abs(value - float(cfg["scale"])) < 0.01 for value in (scale.x, scale.y, scale.z)),
            "reopened sky scale differs")
    require(all(abs(value - expected) < 0.01 for value, expected in
                zip((location.x, location.y, location.z), cfg["location_cm"])),
            "reopened sky location differs")
    require(mesh.get_editor_property("visible") and mesh.get_editor_property("render_in_main_pass")
            and not mesh.get_editor_property("hidden_in_game")
            and not mesh.get_editor_property("cast_shadow")
            and mesh.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
            and str(mesh.get_collision_profile_name()) == "NoCollision"
            and mesh.get_material(0).get_path_name() == SKY_MATERIAL + ".MI_Sky_Island",
            "reopened sky visibility/material/collision differs")
    perf = [label(actor) for actor in current if "gen:perf" in actor_tags(actor)]
    return {
        "actor_count": len(current),
        "directional_lights": [label(actor) for actor in directionals],
        "skylights": [label(actor) for actor in skylights],
        "post_process_volumes": [label(actor) for actor in posts],
        "named_fills": fills,
        "gen_light": generated,
        "remaining_gen_perf": perf,
        "sky_geometry_verified": True,
        "sky_mesh": cfg["mesh"],
        "sky_scale": float(cfg["scale"]),
    }


def main() -> dict:
    tunables, sun_math = load_inputs()
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(level.load_level(MAP) is not False, "could not load " + MAP)
    deleted = []
    remove_named_fills(deleted)
    sun, sun_result = configure_sun(tunables, sun_math, deleted)
    sky, sky_result = configure_sky(tunables, deleted)
    sky_dome_result = configure_sky_dome(tunables, deleted)
    fog, fog_result = configure_fog(tunables, deleted)
    post, post_result = configure_post(tunables, deleted)
    del sun, fog, post
    rock_result = inspect_rock_material()

    # One explicit request.  Real-time capture remains off; runtime/editor ticks process the
    # queued captured-scene update without turning it into a per-frame cost.
    sky_component = component(sky, unreal.SkyLightComponent)
    sky_component.recapture_sky()
    recapture_requests = 1

    save_calls = save_and_reopen(level)
    validation = validate_after_reopen(tunables)
    require(not validation["remaining_gen_perf"], "gen:perf actor remains in L_Island")
    map_file = os.path.join(PROJECT_DIR, "Content", "SeaplaneVR", "Maps", "L_Island.umap")
    csm_value = unreal.SystemLibrary.get_console_variable_int_value(
        "r.Shadow.MaxCSMResolution")
    require(csm_value == int(tunables["sun"]["csm_resolution"]),
            "r.Shadow.MaxCSMResolution readback differs from game_tunables")
    return {
        "schema_version": SCHEMA_VERSION,
        "result": "PASS",
        "ok": True,
        "map": {"package": MAP, "file": map_file, "sha256": sha256_file(map_file)},
        "inputs": {
            "tunables": TUNABLES_PATH,
            "tunables_sha256": sha256_file(TUNABLES_PATH),
            "sun_math": SUN_MATH_PATH,
            "sun_math_sha256": sha256_file(SUN_MATH_PATH),
            "script_sha256": sha256_file(os.path.abspath(__file__)),
        },
        "sun": sun_result,
        "skylight": {"component": sky_result,
                     "real_time_capture": False,
                     "recapture_requests": recapture_requests},
        "sky_dome": sky_dome_result,
        "fog": fog_result,
        "post_process": {
            "manual_ev100": float(tunables["exposure"]["ev100"]),
            "component": post_result,
        },
        "rock_material": rock_result,
        "csm_resolution_readback": csm_value,
        "deleted": deleted,
        "save": save_calls,
        "validation": validation,
    }


try:
    RESULT = main()
except Exception as exc:
    RESULT = {
        "schema_version": SCHEMA_VERSION,
        "result": "FAIL",
        "ok": False,
        "error": str(exc),
        "traceback": traceback.format_exc(),
        "inputs": {"tunables": TUNABLES_PATH, "sun_math": SUN_MATH_PATH},
    }
    write_json(EVIDENCE_PATH, RESULT)
    unreal.log_error("LIGHTING_BUILD_FAILED " + json.dumps({"error": str(exc)}, sort_keys=True))
    raise
else:
    write_json(EVIDENCE_PATH, RESULT)
    unreal.log("LIGHTING_BUILD_PASS " + json.dumps({
        "evidence": EVIDENCE_PATH,
        "bearing_deg": RESULT["sun"]["effective_bearing_deg"],
        "map_sha256": RESULT["map"]["sha256"],
    }, sort_keys=True))
    if __name__ != "__seaplane_mcp_builder__":
        unreal.SystemLibrary.quit_editor()
