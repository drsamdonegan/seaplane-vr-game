"""Fixed production-instance surface helper; call only inside root's MCP recipe.

No top-level Unreal import, caller paths, mesh edits or world save. The wrapper
owns exact predecessor/package hashes, complete world preservation, backup,
save/reload and fresh-process audit. See docs/look/AIRCRAFT_SURFACE_RECIPE.md.
"""
from pathlib import Path
import hashlib
import json

SCHEMA = "production-aircraft-surfaces-v1"
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
DEST = "/Game/SeaplaneVR/Aircraft/SurfaceLook_V1"
PROFILE = "scripts/game/aircraft_profiles/s21_l1_recovered.json"
PROFILE_SHA = "ac0db1d3bc4160d54ae358e22703049a551b58a1d78227c894b7ee3ad88f8711"
PAINT = ("AileronL", "AileronR", "Elevator", "Fin", "Hull", "Nacelle", "Rudder", "Stabiliser", "Wing")
CLOSE = ("CockpitWell", "Panel", "Seat", "Stick", "Throttle")
MATERIALS = {
    "RedPaint": {"BaseColor": [.60, .006, .009], "Metallic": 0., "Roughness": .26, "Specular": .5},
    "ClearGlass": {"BaseColor": [.02, .035, .045], "Metallic": 0., "Roughness": .08, "Specular": .5, "Opacity": .06},
}
FORBIDDEN_PROPERTIES = ("MP_EMISSIVE_COLOR", "MP_NORMAL", "MP_WORLD_POSITION_OFFSET", "MP_OPACITY_MASK",
                        "MP_REFRACTION", "MP_SUBSURFACE_COLOR")


def require(value, message):
    if not value:
        raise ValueError(message)


def material_path(role):
    require(role in MATERIALS, "Unknown fixed surface role")
    return DEST + "/M_S21_" + role


def identity():
    value = {"schema": SCHEMA, "materials": MATERIALS, "paint": PAINT, "glass": "Windscreen",
             "settings": "DefaultLit;opaque-paint;translucent-surface-forward-glass;single-sided;beforeDOF;no-refraction"}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def plan(root):
    path = Path(root) / PROFILE
    require(hashlib.sha256(path.read_bytes()).hexdigest() == PROFILE_SHA, "Recovered source profile changed")
    source = json.loads(path.read_text(encoding="utf-8-sig"))
    paint = sorted(n for n, r in source["meshes"].items()
                   if n not in CLOSE and r["material_triangles"].get("M_S21_Paint", 0) > 0)
    require(paint == list(PAINT), "Original exterior paint scope changed")
    expected = {}
    for name in source["meshes"]:
        mesh = source["destination"] + "/" + source["asset_names"][name]
        if name == "Hull": mesh = "/Game/SeaplaneVR/Aircraft/Journey/SM_S21_JourneyHull"
        if name in CLOSE: mesh = "/Game/SeaplaneVR/Aircraft/CockpitClose_V1/" + name
        expected[name] = mesh
    assignments = []
    for name in (*PAINT, "Windscreen"):
        old = "M_S21_Glass" if name == "Windscreen" else "M_S21_Paint"
        require(source["meshes"][name]["source_material_slots"] == [old]
                and source["meshes"][name]["sections"] == 1, "Expected one exact material slot")
        role = "ClearGlass" if name == "Windscreen" else "RedPaint"
        assignments.append({"part": name, "slot": 0, "old_material": source["destination"] + "/" + old,
                            "slot_name": old, "role": role, "new_material": material_path(role)})
    return {"schema": SCHEMA, "map": MAP, "authored_sha256": identity(), "acceptance_eligible": False,
            "expected_meshes": expected, "assignments": assignments, "materials": MATERIALS,
            "protected_close_parts": list(CLOSE), "modified_mesh_packages": 0}


