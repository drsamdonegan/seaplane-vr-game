"""Fixed MCP recipe: three source PNGs, one local-projection master and gangway MI."""
from pathlib import Path
from datetime import datetime, timezone
import importlib.util
import json
import math
import os
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("dock_wood_contract", HERE / "dock_wood_profile.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
require = C.require
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
DEST_DIR = ROOT / "unreal/SeaplaneVR/Content" / C.DEST[6:]
MODE = os.environ.get("SEAPLANE_DOCK_WOOD_MODE", "PREFLIGHT").upper()
EVIDENCE = Path(os.environ.get("SEAPLANE_DOCK_WOOD_EVIDENCE", ROOT / "gates/dock_wood.json"))
WANTED = {C.MASTER, C.GANGWAY} | {r["name"] for r in C.TEXTURES.values()}
# Native defaults are kept separate from settings the Python recipe actually proves.
# CompressionNone/NoCompression are UPROPERTY() without Edit/Blueprint visibility;
# even their raw C++ names are denied by PropertyAccessUtil, not just missing aliases.
NATIVE_DEFAULT_ONLY = {
    "Texture.CompressionNone": {"expected_native_default": False,
        "source": "Texture.cpp:172 initializes false; EditorFactories.cpp:4064 copies fresh TextureFactory.NoCompression",
        "saved_value_and_pixel_format_readback": "UNVERIFIED; not exposed by the current Python recipe"},
    "TextureFactory.NoCompression": {"expected_native_default": False,
        "source": "TextureFactory.h:52 UPROPERTY() bitfield; fresh UObject initialization, no reused factory/import settings",
        "python_read_or_write": False},
    "TextureFactory.ColorSpaceMode": {"expected_native_default": "Auto",
        "source": "EditorFactories.cpp:2847; only chooses Texture.SRGB, which this recipe explicitly writes/readbacks",
        "python_read_or_write": False}}


def package(name):
    return C.DEST + "/" + name


def put(obj, key, value):
    obj.get_editor_property(key)  # Check the installed reflected name before writing it.
    obj.set_editor_property(key, value)
    require(obj.get_editor_property(key) == value, "reflected write/read differs: " + key)


def dirty():
    return [p.get_path_name() for p in list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
            + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())]


def protected():
    base = ROOT / "unreal/SeaplaneVR/Content"
    files = {p.relative_to(ROOT).as_posix(): C.sha(p) for p in sorted(base.rglob("*"))
             if p.is_file() and p.suffix in (".uasset", ".umap") and not p.is_relative_to(DEST_DIR)}
    require(files, "populated canonical Content is required")
    return files


def inventory():
    files = {p.relative_to(DEST_DIR).as_posix(): C.sha(p) for p in DEST_DIR.rglob("*") if p.is_file()}
    assets = [str(p).split(".", 1)[0] for p in EAL.list_assets(C.DEST, True, False)]
    require(len(assets) == len(set(assets)), "duplicate destination asset identity")
    return files, sorted(assets)


def texture_props(role):
    row = C.TEXTURES[role]
    props = {"srgb": row["srgb"], "compression_settings": getattr(unreal.TextureCompressionSettings, row["compression"]),
        "lod_group": getattr(unreal.TextureGroup, row["group"]), "lod_bias": 0, "max_texture_size": 0,
        "mip_gen_settings": unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE,
        "filter": unreal.TextureFilter.TF_DEFAULT, "address_x": unreal.TextureAddress.TA_WRAP,
        "address_y": unreal.TextureAddress.TA_WRAP, "flip_green_channel": False, "never_stream": False,
        "compression_no_alpha": True, "use_legacy_gamma": False,
        "adjust_brightness": 1.0, "adjust_brightness_curve": 1.0, "adjust_saturation": 1.0,
        "adjust_rgb_curve": 1.0, "adjust_vibrance": 0.0, "adjust_hue": 0.0,
        "adjust_min_alpha": 0.0, "adjust_max_alpha": 1.0}
    if role == "Normal":
        props["normalize_normals"] = True
    return props


