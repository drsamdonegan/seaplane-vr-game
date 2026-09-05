"""Fixed, read-only production water/render probe for the Unreal MCP wrapper."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
import re
import traceback

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "unreal/SeaplaneVR"
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
SCHEMA = "production-water-visual-probe-v1"
MATERIAL_ROOT = "/Game/SeaplaneVR/Environment/Materials/"
MATERIALS = tuple(MATERIAL_ROOT + n for n in
                  ("MI_Water_Island", "MI_DeepOcean", "MI_Sand_Island", "MI_Rock_Island"))
MPC = "/Game/SeaplaneVR/Water/MPC_Water"
CVARS = {"r.AntiAliasingMethod": "int", "r.ScreenPercentage": "float",
         "r.DynamicRes.OperationMode": "int", "r.ForwardShading": "int", "r.MSAACount": "int"}
PROPERTIES = ("blend_mode", "shading_model", "two_sided", "translucency_lighting_mode",
              "translucency_pass", "refraction_method", "tangent_space_normal", "disable_depth_test",
              "output_translucent_velocity", "use_material_attributes")
OUTPUTS = ("MP_BASE_COLOR", "MP_NORMAL", "MP_OPACITY", "MP_ROUGHNESS", "MP_SPECULAR", "MP_WORLD_POSITION_OFFSET")
NODE_PROPERTIES = {
    "MaterialExpressionScalarParameter": ("parameter_name", "default_value", "use_custom_primitive_data"),
    "MaterialExpressionVectorParameter": ("parameter_name", "default_value", "use_custom_primitive_data"),
    "MaterialExpressionTextureSampleParameter2D": ("parameter_name", "texture", "sampler_type", "sampler_source"),
    "MaterialExpressionTextureSample": ("texture", "sampler_type", "sampler_source"),
    "MaterialExpressionTextureCoordinate": ("coordinate_index", "u_tiling", "v_tiling"),
    "MaterialExpressionPanner": ("speed_x", "speed_y", "const_coordinate", "fractional_part"),
    "MaterialExpressionFresnel": ("exponent", "base_reflect_fraction"),
    "MaterialExpressionTime": ("ignore_pause", "override_period", "period"),
    "MaterialExpressionCollectionParameter": ("collection", "parameter_name"),
    "MaterialExpressionWorldPosition": ("world_position_shader_offset",),
    "MaterialExpressionComponentMask": ("r", "g", "b", "a"),
    "MaterialExpressionConstant": ("r",), "MaterialExpressionConstant3Vector": ("constant",),
    "MaterialExpressionMultiply": ("const_a", "const_b"), "MaterialExpressionAdd": ("const_a", "const_b"),
    "MaterialExpressionDivide": ("const_a", "const_b"),
    "MaterialExpressionLinearInterpolate": ("const_a", "const_b", "const_alpha"),
    "MaterialExpressionPower": ("const_exponent",), "MaterialExpressionSine": ("period",),
}


def require(ok, message):
    if not ok: raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream: return hashlib.file_digest(stream, "sha256").hexdigest()


def encode(value):
    if value is None or isinstance(value, (str, bool, int)): return value
    if isinstance(value, float):
        require(math.isfinite(value), "Nonfinite native value")
        return value
    if isinstance(value, (list, tuple)): return [encode(x) for x in value]
    if isinstance(value, dict): return {str(k): encode(v) for k, v in value.items()}
    if hasattr(value, "get_path_name"): return value.get_path_name()
    if all(hasattr(value, key) for key in ("r", "g", "b", "a")):
        return [encode(float(getattr(value, key))) for key in ("r", "g", "b", "a")]
    if all(hasattr(value, key) for key in ("x", "y", "z")):
        keys = ("x", "y", "z", "w") if hasattr(value, "w") else ("x", "y", "z")
        return [encode(float(getattr(value, key))) for key in keys]
    return str(value)


def attempt(errors, label, read):
    try: return encode(read())
    except Exception as error:
        errors.append({"field": label, "error": str(error)})
        return None


def cvars(U, errors):
    result = {}
    for name, kind in CVARS.items():
        raw = attempt(errors, name + ".string", lambda: U.SystemLibrary.get_console_variable_string_value(name))
        if raw in (None, ""):
            if raw == "": errors.append({"field": name, "error": "Empty native string: numeric existence/value unverified"})
            result[name] = {"raw_string": raw, "value": None, "verified_numeric_read": False}
            continue
        def numeric():
            parsed = float(raw)
            require(math.isfinite(parsed), "Nonfinite CVar")
            value = (U.SystemLibrary.get_console_variable_int_value(name) if kind == "int"
                     else U.SystemLibrary.get_console_variable_float_value(name))
            require(abs(float(value) - parsed) <= 1e-5 * max(1., abs(parsed)), "String and typed CVar reads disagree")
            return value
        value = attempt(errors, name + ".typed", numeric)
        result[name] = {"raw_string": raw, "value": value, "verified_numeric_read": value is not None}
    return result


def properties(obj, names, errors, prefix):
    return {name: attempt(errors, prefix + "." + name, lambda n=name: obj.get_editor_property(n)) for name in names}


def transform(obj):
    t = obj.get_world_transform()
    return {"translation_cm": encode(t.translation), "rotation_xyzw": encode(t.rotation), "scale": encode(t.scale3d)}


def graph(U, material, errors):
    E = U.MaterialEditingLibrary
    result = {"material": material.get_path_name(), "settings": properties(material, PROPERTIES, errors, material.get_path_name()),
              "outputs": {}, "nodes": [], "exact_all_graph_semantics_verified": False}
    for name in OUTPUTS:
        # Only six visible enum entries. Hidden PixelDepthOffset is never queried.
        result["outputs"][name] = {
            "node": attempt(errors, name + ".node", lambda n=name: E.get_material_property_input_node(material, getattr(U.MaterialProperty, n))),
            "output": attempt(errors, name + ".output", lambda n=name: E.get_material_property_input_node_output_name(material, getattr(U.MaterialProperty, n)))}
    nodes = list(E.get_material_expressions(material))
    for node in sorted(nodes, key=lambda n: n.get_path_name()):
        key, cls = node.get_path_name(), node.get_class().get_name()
        row = {"node": key, "class": cls, "properties": properties(node, NODE_PROPERTIES.get(cls, ()), errors, key),
               "input_pin_names": attempt(errors, key + ".input_names", lambda: list(E.get_material_expression_input_names(node))),
               "output_names": attempt(errors, key + ".output_names", lambda: list(E.get_material_expression_output_names(node)))}
        inputs = list(E.get_inputs_for_material_expression(material, node))
        row["input_nodes_in_native_order"] = [encode(n) for n in inputs]
        # Native helper returns the FIRST edge for a repeated source node, so do
        # not present its output channel as an exact per-edge read in that case.
        paths = [n.get_path_name() if n else None for n in inputs]
        row["input_source_outputs"] = []
        for n, path in zip(inputs, paths):
            if n is None: value = {"node": None, "output": None, "status": "UNCONNECTED"}
            elif paths.count(path) != 1:
                value = {"node": path, "output": None, "status": "DUPLICATE_SOURCE_OUTPUT_AMBIGUOUS"}
            else:
                value = {"node": path, "output": attempt(errors, key + ".source_output." + path,
                    lambda src=n: E.get_input_node_output_name_for_material_expression(node, src)), "status": "NATIVE_HELPER_RETURN"}
            row["input_source_outputs"].append(value)
        result["nodes"].append(row)
    return result


def material(U, asset, errors, tracked, graphs, textures):
    E = U.MaterialEditingLibrary
    path = asset.get_path_name()
    row = {"path": path, "class": asset.get_class().get_name(), "parent_chain": [], "parameters": {}}
    current, visited = asset, set()
    while current:
        require(current.get_path_name() not in visited, "Material parent cycle")
        visited.add(current.get_path_name()); tracked.add(current.get_path_name())
        row["parent_chain"].append(current.get_path_name())
        if isinstance(current, U.Material):
            if current.get_path_name() not in graphs:
                graphs[current.get_path_name()] = graph(U, current, errors)
            break
        if not isinstance(current, U.MaterialInstance):
            errors.append({"field": path + ".parent", "error": "Unsupported material-interface class"}); break
        overrides = current.get_editor_property("base_property_overrides")
        row.setdefault("instance_properties", {})[current.get_path_name()] = properties(overrides,
            ("override_blend_mode", "blend_mode", "override_shading_model", "shading_model",
             "override_two_sided", "two_sided", "override_output_translucent_velocity", "output_translucent_velocity"),
            errors, current.get_path_name() + ".base_property_overrides")
        current = current.get_editor_property("parent")
    for kind in ("scalar", "vector", "texture"):
        names = list(getattr(E, "get_" + kind + "_parameter_names")(asset))
        values = {}
        for name in sorted(names, key=str):
            if isinstance(asset, U.MaterialInstanceConstant):
                getter = getattr(E, "get_material_instance_" + kind + "_parameter_value")
            elif isinstance(asset, U.Material):
                getter = getattr(E, "get_material_default_" + kind + "_parameter_value")
            else:
                errors.append({"field": path + ".parameters", "error": "Resolved parameter getter does not support this class"}); break
            value = attempt(errors, path + "." + str(name), lambda n=name, f=getter: f(asset, n))
            values[str(name)] = value
            if kind == "texture" and value:
                tracked.add(value)
                tex = U.load_asset(value)
                if tex and value not in textures:
                    textures[value] = properties(tex, ("srgb", "compression_settings", "filter", "address_x", "address_y"), errors, value)
        row["parameters"][kind] = values
    return row


def state(U, world):
    dirty = list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    editor = U.get_editor_subsystem(U.EditorActorSubsystem)
    return {"world": world.get_path_name(), "dirty_packages": sorted({p.get_path_name() for p in dirty}),
            "selection": sorted(a.get_path_name() for a in editor.get_selected_level_actors())}


def file_for(U, object_path):
    package = object_path.split(".")[0]
    if package.startswith("/Game/"): return PROJECT / "Content" / (package[6:] + ".uasset")
    if package.startswith("/Engine/"):
        return Path(U.Paths.convert_relative_path_to_full(U.Paths.engine_content_dir())) / (package[8:] + ".uasset")
    return None


def main():
    import unreal as U
    run = os.environ.get("SEAPLANE_WATER_VISUAL_RUN_ID", "")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", run), "Safe explicit run ID required")
    output = ROOT / "gates/mcp" / run / "builder.json"
    supplied = Path(os.environ.get("SEAPLANE_WATER_VISUAL_EVIDENCE", str(output))).resolve()
    require(supplied == output.resolve() and not output.exists(), "Exact fresh fixed MCP receipt required")
    report = {"schema": SCHEMA, "run_id": run, "pid": os.getpid(), "map": MAP, "ok": False,
              "result": "FAIL", "status": "FAIL", "acceptance_eligible": False, "native_scope_pass": None,
              "mutation_started": False, "observation_errors": []}
    errors = report["observation_errors"]
    try:
        require(U.is_editor() and Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve() == PROJECT.resolve(), "Wrong editor project")
        editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
        require(editor.get_game_world() is None, "PIE must be stopped")
        world = editor.get_editor_world()
        require(world and world.get_outermost().get_path_name() == MAP, "Fixed production map must already be loaded")
        before = state(U, world); report["before"] = before
        require(not before["dirty_packages"], "Clean saved map/content required")
        helper = ROOT / "scripts/game/audit_water_scope.py"
        spec = importlib.util.spec_from_file_location("_production_water_scope_readonly", helper)
        W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
        initial_files = [Path(__file__), helper, PROJECT / "Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap",
                         PROJECT / "Config/DefaultEngine.ini", PROJECT / "Config/DefaultGame.ini",
                         ROOT / "scripts/game/game_tunables.json", ROOT / "scripts/game/make_water_mpc.py",
                         PROJECT / "Source/SeaplaneVR/Private/Water/WaterSurfaceSubsystem.cpp"]
        initial_files += [PROJECT / "Content/SeaplaneVR/Environment/Materials" / (n + ".uasset") for n in
                         ("M_Water_Island", "MI_Water_Island", "M_Sand_Island", "MI_Sand_Island", "M_Rock_Island", "MI_Rock_Island", "MI_DeepOcean")]
        initial_files.append(PROJECT / "Content/SeaplaneVR/Water/MPC_Water.uasset")
        source_hashes = {str(p): sha(p) for p in initial_files}
        observed = W.collect(U, world); report["actor_component_observation"] = observed
        report["cvars_before"] = cvars(U, errors)
        actors = {a.get_path_name(): a for a in U.GameplayStatics.get_all_actors_of_class(world, U.Actor)}
        consumers = [r for r in observed["components"] if r["actor_label"] in ("GEN_Sea", "GEN_DeepOcean")
                     or any(p and p.split(".")[0] in MATERIALS for p in r["material_paths"])]
        report["water_and_substrate_consumers"] = consumers
        report["sea_component_details"] = {}
        selected_materials = set(MATERIALS)
        for row in consumers:
            if row["actor_label"] not in ("GEN_Sea", "GEN_DeepOcean"): continue
            actor = actors[row["actor"]]
            parts = {c.get_path_name(): c for c in actor.get_components_by_class(U.StaticMeshComponent)}
            component = parts.get(row["component"])
            if not component: continue
            report["sea_component_details"][row["component"]] = {
                "world_transform": attempt(errors, row["component"] + ".transform", lambda c=component: transform(c)),
                "override_materials": attempt(errors, row["component"] + ".overrides", lambda c=component: list(c.get_editor_property("override_materials")))}
            selected_materials.update(p.split(".")[0] for p in row["material_paths"] if p)
        tracked, graphs, textures, materials = set(), {}, {}, {}
        for path in sorted(selected_materials):
            asset = U.load_asset(path)
            if asset is None:
                errors.append({"field": path, "error": "Material asset missing"}); continue
            try: materials[asset.get_path_name()] = material(U, asset, errors, tracked, graphs, textures)
            except Exception as error: errors.append({"field": path, "error": str(error)})
        report.update(materials=materials, graphs=graphs, textures=textures)
        collection = U.load_asset(MPC); tracked.add(MPC)
        if collection:
            report["mpc"] = {"path": MPC, "scalar_defaults": {}, "vector_defaults": {}, "world_values": {}}
            for kind in ("scalar", "vector"):
                params = list(collection.get_editor_property(kind + "_parameters"))
                getter = getattr(U.MaterialLibrary, "get_" + kind + "_parameter_value")
                for p in params:
                    name = p.get_editor_property("parameter_name")
                    report["mpc"][kind + "_defaults"][str(name)] = encode(p.get_editor_property("default_value"))
                    report["mpc"]["world_values"][str(name)] = attempt(errors, MPC + "." + str(name), lambda n=name, f=getter: f(world, collection, n))
        else: errors.append({"field": MPC, "error": "MPC missing"})
        def provider():
            matches = [s for s in U.ObjectIterator(U.WaterSurfaceSubsystem) if s.get_outer() == world]
            require(len(matches) == 1, "Unique existing world-owned water subsystem required")
            p = matches[0].get_active_provider_object()
            return {"object": encode(p), "class": p.get_class().get_path_name() if p else None,
                    "sea_level_cm": encode(p.get_editor_property("sea_level_cm")) if isinstance(p, U.FlatWaterProvider) else None,
                    "completed_physics_or_shader_parity_verified": False}
        report["active_provider"] = attempt(errors, "active_provider", provider)
        assets = {}
        for path in sorted(tracked):
            file = file_for(U, path)
            if file and file.is_file(): assets[str(file)] = sha(file)
            else: errors.append({"field": path + ".package_hash", "error": "Package file unavailable or non-Game/Engine mount"})
        report["observed_asset_file_sha256"] = assets
        report["cvars_after"] = cvars(U, errors)
        report["after"] = state(U, world)
        require(before == report["after"] and observed == W.collect(U, world), "World/selection/dirty/component observations changed")
        require(report["cvars_before"] == report["cvars_after"], "Render CVar values changed during probe")
        require(source_hashes == {str(p): sha(p) for p in initial_files}, "Bound source/config/map bytes changed")
        require(assets == {p: sha(p) for p in assets}, "Observed material/texture/MPC bytes changed")
        report.update(ok=True, result="READ_ONLY_OBSERVATIONS_COLLECTED", status="PARTIAL" if errors or observed["enumeration_errors"] else "COMPLETE_EXPOSED_FIELDS",
                      engine_version=U.SystemLibrary.get_engine_version(), input_sha256=source_hashes,
                      observed_state_unchanged=True, source_inputs_unchanged=True,
                      limits=["Read-only editor diagnostics, not pixel, compiled shader, viewport AA or runtime scope acceptance.",
                              "CVars are process values; per-viewport overrides/dynamic effective resolution remain unmeasured.",
                              "IsRegistered is unexposed; all scope acceptance remains with the native null-mode subsystem.",
                              "Graph records include named properties and native edges, not all serialized hidden inputs or shader permutations.",
                              "Resolved parameter getters use the global association; layered parameter associations are not exhaustively attested.",
                              "MPC world getters may initialize transient instance cache; no collection default or persisted asset is written.",
                              "No compile, asset/map/config write, render-state setter, console command or scene load was invoked."])
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes((json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