def properties(U, role):
    result = {"blend_mode": U.BlendMode.BLEND_OPAQUE, "shading_model": U.MaterialShadingModel.MSM_DEFAULT_LIT,
              "two_sided": False, "use_material_attributes": False, "tangent_space_normal": True,
              "disable_depth_test": False, "refraction_method": U.RefractionMode.RM_NONE}
    if role == "ClearGlass":
        result.update(blend_mode=U.BlendMode.BLEND_TRANSLUCENT,
                      translucency_lighting_mode=U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,
                      translucency_pass=U.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    return result


def inputs(U):
    return {name: getattr(U.MaterialProperty, key) for name, key in (
        ("BaseColor", "MP_BASE_COLOR"), ("Metallic", "MP_METALLIC"), ("Roughness", "MP_ROUGHNESS"),
        ("Specular", "MP_SPECULAR"), ("Opacity", "MP_OPACITY"))}


def enum_preflight(U):
    # Resolve every enum used by either material before any graph is created.
    # SceneTypes.h marks MP_PixelDepthOffset Hidden; numeric enum casts cannot
    # recover it because PyWrapperEnum only casts entries exported to Python.
    inputs(U)
    for role in MATERIALS: properties(U, role)
    for name in FORBIDDEN_PROPERTIES: getattr(U.MaterialProperty, name)


def verify_material(U, material, role):
    require(isinstance(material, U.Material), "Owned root Material required")
    E = U.MaterialEditingLibrary
    for key, value in properties(U, role).items():
        require(material.get_editor_property(key) == value, "Material setting differs: " + key)
    nodes = list(E.get_material_expressions(material))
    require(len(nodes) == len(MATERIALS[role]), "Unexpected material expression count")
    result = {}
    for name, value in MATERIALS[role].items():
        node = E.get_material_property_input_node(material, inputs(U)[name])
        cls = U.MaterialExpressionVectorParameter if name == "BaseColor" else U.MaterialExpressionScalarParameter
        require(node in nodes and isinstance(node, cls) and str(node.get_editor_property("parameter_name")) == name
                and node.get_editor_property("desc") == SCHEMA + ":" + name
                and not node.get_editor_property("use_custom_primitive_data"), "Wrong material input: " + name)
        outputs = list(E.get_material_expression_output_names(node))
        require(outputs and E.get_material_property_input_node_output_name(material, inputs(U)[name]) == outputs[0]
                and (name != "BaseColor" or outputs[0] == "RGB"), "Wrong material output channel")
        actual = node.get_editor_property("default_value")
        actual = [float(actual.r), float(actual.g), float(actual.b), float(actual.a)] if name == "BaseColor" else [float(actual)]
        wanted = value + [1.] if name == "BaseColor" else [value]
        require(len(actual) == len(wanted) and max(abs(a-b) for a,b in zip(actual,wanted)) < 1e-6, "Material value differs")
        result[name] = actual
    for key in FORBIDDEN_PROPERTIES:
        require(E.get_material_property_input_node(material, getattr(U.MaterialProperty, key)) is None, "Unexpected shader output: " + key)
    if role == "RedPaint": require(E.get_material_property_input_node(material, U.MaterialProperty.MP_OPACITY) is None, "Unexpected paint opacity")
    # This is a construction/persistence proof, NOT a queried hidden input.
    # Fresh FExpressionInput/FMaterialInput initialize nullptr/UseConstant=0/0;
    # build_material connects only inputs(U)'s five visible properties. The fixed
    # wrapper must bind the AUTHOR source and exact saved material bytes before
    # APPLY/AUDIT. Exact node counts alone cannot exclude a hidden extra edge in
    # an arbitrary material, so this helper is not standalone provenance proof.
    result["pixel_depth_offset_absence"] = {
        "native_input_query_performed": False,
        "method": "fresh_fixed_graph_construction_plus_author_saved_package_hash",
        "fresh_input_default": {"expression": None, "use_constant": False, "constant": 0.0},
        "requires_matching_author_package_bytes": True}
    stats = E.get_statistics(material)  # Installed UE implementation waits for compilation.
    result["shader_statistics"] = {k: int(stats.get_editor_property(k)) for k in
        ("num_vertex_shader_instructions", "num_pixel_shader_instructions", "num_samplers")}
    require(result["shader_statistics"]["num_vertex_shader_instructions"] > 0
            and result["shader_statistics"]["num_pixel_shader_instructions"] > 0, "Completed shader statistics required")
    return result


def build_material(U, material, role):
    E = U.MaterialEditingLibrary
    require(not list(E.get_material_expressions(material)), "Material authoring requires an empty owned graph")
    for key, value in properties(U, role).items(): material.set_editor_property(key, value)
    for index, (name, value) in enumerate(MATERIALS[role].items()):
        cls = U.MaterialExpressionVectorParameter if name == "BaseColor" else U.MaterialExpressionScalarParameter
        node = E.create_material_expression(material, cls, -400, index * 150)
        require(node is not None, "Material node creation failed")
        node.set_editor_property("parameter_name", U.Name(name))
        node.set_editor_property("default_value", U.LinearColor(*value, 1) if name == "BaseColor" else value)
        node.set_editor_property("desc", SCHEMA + ":" + name)
        require(E.connect_material_property(node, "RGB" if name == "BaseColor" else "", inputs(U)[name]), "Material connection failed")
    errors = E.recompile_material(material)
    require(errors is not None and not list(errors), "Material compilation failed: " + str(errors))
    return verify_material(U, material, role)


def create_materials(U):
    """Exactly two new owned packages. No existing or partial folder is rewritten."""
    content = Path(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()))
    destination = content / DEST[6:]
    require(not destination.exists() or not any(destination.rglob("*")), "Retained destination files require inspection")
    require(not list(U.EditorAssetLibrary.list_assets(DEST, True, False)), "Surface destination must be empty; inspect retained partials")
    # Check enum/property/graph compatibility before the first persistent change.
    enum_preflight(U)
    for role in MATERIALS: build_material(U, U.new_object(U.Material), role)
    result = {}
    for role in MATERIALS:
        asset = U.AssetToolsHelpers.get_asset_tools().create_asset("M_S21_" + role, DEST, U.Material, U.MaterialFactoryNew())
        require(asset is not None, "Failed to create owned material")
        result[role] = build_material(U, asset, role)
        U.EditorAssetLibrary.set_metadata_tag(asset, "SeaplaneVR.SurfaceSchema", SCHEMA)
        U.EditorAssetLibrary.set_metadata_tag(asset, "SeaplaneVR.SurfaceAuthoredSha256", identity())
        require(U.EditorAssetLibrary.save_loaded_asset(asset, False), "Owned material save failed")
    verify_materials(U)
    return result