def set_texture(texture, role):
    require(isinstance(texture, unreal.Texture2D), "expected ordinary Texture2D")
    for key,value in texture_props(role).items():
        put(texture, key, value)
    texture.set_virtual_texture_streaming(False)
    require(texture.get_editor_property("virtual_texture_streaming") is False, "VT unexpectedly enabled")


def finish_texture_compilation():
    # TextureCompiler.cpp:26 and AsyncCompilationHelpers.cpp:386 register this
    # synchronous command. GetSizeX alone may return an async placeholder.
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    require(world is not None, "editor world required for native texture compilation drain")
    unreal.SystemLibrary.execute_console_command(world, "Editor.AsyncTextureCompilationFinishAll")


def verify_texture(texture, role, persisted=True):
    require(isinstance(texture, unreal.Texture2D), "texture class differs")
    facts = {}
    for key,value in texture_props(role).items():
        actual = texture.get_editor_property(key)
        require(actual == value, "texture setting differs: " + role + "." + key)
        facts[key] = actual if isinstance(actual, (str, bool, int, float)) else str(actual)
    require(texture.get_editor_property("virtual_texture_streaming") is False, "VT unexpectedly enabled")
    if persisted:
        row = C.TEXTURES[role]
        require(texture.get_path_name() == package(row["name"]) + "." + row["name"], "texture identity differs")
        facts["size"] = [texture.blueprint_get_size_x(), texture.blueprint_get_size_y()]
        require(facts["size"] == [4096,4096], "texture imported size differs")
        filenames = list(texture.get_editor_property("asset_import_data").extract_filenames())
        require(len(filenames) == 1 and Path(filenames[0]).resolve() == (ROOT / C.SOURCE / row["file"]).resolve(), "wrong texture import source")
        facts["source_file"] = filenames[0]
    return facts


def material_props():
    return {"blend_mode": unreal.BlendMode.BLEND_OPAQUE, "shading_model": unreal.MaterialShadingModel.MSM_DEFAULT_LIT,
            "two_sided": False, "use_material_attributes": False, "tangent_space_normal": False}


def graph_spec(textures):
    # Native position/vector transforms keep movement and normal space consistent.
    # The only world-position node is camera relative and immediately converted to local.
    P = unreal.MaterialPositionTransformSource
    S = unreal.MaterialVectorCoordTransformSource
    D = unreal.MaterialVectorCoordTransform
    nodes = {
        "CameraRelativePosition": (unreal.MaterialExpressionWorldPosition, {"world_position_shader_offset": unreal.WorldPositionIncludedOffsets.WPT_CAMERA_RELATIVE_NO_OFFSETS}),
        "LocalPosition": (unreal.MaterialExpressionTransformPosition, {"transform_source_type": P.TRANSFORMPOSSOURCE_TRANSLATED_WORLD, "transform_type": P.TRANSFORMPOSSOURCE_LOCAL}),
        "GeometricNormal": (unreal.MaterialExpressionVertexNormalWS, {}),
        "LocalNormal": (unreal.MaterialExpressionTransform, {"transform_source_type": S.TRANSFORMSOURCE_WORLD, "transform_type": D.TRANSFORM_LOCAL}),
        "Grain": (unreal.MaterialExpressionScalarParameter, {"parameter_name": unreal.Name("DeckGrainAlongX"), "default_value": 1.0, "use_custom_primitive_data": False}),
        "UV": (unreal.MaterialExpressionCustom, {"code": C.UV_HLSL, "output_type": unreal.CustomMaterialOutputType.CMOT_FLOAT2}),
        "LocalMappedNormal": (unreal.MaterialExpressionCustom, {"code": C.NORMAL_HLSL, "output_type": unreal.CustomMaterialOutputType.CMOT_FLOAT3}),
        "WorldNormal": (unreal.MaterialExpressionTransform, {"transform_source_type": S.TRANSFORMSOURCE_LOCAL, "transform_type": D.TRANSFORM_WORLD}),
        "NormalizedWorldNormal": (unreal.MaterialExpressionNormalize, {})}
    for role,row in C.TEXTURES.items():
        nodes[role] = (unreal.MaterialExpressionTextureSample, {"texture": textures[role],
            "sampler_type": getattr(unreal.MaterialSamplerType, row["sampler"]),
            "sampler_source": unreal.SamplerSourceMode.SSM_FROM_TEXTURE_ASSET,
            "mip_value_mode": unreal.TextureMipValueMode.TMVM_NONE, "automatic_view_mip_bias": False,
            "const_coordinate": 0})
    return nodes


CUSTOM_INPUTS = {"UV": ("LocalPositionCm", "LocalNormal", "DeckGrainAlongX"),
                 "LocalMappedNormal": ("DecodedNormal", "LocalNormal", "DeckGrainAlongX")}
LINKS = [
    ("CameraRelativePosition", "", "LocalPosition", ""), ("GeometricNormal", "", "LocalNormal", ""),
    ("LocalPosition", "", "UV", "LocalPositionCm"), ("LocalNormal", "", "UV", "LocalNormal"),
    ("Grain", "", "UV", "DeckGrainAlongX"),
    ("UV", "", "BaseColor", "UVs"), ("UV", "", "Normal", "UVs"), ("UV", "", "ARM", "UVs"),
    ("Normal", "RGB", "LocalMappedNormal", "DecodedNormal"), ("LocalNormal", "", "LocalMappedNormal", "LocalNormal"),
    ("Grain", "", "LocalMappedNormal", "DeckGrainAlongX"),
    ("LocalMappedNormal", "", "WorldNormal", ""), ("WorldNormal", "", "NormalizedWorldNormal", "")]
OUTPUTS = [("BaseColor", "RGB", "MP_BASE_COLOR"), ("ARM", "R", "MP_AMBIENT_OCCLUSION"),
           ("ARM", "G", "MP_ROUGHNESS"), ("ARM", "B", "MP_METALLIC"),
           ("NormalizedWorldNormal", "", "MP_NORMAL")]


def compiled_statistics(material):
    # MaterialEditingLibrary.cpp:2123-2127 submits missing jobs and calls
    # FMaterialResource::FinishCompilation. RecompileMaterial's error array alone
    # may precede async completion; unavailable instruction evidence is a refusal.
    stats = MEL.get_statistics(material)
    values = {key: int(stats.get_editor_property(key)) for key in (
        "num_vertex_shader_instructions", "num_pixel_shader_instructions", "num_samplers",
        "num_vertex_texture_samples", "num_pixel_texture_samples", "num_virtual_texture_samples")}
    require(values["num_vertex_shader_instructions"] > 0 and values["num_pixel_shader_instructions"] > 0,
            "completed native shader instruction evidence missing: " + str(values))
    return values