def verify_materials(U):
    paths = [str(p).split(".")[0] for p in U.EditorAssetLibrary.list_assets(DEST, True, False)]
    require(len(paths) == 2 and set(paths) == {material_path(r) for r in MATERIALS}, "Exact two owned materials required")
    result = {}
    for role in MATERIALS:
        material = U.load_asset(material_path(role))
        require(material is not None and U.EditorAssetLibrary.get_metadata_tag(material, "SeaplaneVR.SurfaceSchema") == SCHEMA
                and U.EditorAssetLibrary.get_metadata_tag(material, "SeaplaneVR.SurfaceAuthoredSha256") == identity(), "Material ownership differs")
        result[role] = verify_material(U, material, role)
    return result


def scope(U, aircraft, root, assigned=False):
    p = plan(root)
    require(isinstance(aircraft, U.SeaplaneJourneyAircraft) and aircraft.get_outermost().get_path_name() == MAP
            and [str(t) for t in aircraft.get_editor_property("tags")] == ["navruntime:aircraft"], "Fixed production aircraft required")
    components = {c.get_path_name(): c for c in aircraft.get_components_by_class(U.StaticMeshComponent)}
    parts = {}
    for c in components.values():
        tags = [str(t) for t in c.get_editor_property("component_tags") if str(t).startswith("seaplane-part:")]
        if not tags: continue
        require(len(tags) == 1 and tags[0][14:] not in parts and "TRASH_" not in c.get_path_name(), "Ambiguous/stale canonical part")
        parts[tags[0][14:]] = c
    require(set(parts) == set(p["expected_meshes"]) and len(parts) == 28, "Exact 28 canonical parts required")
    for name, path in p["expected_meshes"].items():
        mesh = parts[name].get_editor_property("static_mesh")
        require(mesh is not None and mesh.get_path_name().split(".")[0] == path, "Current mesh differs: " + name)
    selected = {}
    for row in p["assignments"]:
        c = parts[row["part"]]
        slots = list(c.get_editor_property("static_mesh").get_editor_property("static_materials"))
        require(c.get_owner() == aircraft and len(slots) == c.get_num_materials() == 1
                and str(slots[0].get_editor_property("material_slot_name")) == row["slot_name"], "Exact single-slot component required")
        expected = row["new_material" if assigned else "old_material"]
        require(c.get_material(0) is not None and c.get_material(0).get_path_name().split(".")[0] == expected, "Effective material differs")
        overrides = list(c.get_editor_property("override_materials"))
        require((len(overrides) == 1 and overrides[0] == c.get_material(0)) if assigned else not overrides, "Unexpected material override state")
        body = c.get_editor_property("body_instance")
        require(c.get_collision_enabled() == U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics()
                and not body.get_editor_property("simulate_physics") and not body.get_editor_property("auto_weld"), "Selected part is physical")
        selected[row["part"]] = c
    return selected


def apply_overrides(U, aircraft, root):
    """One caller-approved map transaction; caller must preserve/save/reload/audit."""
    selected = scope(U, aircraft, root, False)
    verify_materials(U)
    rows = []
    for row in plan(root)["assignments"]:
        component = selected[row["part"]]
        component.modify(True)  # No SCS property notification or actor reconstruction.
        component.set_material(0, U.load_asset(row["new_material"]))  # Native return is void.
        rows.append({**row, "component": component.get_path_name()})
    scope(U, aircraft, root, True)
    return rows