def build_material(material, textures):
    for key,value in material_props().items():
        put(material, key, value)
    nodes = {}
    for name,(cls,props) in graph_spec(textures).items():
        node = MEL.create_material_expression(material, cls, -1200 + 200*(len(nodes)%5), 180*(len(nodes)//5))
        require(node is not None, "could not create native node " + name)
        put(node, "desc", "DockWood_v1:" + name)
        for key,value in props.items():
            put(node, key, value)
        if name in CUSTOM_INPUTS:
            inputs = []
            for key in CUSTOM_INPUTS[name]:
                value = unreal.CustomInput()
                put(value, "input_name", unreal.Name(key))
                inputs.append(value)
            node.set_editor_property("inputs", inputs)
            require([str(v.get_editor_property("input_name")) for v in node.get_editor_property("inputs")] == list(CUSTOM_INPUTS[name]), "Custom input names differ")
        nodes[name] = node
    for source,output,dest,port in LINKS:
        # MEL resolves the graph's shortened public name, not GetInputName's raw
        # native Coordinates spelling (MaterialGraphNode.cpp:602-604 -> UVs).
        names = list(MEL.get_material_expression_input_names(nodes[dest]))
        require(not port or names.count(port) == 1, "native input pin missing/ambiguous: " + dest + "." + port + "; actual=" + str(names))
        require(MEL.connect_material_expressions(nodes[source], output, nodes[dest], port), "native connection failed: " + source + "->" + dest + "." + port)
    for source,output,prop in OUTPUTS:
        require(MEL.connect_material_property(nodes[source], output, getattr(unreal.MaterialProperty, prop)), "native material output failed: " + prop)
    errors = MEL.recompile_material(material)
    require(errors is not None and not list(errors), "native material compiler errors: " + str(errors))
    return verify_material(material, textures)


def verify_material(material, textures):
    require(isinstance(material, unreal.Material), "master must be Material")
    for key,value in material_props().items():
        require(material.get_editor_property(key) == value, "material space/property differs: " + key)
    actual = list(MEL.get_material_expressions(material))
    nodes = {node.get_editor_property("desc"): node for node in actual}
    expected = graph_spec(textures)
    require(len(nodes) == len(actual) == len(expected) and set(nodes) == {"DockWood_v1:" + n for n in expected}, "graph node inventory differs")
    nodes = {name:nodes["DockWood_v1:" + name] for name in expected}
    for name,(cls,props) in expected.items():
        node = nodes[name]
        require(isinstance(node, cls), "graph node class differs: " + name)
        for key,value in props.items():
            require(node.get_editor_property(key) == value, "graph property differs: " + name + "." + key)
        wanted = [nodes[source] for source,output,dest,port in LINKS if dest == name]
        connected = [n for n in MEL.get_inputs_for_material_expression(material, node) if n is not None]
        require(connected == wanted, "graph input sources/order differs: " + name)
        if name in CUSTOM_INPUTS:
            require(list(MEL.get_material_expression_input_names(node)) == list(CUSTOM_INPUTS[name]), "Custom input schema differs")
            require(not list(node.get_editor_property("additional_outputs")) and not list(node.get_editor_property("additional_defines"))
                    and not list(node.get_editor_property("include_file_paths")), "unexpected Custom extensions")
    for source,output,dest,port in LINKS:
        names = list(MEL.get_material_expression_input_names(nodes[dest]))
        require(not port or names.count(port) == 1, "saved graph public input pin differs: " + dest + "." + port)
        # Every pair is unique; the native API reads the actual OutputIndex used.
        got = MEL.get_input_node_output_name_for_material_expression(nodes[dest], nodes[source])
        expected_output = output or list(MEL.get_material_expression_output_names(nodes[source]))[0]
        require(got == expected_output, "graph edge output channel differs: " + source + "->" + dest)
    for source,output,prop_name in OUTPUTS:
        prop = getattr(unreal.MaterialProperty, prop_name)
        require(MEL.get_material_property_input_node(material, prop) == nodes[source], "material output node differs: " + prop_name)
        expected_output = output or list(MEL.get_material_expression_output_names(nodes[source]))[0]
        require(MEL.get_material_property_input_node_output_name(material, prop) == expected_output, "material output channel differs: " + prop_name)
    for prop in (unreal.MaterialProperty.MP_EMISSIVE_COLOR, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET,
                 unreal.MaterialProperty.MP_OPACITY, unreal.MaterialProperty.MP_OPACITY_MASK):
        require(MEL.get_material_property_input_node(material, prop) is None, "unexpected material output")
    require([str(n) for n in MEL.get_scalar_parameter_names(material)] == ["DeckGrainAlongX"], "unexpected material parameters")
    return {"nodes": len(nodes), "connections": len(LINKS), "outputs": OUTPUTS, "tile_cm": 150,
            "native_public_input_names": {name: list(MEL.get_material_expression_input_names(node)) for name,node in nodes.items()},
            "tangent_space_normal": False, "absolute_world_projection": False, "texture_fetches_per_pixel": 3,
            "completed_shader_statistics": compiled_statistics(material),
            "dominant_axis_seams": "requires visual review", "shader_compile_runtime_cost": "UNVERIFIED"}


def build_instance(instance, master):
    MEL.set_material_instance_parent(instance, master)
    # UE5.8 MaterialEditingLibrary.cpp:1485 writes and updates the instance but
    # returns its unchanged false local. Verify the actual value/override below.
    MEL.set_material_instance_scalar_parameter_value(instance, unreal.Name("DeckGrainAlongX"), 0.0)
    MEL.update_material_instance(instance)
    return verify_instance(instance, master)


# UE5.8 MaterialInstanceBasePropertyOverrides.h: every reflected field, using
# native names (PyWrapperStructMetaData falls back to the original FName).
BASE_OVERRIDE_FLAGS = (
    'bOverride_OpacityMaskClipValue', 'bOverride_BlendMode', 'bOverride_ShadingModel',
    'bOverride_DitheredLODTransition', 'bOverride_CastDynamicShadowAsMasked',
    'bOverride_TwoSided', 'bOverride_bIsThinSurface', 'bOverride_OutputTranslucentVelocity',
    'bOverride_bHasPixelAnimation', 'bOverride_bEnableTessellation',
    'bOverride_DisplacementScaling', 'bOverride_bEnableDisplacementFade',
    'bOverride_DisplacementFadeRange', 'bOverride_MaxWorldPositionOffsetDisplacement',
    'bOverride_CompatibleWithLumenCardSharing', 'bOverride_UsageFlags')
BASE_VALUE_FIELDS = (
    'TwoSided', 'bIsThinSurface', 'DitheredLODTransition', 'bCastDynamicShadowAsMasked',
    'bOutputTranslucentVelocity', 'bHasPixelAnimation', 'bEnableTessellation',
    'bEnableDisplacementFade', 'bCompatibleWithLumenCardSharing', 'BlendMode',
    'ShadingModel', 'OpacityMaskClipValue', 'MaxWorldPositionOffsetDisplacement', 'UsageFlags')
BASE_NESTED_FIELDS = {'DisplacementScaling': ('Magnitude', 'Center'),
                      'DisplacementFadeRange': ('StartSizePixels', 'EndSizePixels')}


def base_property_values(value):
    result = {}
    for name in BASE_OVERRIDE_FLAGS + BASE_VALUE_FIELDS:
        field = value.get_editor_property(name)
        if name in ('BlendMode', 'ShadingModel'):
            field = str(field)
        elif isinstance(field, float):
            require(math.isfinite(field), 'Nonfinite material base property: ' + name)
        else:
            require(isinstance(field, (bool, int)), 'Unexpected material base property type: ' + name)
        result[name] = field
    for name, children in BASE_NESTED_FIELDS.items():
        nested = value.get_editor_property(name)
        result[name] = {key: float(nested.get_editor_property(key)) for key in children}
        require(all(math.isfinite(v) for v in result[name].values()), 'Nonfinite nested material base property: ' + name)
    return result


def verify_instance(instance, master):
    require(isinstance(instance, unreal.MaterialInstanceConstant) and instance.get_editor_property("parent") == master, "gangway MI parent differs")
    require(MEL.get_material_instance_scalar_parameter_value(instance, unreal.Name("DeckGrainAlongX")) == 0.0, "gangway grain differs")
    scalar = list(instance.get_editor_property("scalar_parameter_values"))
    require(len(scalar) == 1 and str(scalar[0].get_editor_property("parameter_info").get_editor_property("name")) == "DeckGrainAlongX"
            and scalar[0].get_editor_property("parameter_value") == 0.0, "MI scalar override inventory differs")
    for key in ("vector_parameter_values", "texture_parameter_values", "runtime_virtual_texture_parameter_values"):
        require(not list(instance.get_editor_property(key)), "unexpected MI override: " + key)
    empty = unreal.new_object(unreal.MaterialInstanceConstant)
    # UpdateOverridableBaseProperties copies inherited values into this struct
    # even with every override flag disabled. Compare against the same parent.
    MEL.set_material_instance_parent(empty, master)
    MEL.update_material_instance(empty)
    actual = base_property_values(instance.get_editor_property('base_property_overrides'))
    expected = base_property_values(empty.get_editor_property('base_property_overrides'))
    differences = {key: {'actual': actual[key], 'expected': expected[key]}
                   for key in actual if actual[key] != expected[key]}
    require(not differences, 'MI base-property fields differ: ' + json.dumps(differences, sort_keys=True))
    require(not any(actual[key] for key in BASE_OVERRIDE_FLAGS), 'Unexpected material base override flag')
    return {"parent": master.get_path_name(), "DeckGrainAlongX": 0.0,
            "base_property_values": actual, "base_property_comparison": 'all32 native fields; nested values included; all overrides disabled',
            "completed_shader_statistics": compiled_statistics(instance)}


def task_for(role):
    row = C.TEXTURES[role]
    factory = unreal.TextureFactory()
    # UE5.8 TextureFactory.h:39/152: ColorSpaceMode uses a non-Blueprint UENUM
    # on a transient, non-editor-exported property, so Python has no enum wrapper.
    # EditorFactories.cpp:3267/3690 uses it only to set Texture.SRGB. Keep native
    # Auto here; set_texture explicitly writes/readbacks the intended srgb flag
    # after import and drains the resulting texture build before verification/save.
    for key,value in {"create_material": False, "compression_settings": getattr(unreal.TextureCompressionSettings, row["compression"]),
        "flip_normal_map_green_channel": False, "defer_compression": False, "no_alpha": True}.items():
        put(factory, key, value)
    task = unreal.AssetImportTask()
    for key,value in {"filename": str(ROOT / C.SOURCE / row["file"]), "destination_path": C.DEST,
        "destination_name": row["name"], "automated": True, "replace_existing": False,
        "replace_existing_settings": False, "save": False, "async_": False, "factory": factory}.items():
        put(task, key, value)
    return task


def preflight(report):
    for method in ("create_material_expression", "connect_material_expressions", "connect_material_property",
        "get_material_expressions", "get_inputs_for_material_expression", "get_material_expression_input_names",
        "get_input_node_output_name_for_material_expression", "get_material_expression_output_names", "recompile_material",
        "set_material_instance_parent", "set_material_instance_scalar_parameter_value", "get_scalar_parameter_names", "get_statistics"):
        require(callable(getattr(MEL, method, None)), "missing material API: " + method)
    require(callable(getattr(unreal.Texture2D, "set_virtual_texture_streaming", None)), "missing native VT setter")
    textures = {}
    # Probe the complete fixed property plan before applying it, so one unsupported
    # alias cannot hide the rest of the installed API findings in another cycle.
    probe = {"native_default_only": NATIVE_DEFAULT_ONLY, "roles": {}, "errors": []}
    report["texture_api_preflight"] = probe
    for role in C.TEXTURES:
        textures[role] = unreal.new_object(unreal.Texture2D)
        keys = [*texture_props(role), "virtual_texture_streaming", "asset_import_data"]
        probe["roles"][role] = {"required_read_names": keys, "read_success": []}
        for key in keys:
            try:
                textures[role].get_editor_property(key)
                probe["roles"][role]["read_success"].append(key)
            except Exception as exc:
                probe["errors"].append(role + "." + key + ": " + str(exc))
    require(not probe["errors"], "unsupported required texture property plan: " + " | ".join(probe["errors"]))
    for role in C.TEXTURES:
        task_for(role)  # Validate all reflected factory/task properties before any asset import.
        set_texture(textures[role], role)
        verify_texture(textures[role], role, False)
    finish_texture_compilation()
    material = unreal.new_object(unreal.Material)
    graph = build_material(material, textures)
    instance = unreal.new_object(unreal.MaterialInstanceConstant)
    mi = build_instance(instance, material)
    # Mutate only a detached transient struct: the comparison must detect both
    # an enabled override and a changed inherited nested value.
    # get_editor_property returns an owner-backed struct: writing a nested value
    # there can trigger the instance's inherited-value refresh. copy() detaches
    # this comparison control from the UObject, so the intended mutation persists.
    probe_base = instance.get_editor_property('base_property_overrides').copy()
    baseline = base_property_values(probe_base)
    probe_base.set_editor_property('bOverride_TwoSided', True)
    require(base_property_values(probe_base) != baseline, 'Override flag comparison missed a real change')
    probe_base.set_editor_property('bOverride_TwoSided', False)
    require(base_property_values(probe_base) == baseline, 'Override flag probe did not restore')
    nested = probe_base.get_editor_property('DisplacementScaling').copy()
    nested.set_editor_property('Magnitude', baseline['DisplacementScaling']['Magnitude'] + 1.0)
    probe_base.set_editor_property('DisplacementScaling', nested)
    report['base_property_probe'] = {'baseline': baseline, 'nested_mutation': base_property_values(probe_base)}
    require(base_property_values(probe_base) != baseline, 'Nested property comparison missed a real change')
    nested.set_editor_property('Magnitude', baseline['DisplacementScaling']['Magnitude'])
    probe_base.set_editor_property('DisplacementScaling', nested)
    require(base_property_values(probe_base) == baseline, 'Nested property probe did not restore')
    require(not dirty(), "preflight dirtied a persistent package")
    return {"transient_graph": graph, "transient_instance": mi,
            "base_property_negative_controls": ['override flag detected/restored', 'nested magnitude detected/restored'],
            "factory_properties_written_and_read": ["create_material", "compression_settings",
                "flip_normal_map_green_channel", "defer_compression", "no_alpha"],
            "source_color_space": "native Auto import; explicit Texture.srgb write/readback before save",
            "png_decode_and_actual_import": "not performed during preflight"}


def main():
    report = {"schema": C.SCHEMA, "mode": MODE, "result": "FAIL", "ok": False,
        "editor_pid": os.getpid(), "started_utc": datetime.now(timezone.utc).isoformat(),
        "mutation_started": False, "acceptance_eligible": False, "scene_assignment_performed": False,
        "texture_compilation_drain": "Editor.AsyncTextureCompilationFinishAll; native size readback follows"}
    inputs = before = None
    try:
        require(EVIDENCE.is_absolute() and not EVIDENCE.exists(), "new absolute evidence path required")
        require(MODE in ("PREFLIGHT", "APPLY", "AUDIT"), "unsupported fixed mode")
        require(Path(unreal.Paths.project_dir()).resolve() == (ROOT / "unreal/SeaplaneVR").resolve(), "wrong loaded project")
        require(unreal.SystemLibrary.get_engine_version().startswith("5.8"), "UE5.8 required")
        require(not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor() and not dirty(), "stopped clean editor required")
        profile = C.validate(ROOT)
        inputs = dict(profile["source_pins"])
        require((ROOT / "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll").is_file(), "canonical editor runtime DLL binding required")
        for p in [HERE / "import_dock_wood.py", HERE / "dock_wood_profile.py",
                  *sorted((ROOT / "unreal/SeaplaneVR/Binaries/Win64").glob("UnrealEditor-SeaplaneVR*.dll"))]:
            inputs[p.relative_to(ROOT).as_posix()] = C.sha(p)
        before = protected()
        files,assets = inventory()
        require((not files and not assets) or (set(files) == {n + ".uasset" for n in WANTED} and set(assets) == {package(n) for n in WANTED}), "partial/unexpected destination; retain failure, no overwrite")
        require(MODE != "AUDIT" or bool(files), "AUDIT requires complete saved derivative")
        report.update(authored_profile=profile, authored_sha256=C.identity(profile), source_hashes=inputs,
                      protected_before=before, pre_files=files, native_default_only=NATIVE_DEFAULT_ONLY)
        report["api_preflight"] = preflight(report)
        require(protected() == before, "protected assets changed in preflight")
        if MODE == "PREFLIGHT":
            report.update(result="PREFLIGHT_ONLY", ok=True)
        else:
            created = not files
            textures = {}
            if created:
                require(MODE == "APPLY" and all(C.sha(ROOT/p) == h for p,h in inputs.items()), "sources changed before apply")
                report["mutation_started"] = True
                for role,row in C.TEXTURES.items():
                    task = task_for(role)
                    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                    objects = list(task.get_objects())
                    require(len(objects) == 1 and isinstance(objects[0], unreal.Texture2D), "one actual PNG import result required")
                    textures[role] = objects[0]
                    set_texture(textures[role], role)
                    finish_texture_compilation()
                    verify_texture(textures[role], role)
                master = unreal.AssetToolsHelpers.get_asset_tools().create_asset(C.MASTER, C.DEST, unreal.Material, unreal.MaterialFactoryNew())
                require(master is not None, "master creation failed")
                build_material(master, textures)
                factory = unreal.MaterialInstanceConstantFactoryNew()
                # InitialParent is UPROPERTY() without editor visibility in UE5.8.
                # build_instance assigns and verifies the parent through MEL.
                instance = unreal.AssetToolsHelpers.get_asset_tools().create_asset(C.GANGWAY, C.DEST, unreal.MaterialInstanceConstant, factory)
                require(instance is not None, "gangway MI creation failed")
                build_instance(instance, master)
            textures = {role:unreal.load_asset(package(row["name"])) for role,row in C.TEXTURES.items()}
            finish_texture_compilation()
            master,instance = unreal.load_asset(package(C.MASTER)),unreal.load_asset(package(C.GANGWAY))
            report["textures"] = {role:verify_texture(tex, role) for role,tex in textures.items()}
            report["material"] = verify_material(master, textures)
            report["gangway_instance"] = verify_instance(instance, master)
            metadata = {"SeaplaneVR.DockWoodSchema": C.SCHEMA, "SeaplaneVR.DockWoodAuthoredSha256": C.identity(profile)}
            require(all(C.sha(ROOT/p) == h for p,h in inputs.items()), "sources changed before save")
            # Explicit textures -> master -> instance save order; all graph/readbacks passed first.
            for asset in [*textures.values(), master, instance]:
                if created:
                    for key,value in metadata.items():
                        EAL.set_metadata_tag(asset, key, value)
                    require(EAL.save_loaded_asset(asset, False), "explicit save failed: " + asset.get_path_name())
                require(all(str(EAL.get_metadata_tag(asset, key)) == value for key,value in metadata.items()), "authored metadata differs")
            final,registry = inventory()
            require(set(final) == {n + ".uasset" for n in WANTED} and set(registry) == {package(n) for n in WANTED}, "final five-package inventory differs")
            require((created or final == files) and not dirty(), "audit changed bytes or dirty packages remain")
            report.update(result="ASSETS_SAVED_GRAPH_VERIFIED" if created else "AUDIT_NOOP_GRAPH_VERIFIED", ok=True,
                          fresh_editor_reopen="required; caller must compare distinct editor PIDs and five saved hashes")
    except Exception as exc:
        report.update(result="FAIL", ok=False, error=str(exc), traceback=traceback.format_exc())
    finally:
        try:
            if before is not None:
                report["protected_after"] = protected()
                require(report["protected_after"] == before, "protected package inventory/bytes changed")
            if inputs is not None:
                report["source_inputs_unchanged"] = all((ROOT/p).is_file() and C.sha(ROOT/p) == h for p,h in inputs.items())
                require(report["source_inputs_unchanged"], "source/execution inputs changed")
            report["dirty_after"] = dirty()
            report["final_files"], report["final_registry"] = inventory()
        except Exception as exc:
            report.update(result="FAIL", ok=False, final_readback_error=str(exc))
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        with EVIDENCE.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2); stream.write("\n")
        unreal.log(json.dumps({"dock_wood": report["result"], "evidence": str(EVIDENCE)}))
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
