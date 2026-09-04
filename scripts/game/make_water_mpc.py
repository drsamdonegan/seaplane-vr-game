"""Create and prove P0.E1's neutral MPC_Water binding.

The active island sea keeps its existing material and material instance. This script adds one
owned World Position Offset branch to M_Water_Island only when WPO is empty. The branch is a
real single-wave schema placeholder:

    phase = (dot(AbsoluteWorldPosition.xy, WaveDir.xy) + WaveSpeed * Time)
            / max(WaveLength, 1 cm)
    height = sin(phase) * WaveAmplitude

Unreal's Sine input is measured in turns at Period=1, so phase is already in cycles. Pass 0's
WaveAmplitude=0 makes WPO exactly zero while keeping all five required collection parameters
reachable from the material output. Pass 1 replaces this tagged root with the shared Gerstner
implementation.

The transaction is fail-closed: an unowned WPO graph, stray owned nodes, duplicate collection
names, a wrong parameter type, a failed graph connection, or a compile error stops without
saving the material. Re-running a valid binding is a no-op; the PowerShell harness uses that to
prove serialization and idempotence in a fresh editor process.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
import os
import traceback

import unreal


SCHEMA_VERSION = 1
MPC_PACKAGE = "/Game/SeaplaneVR/Water"
MPC_PATH = MPC_PACKAGE + "/MPC_Water"
MATERIAL_PATH = "/Game/SeaplaneVR/Environment/Materials/M_Water_Island"
INSTANCE_PATH = "/Game/SeaplaneVR/Environment/Materials/MI_Water_Island"
DEEP_INSTANCE_PATH = "/Game/SeaplaneVR/Environment/Materials/MI_DeepOcean"
MAP_PATH = "/Game/SeaplaneVR/Maps/L_Island"

MARKER = "P0.E1 MPC_Water binding|"
REQUIRED_SCALARS = {
    "WaveAmplitude": 0.0,
    "WaveLength": 1000.0,
    "WaveSpeed": 0.0,
    "Time": 0.0,
}
REQUIRED_VECTORS = {"WaveDir": (1.0, 0.0, 0.0, 0.0)}
OPTIONAL_SCALARS = {"WaveSteepness": 0.0, "CoveCalm": 1.0}
OPTIONAL_VECTORS = {"CoveCentreCm": (0.0, 0.0, 0.0, 0.0)}
ALL_SCALARS = {**REQUIRED_SCALARS, **OPTIONAL_SCALARS}
ALL_VECTORS = {**REQUIRED_VECTORS, **OPTIONAL_VECTORS}

EXPECTED_ROLES = {
    "world_position",
    "world_xy",
    "wave_dir",
    "dir_xy",
    "spatial_phase",
    "wave_speed",
    "time",
    "temporal_phase",
    "phase_sum",
    "wave_length",
    "one_cm",
    "safe_length",
    "phase_cycles",
    "sine",
    "wave_amplitude",
    "height_cm",
    "up",
    "wpo_root",
}
EXPECTED_CLASSES = {
    "world_position": "MaterialExpressionWorldPosition",
    "world_xy": "MaterialExpressionComponentMask",
    "wave_dir": "MaterialExpressionCollectionParameter",
    "dir_xy": "MaterialExpressionComponentMask",
    "spatial_phase": "MaterialExpressionDotProduct",
    "wave_speed": "MaterialExpressionCollectionParameter",
    "time": "MaterialExpressionCollectionParameter",
    "temporal_phase": "MaterialExpressionMultiply",
    "phase_sum": "MaterialExpressionAdd",
    "wave_length": "MaterialExpressionCollectionParameter",
    "one_cm": "MaterialExpressionConstant",
    "safe_length": "MaterialExpressionMax",
    "phase_cycles": "MaterialExpressionDivide",
    "sine": "MaterialExpressionSine",
    "wave_amplitude": "MaterialExpressionCollectionParameter",
    "height_cm": "MaterialExpressionMultiply",
    "up": "MaterialExpressionConstant3Vector",
    "wpo_root": "MaterialExpressionMultiply",
}
# GetInputsForMaterialExpression iterates FExpressionInputIterator in declared pin order.
# Exact ordered inputs therefore prove the non-commutative phase division as well as reachability.
EXPECTED_INPUTS = {
    "world_position": [],
    "world_xy": ["world_position"],
    "wave_dir": [],
    "dir_xy": ["wave_dir"],
    "spatial_phase": ["world_xy", "dir_xy"],
    "wave_speed": [],
    "time": [],
    "temporal_phase": ["wave_speed", "time"],
    "phase_sum": ["spatial_phase", "temporal_phase"],
    "wave_length": [],
    "one_cm": [],
    "safe_length": ["wave_length", "one_cm"],
    "phase_cycles": ["phase_sum", "safe_length"],
    "sine": ["phase_cycles"],
    "wave_amplitude": [],
    "height_cm": ["sine", "wave_amplitude"],
    "up": [],
    "wpo_root": ["up", "height_cm"],
}
EXPECTED_COLLECTION_BINDINGS = {
    "wave_dir": "WaveDir",
    "wave_speed": "WaveSpeed",
    "time": "Time",
    "wave_length": "WaveLength",
    "wave_amplitude": "WaveAmplitude",
}

PROJECT_DIR = os.path.abspath(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
GAME_ROOT = os.path.abspath(os.path.join(PROJECT_DIR, "..", ".."))
CONTENT_DIR = os.path.join(PROJECT_DIR, "Content")
MPC_FILE = os.path.join(CONTENT_DIR, "SeaplaneVR", "Water", "MPC_Water.uasset")
MATERIAL_FILE = os.path.join(
    CONTENT_DIR, "SeaplaneVR", "Environment", "Materials", "M_Water_Island.uasset")
INSTANCE_FILE = os.path.join(
    CONTENT_DIR, "SeaplaneVR", "Environment", "Materials", "MI_Water_Island.uasset")
MAP_FILE = os.path.join(CONTENT_DIR, "SeaplaneVR", "Maps", "L_Island.umap")
EVIDENCE_PATH = os.path.abspath(os.environ.get(
    "SEAPLANE_WATER_MPC_EVIDENCE", os.path.join(GAME_ROOT, "gates", "water_mpc.json")))
SCRIPT_PATH = os.path.abspath(__file__)

MEL = unreal.MaterialEditingLibrary


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_file(path: str) -> str | None:
    if not os.path.isfile(path):
        return None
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


def asset_path(asset) -> str | None:
    return str(asset.get_path_name()) if asset is not None else None


def node_desc(expression) -> str:
    try:
        return str(expression.get_editor_property("desc"))
    except Exception:
        return ""


def role_from_desc(value: str) -> str | None:
    return value[len(MARKER):] if value.startswith(MARKER) else None


def vector_value(value) -> list[float]:
    return [float(value.r), float(value.g), float(value.b), float(value.a)]


def near(left: float, right: float, tolerance: float = 1.0e-6) -> bool:
    return abs(float(left) - float(right)) <= tolerance


def index_parameters(parameters: list, kind: str) -> dict:
    result = {}
    for parameter in parameters:
        name = str(parameter.get_editor_property("parameter_name"))
        require(name not in result, "duplicate %s MPC parameter: %s" % (kind, name))
        result[name] = parameter
    return result


def ensure_collection_parameters(mpc) -> tuple[bool, list[str]]:
    """Preserve existing structs/IDs and unknown entries; append only missing known fields."""
    scalars = list(mpc.get_editor_property("scalar_parameters") or [])
    vectors = list(mpc.get_editor_property("vector_parameters") or [])
    scalar_by_name = index_parameters(scalars, "scalar")
    vector_by_name = index_parameters(vectors, "vector")

    for name in ALL_SCALARS:
        require(name not in vector_by_name, "%s exists as vector but must be scalar" % name)
    for name in ALL_VECTORS:
        require(name not in scalar_by_name, "%s exists as scalar but must be vector" % name)

    changed = False
    changes = []
    for name, default in ALL_SCALARS.items():
        parameter = scalar_by_name.get(name)
        if parameter is None:
            parameter = unreal.CollectionScalarParameter()
            parameter.set_editor_property("parameter_name", name)
            parameter.set_editor_property("default_value", float(default))
            scalars.append(parameter)
            scalar_by_name[name] = parameter
            changed = True
            changes.append("add scalar %s" % name)
        else:
            current = float(parameter.get_editor_property("default_value"))
            if not near(current, default):
                parameter.set_editor_property("default_value", float(default))
                changed = True
                changes.append("neutralise scalar %s: %.9g -> %.9g" % (name, current, default))

    for name, default in ALL_VECTORS.items():
        parameter = vector_by_name.get(name)
        if parameter is None:
            parameter = unreal.CollectionVectorParameter()
            parameter.set_editor_property("parameter_name", name)
            parameter.set_editor_property("default_value", unreal.LinearColor(*default))
            vectors.append(parameter)
            vector_by_name[name] = parameter
            changed = True
            changes.append("add vector %s" % name)
        else:
            current = vector_value(parameter.get_editor_property("default_value"))
            if any(not near(current[i], default[i]) for i in range(4)):
                parameter.set_editor_property("default_value", unreal.LinearColor(*default))
                changed = True
                changes.append("neutralise vector %s" % name)

    if changed:
        # Assigning the arrays is required for edited struct values to persist. Existing
        # struct instances and their GUIDs remain intact; unknown parameters remain in order.
        mpc.set_editor_property("scalar_parameters", scalars)
        mpc.set_editor_property("vector_parameters", vectors)
    return changed, changes


def create_node(material, expression_class, role: str, x: int, y: int):
    require(role in EXPECTED_ROLES, "unknown owned node role: %s" % role)
    expression = MEL.create_material_expression(material, expression_class, x, y)
    require(expression is not None, "could not create material node: %s" % role)
    expression.set_editor_property("desc", MARKER + role)
    return expression


def connect(source, source_output: str, target, target_input: str, label: str) -> None:
    require(bool(MEL.connect_material_expressions(
        source, source_output, target, target_input)), "material connection failed: %s" % label)


def build_binding(material, mpc):
    world = create_node(material, unreal.MaterialExpressionWorldPosition,
                        "world_position", -2400, -200)
    world_xy = create_node(material, unreal.MaterialExpressionComponentMask,
                           "world_xy", -2200, -200)
    for channel, enabled in (("r", True), ("g", True), ("b", False), ("a", False)):
        world_xy.set_editor_property(channel, enabled)
    connect(world, "", world_xy, "", "AbsoluteWorldPosition -> XY")

    wave_dir = create_node(material, unreal.MaterialExpressionCollectionParameter,
                           "wave_dir", -2400, 20)
    wave_dir.set_editor_property("collection", mpc)
    wave_dir.set_editor_property("parameter_name", "WaveDir")
    dir_xy = create_node(material, unreal.MaterialExpressionComponentMask,
                         "dir_xy", -2200, 20)
    for channel, enabled in (("r", True), ("g", True), ("b", False), ("a", False)):
        dir_xy.set_editor_property(channel, enabled)
    connect(wave_dir, "", dir_xy, "", "WaveDir -> XY")

    spatial = create_node(material, unreal.MaterialExpressionDotProduct,
                          "spatial_phase", -1980, -100)
    connect(world_xy, "", spatial, "A", "WorldXY -> spatial.A")
    connect(dir_xy, "", spatial, "B", "DirectionXY -> spatial.B")

    speed = create_node(material, unreal.MaterialExpressionCollectionParameter,
                        "wave_speed", -2400, 260)
    speed.set_editor_property("collection", mpc)
    speed.set_editor_property("parameter_name", "WaveSpeed")
    time = create_node(material, unreal.MaterialExpressionCollectionParameter,
                       "time", -2400, 420)
    time.set_editor_property("collection", mpc)
    time.set_editor_property("parameter_name", "Time")
    temporal = create_node(material, unreal.MaterialExpressionMultiply,
                           "temporal_phase", -2160, 330)
    connect(speed, "", temporal, "A", "WaveSpeed -> temporal.A")
    connect(time, "", temporal, "B", "Time -> temporal.B")

    phase_sum = create_node(material, unreal.MaterialExpressionAdd,
                            "phase_sum", -1760, 20)
    connect(spatial, "", phase_sum, "A", "spatial -> phase.A")
    connect(temporal, "", phase_sum, "B", "temporal -> phase.B")

    wavelength = create_node(material, unreal.MaterialExpressionCollectionParameter,
                             "wave_length", -2140, 560)
    wavelength.set_editor_property("collection", mpc)
    wavelength.set_editor_property("parameter_name", "WaveLength")
    one_cm = create_node(material, unreal.MaterialExpressionConstant,
                         "one_cm", -2140, 700)
    one_cm.set_editor_property("r", 1.0)
    safe_length = create_node(material, unreal.MaterialExpressionMax,
                              "safe_length", -1900, 590)
    connect(wavelength, "", safe_length, "A", "WaveLength -> max.A")
    connect(one_cm, "", safe_length, "B", "1 cm -> max.B")

    phase_cycles = create_node(material, unreal.MaterialExpressionDivide,
                               "phase_cycles", -1520, 70)
    connect(phase_sum, "", phase_cycles, "A", "phase sum -> divide.A")
    connect(safe_length, "", phase_cycles, "B", "safe wavelength -> divide.B")
    sine = create_node(material, unreal.MaterialExpressionSine,
                       "sine", -1280, 70)
    sine.set_editor_property("period", 1.0)
    connect(phase_cycles, "", sine, "", "phase cycles -> sine")

    amplitude = create_node(material, unreal.MaterialExpressionCollectionParameter,
                            "wave_amplitude", -1500, 300)
    amplitude.set_editor_property("collection", mpc)
    amplitude.set_editor_property("parameter_name", "WaveAmplitude")
    height = create_node(material, unreal.MaterialExpressionMultiply,
                         "height_cm", -1040, 120)
    connect(sine, "", height, "A", "sine -> height.A")
    connect(amplitude, "", height, "B", "WaveAmplitude -> height.B")

    up = create_node(material, unreal.MaterialExpressionConstant3Vector,
                     "up", -1040, 300)
    up.set_editor_property("constant", unreal.LinearColor(0.0, 0.0, 1.0, 0.0))
    root = create_node(material, unreal.MaterialExpressionMultiply,
                       "wpo_root", -760, 160)
    connect(up, "", root, "A", "Up -> WPO.A")
    connect(height, "", root, "B", "height -> WPO.B")
    require(bool(MEL.connect_material_property(
        root, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)),
        "could not connect owned root to World Position Offset")
    return root


def reachable_nodes(material, root) -> list:
    queue = [root]
    result = []
    seen = set()
    while queue:
        node = queue.pop(0)
        key = str(node.get_path_name())
        if key in seen:
            continue
        seen.add(key)
        result.append(node)
        queue.extend(list(MEL.get_inputs_for_material_expression(material, node) or []))
    return result


def read_parameter(parameter, kind: str) -> dict:
    try:
        parameter_id = str(parameter.get_editor_property("id"))
    except Exception:
        parameter_id = None
    default = parameter.get_editor_property("default_value")
    return {
        "name": str(parameter.get_editor_property("parameter_name")),
        "type": kind,
        "default": float(default) if kind == "scalar" else vector_value(default),
        "id": parameter_id,
    }


def verify_collection(mpc) -> dict:
    scalars = list(mpc.get_editor_property("scalar_parameters") or [])
    vectors = list(mpc.get_editor_property("vector_parameters") or [])
    scalar_by_name = index_parameters(scalars, "scalar")
    vector_by_name = index_parameters(vectors, "vector")
    for name, expected in REQUIRED_SCALARS.items():
        require(name in scalar_by_name, "required scalar missing after save: %s" % name)
        actual = float(scalar_by_name[name].get_editor_property("default_value"))
        require(near(actual, expected), "%s default is not neutral: %s" % (name, actual))
    for name, expected in REQUIRED_VECTORS.items():
        require(name in vector_by_name, "required vector missing after save: %s" % name)
        actual = vector_value(vector_by_name[name].get_editor_property("default_value"))
        require(all(near(actual[i], expected[i]) for i in range(4)),
                "%s default is not neutral: %s" % (name, actual))
    return {
        "path": asset_path(mpc),
        "required_neutral": True,
        "scalars": [read_parameter(parameter, "scalar") for parameter in scalars],
        "vectors": [read_parameter(parameter, "vector") for parameter in vectors],
    }


def verify_graph(material, mpc) -> dict:
    expressions = list(MEL.get_material_expressions(material) or [])
    tagged = [(role_from_desc(node_desc(expression)), expression)
              for expression in expressions if role_from_desc(node_desc(expression)) is not None]
    roles = [role for role, _ in tagged]
    require(len(roles) == len(set(roles)), "owned graph contains duplicate node roles")
    require(set(roles) == EXPECTED_ROLES,
            "owned graph role mismatch: missing=%s extra=%s" %
            (sorted(EXPECTED_ROLES - set(roles)), sorted(set(roles) - EXPECTED_ROLES)))
    by_role = {role: expression for role, expression in tagged}

    topology = []
    for role in sorted(EXPECTED_ROLES):
        expression = by_role[role]
        actual_class = str(expression.get_class().get_name())
        require(actual_class == EXPECTED_CLASSES[role],
                "%s has class %s, expected %s" %
                (role, actual_class, EXPECTED_CLASSES[role]))
        direct_inputs = list(MEL.get_inputs_for_material_expression(material, expression) or [])
        actual_inputs = [role_from_desc(node_desc(value)) if value is not None else None
                         for value in direct_inputs]
        require(actual_inputs == EXPECTED_INPUTS[role],
                "%s input topology mismatch: expected=%s actual=%s" %
                (role, EXPECTED_INPUTS[role], actual_inputs))
        topology.append({"role": role, "class": actual_class, "inputs": actual_inputs})

    for role in ("world_xy", "dir_xy"):
        expression = by_role[role]
        mask = {channel: bool(expression.get_editor_property(channel))
                for channel in ("r", "g", "b", "a")}
        require(mask == {"r": True, "g": True, "b": False, "a": False},
                "%s mask is not exactly XY: %s" % (role, mask))

    one_cm = float(by_role["one_cm"].get_editor_property("r"))
    require(near(one_cm, 1.0), "safe wavelength floor is not 1 cm: %s" % one_cm)
    period = float(by_role["sine"].get_editor_property("period"))
    require(near(period, 1.0), "sine period is not one turn: %s" % period)
    up = vector_value(by_role["up"].get_editor_property("constant"))
    require(all(near(up[i], (0.0, 0.0, 1.0, 0.0)[i]) for i in range(4)),
            "WPO direction is not +Z: %s" % up)

    root = MEL.get_material_property_input_node(
        material, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    require(root is not None, "World Position Offset is unbound")
    require(node_desc(root) == MARKER + "wpo_root", "World Position Offset root is not owned")
    reachable = reachable_nodes(material, root)
    reachable_roles = [role_from_desc(node_desc(expression)) for expression in reachable]
    require(len(reachable) == len(EXPECTED_ROLES) and
            set(reachable_roles) == EXPECTED_ROLES and None not in reachable_roles,
            "WPO path is not exactly the 18-node owned graph: %s" % reachable_roles)
    collection_nodes = [expression for expression in reachable
                        if isinstance(expression, unreal.MaterialExpressionCollectionParameter)]
    bindings = []
    for expression in collection_nodes:
        collection = expression.get_editor_property("collection")
        role = role_from_desc(node_desc(expression))
        name = str(expression.get_editor_property("parameter_name"))
        require(role in EXPECTED_COLLECTION_BINDINGS,
                "unexpected collection-parameter role on WPO path: %s" % role)
        require(name == EXPECTED_COLLECTION_BINDINGS[role],
                "%s reads %s, expected %s" %
                (role, name, EXPECTED_COLLECTION_BINDINGS[role]))
        bindings.append({
            "name": name,
            "collection": asset_path(collection),
            "role": role,
        })
    bindings.sort(key=lambda item: item["name"])
    names = [item["name"] for item in bindings]
    required_names = sorted(list(REQUIRED_SCALARS) + list(REQUIRED_VECTORS))
    require(names == required_names,
            "reachable MPC bindings mismatch: expected=%s actual=%s" % (required_names, names))
    for binding in bindings:
        require(binding["collection"] == asset_path(mpc),
                "%s reads the wrong collection: %s" %
                (binding["name"], binding["collection"]))

    scalar_by_name = index_parameters(
        list(mpc.get_editor_property("scalar_parameters") or []), "scalar")
    amplitude = float(scalar_by_name["WaveAmplitude"].get_editor_property("default_value"))
    wavelength = float(scalar_by_name["WaveLength"].get_editor_property("default_value"))
    speed = float(scalar_by_name["WaveSpeed"].get_editor_property("default_value"))
    time_value = float(scalar_by_name["Time"].get_editor_property("default_value"))
    require(all(math.isfinite(value) for value in
                (amplitude, wavelength, speed, time_value, one_cm, period, *up)),
            "neutral wave graph contains a non-finite constant")
    require(near(amplitude, 0.0), "neutral WPO amplitude must be exactly zero")
    neutral_samples = []
    for x_cm, y_cm in ((0.0, 0.0), (1000.0, 0.0), (-12000.0, 7500.0)):
        # The exact serialized topology above gives this arithmetic meaning. These values are
        # an independent finite/null consequence check for representative world positions.
        denominator = max(wavelength, one_cm)
        phase = (x_cm * 1.0 + y_cm * 0.0 + speed * time_value) / denominator
        height = math.sin(phase * math.tau / period) * amplitude
        require(near(height, 0.0), "neutral WPO is non-zero at sample: %s" % height)
        neutral_samples.append({"world_xy_cm": [x_cm, y_cm], "height_cm": height})
    return {
        "path": asset_path(material),
        "expression_count": len(expressions),
        "owned_roles": sorted(roles),
        "wpo_root_class": root.get_class().get_name(),
        "wpo_root_desc": node_desc(root),
        "wpo_output": str(MEL.get_material_property_input_node_output_name(
            material, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)),
        "reachable_expression_count": len(reachable),
        "reachable_roles": reachable_roles,
        "reachable_mpc_bindings": bindings,
        "topology_exact": True,
        "topology": topology,
        "properties": {
            "world_xy_mask": {"r": True, "g": True, "b": False, "a": False},
            "dir_xy_mask": {"r": True, "g": True, "b": False, "a": False},
            "safe_length_floor_cm": one_cm,
            "sine_period_turns": period,
            "wpo_direction": up,
        },
        "neutral_samples": neutral_samples,
        "neutral_height_cm": max(abs(item["height_cm"]) for item in neutral_samples),
    }


def actor_materials(actor) -> list[dict]:
    rows = []
    for component in list(actor.get_components_by_class(unreal.StaticMeshComponent) or []):
        materials = list(component.get_materials() or [])
        body = component.get_editor_property("body_instance")
        rows.append({
            "component": str(component.get_name()),
            "slots": [asset_path(material) for material in materials],
            "collision_enabled": (
                "NO_COLLISION" if component.get_collision_enabled()
                == unreal.CollisionEnabled.NO_COLLISION else str(component.get_collision_enabled())),
            "collision_profile": str(body.get_editor_property("collision_profile_name")),
        })
    return rows


def verify_level_binding(instance) -> dict:
    level_subsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    require(bool(level_subsystem.load_level(MAP_PATH)), "could not load %s" % MAP_PATH)
    actors = list(unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors() or [])
    by_label = {}
    for actor in actors:
        by_label.setdefault(str(actor.get_actor_label()), []).append(actor)
    require(len(by_label.get("A_Island_Ocean", [])) == 1,
            "expected exactly one A_Island_Ocean actor")
    require(len(by_label.get("A_Island_DeepPlane", [])) == 1,
            "expected exactly one A_Island_DeepPlane actor")
    ocean = by_label["A_Island_Ocean"][0]
    deep = by_label["A_Island_DeepPlane"][0]
    ocean_rows = actor_materials(ocean)
    deep_rows = actor_materials(deep)
    ocean_slots = [slot for row in ocean_rows for slot in row["slots"]]
    deep_slots = [slot for row in deep_rows for slot in row["slots"]]
    require(ocean_slots and ocean_slots[0] == asset_path(instance),
            "A_Island_Ocean slot 0 does not use MI_Water_Island: %s" % ocean_slots)
    require(ocean_rows and all(row["collision_enabled"] == "NO_COLLISION"
                               and row["collision_profile"] == "NoCollision"
                               for row in ocean_rows),
            "A_Island_Ocean is visual water and must be NoCollision: %s" % ocean_rows)
    require(asset_path(instance) not in deep_slots,
            "deep plane unexpectedly uses the active surface-water instance")
    return {
        "map": MAP_PATH,
        "actor_count": len(actors),
        "ocean": {"label": "A_Island_Ocean", "materials": ocean_rows},
        "deep_plane": {"label": "A_Island_DeepPlane", "materials": deep_rows,
                       "expected_surface_instance_excluded": True,
                       "expected_deep_instance": DEEP_INSTANCE_PATH},
    }


def main() -> None:
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    map_before = sha256_file(MAP_FILE)
    pre_hashes = {
        "mpc": sha256_file(MPC_FILE),
        "material": sha256_file(MATERIAL_FILE),
        "instance": sha256_file(INSTANCE_FILE),
        "map": map_before,
    }
    evidence = {
        "schema_version": SCHEMA_VERSION,
        "started_utc": started,
        "script": SCRIPT_PATH,
        "script_sha256": sha256_file(SCRIPT_PATH),
        "pre_sha256": pre_hashes,
        "ok": False,
        "result": "FAIL",
    }
    try:
        require(map_before is not None, "saved L_Island map is missing")
        material = unreal.EditorAssetLibrary.load_asset(MATERIAL_PATH)
        instance = unreal.EditorAssetLibrary.load_asset(INSTANCE_PATH)
        require(isinstance(material, unreal.Material), "active water parent material is missing")
        require(isinstance(instance, unreal.MaterialInstanceConstant),
                "active water material instance is missing")
        require(asset_path(instance.get_editor_property("parent")) == asset_path(material),
                "MI_Water_Island is not parented to M_Water_Island")

        # Loading a known-missing asset records a commandlet Error and forces exit code 1 even
        # when creation later succeeds. Probe existence first so a clean-clone first run stays
        # log-clean as well as functionally correct.
        mpc = (unreal.EditorAssetLibrary.load_asset(MPC_PATH)
               if unreal.EditorAssetLibrary.does_asset_exist(MPC_PATH) else None)
        mpc_created = mpc is None
        if mpc_created:
            mpc = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                "MPC_Water", MPC_PACKAGE, unreal.MaterialParameterCollection,
                unreal.MaterialParameterCollectionFactoryNew())
        require(isinstance(mpc, unreal.MaterialParameterCollection),
                "could not create/load %s" % MPC_PATH)

        mpc_changed, parameter_changes = ensure_collection_parameters(mpc)
        expressions = list(MEL.get_material_expressions(material) or [])
        tagged = [expression for expression in expressions
                  if role_from_desc(node_desc(expression)) is not None]
        wpo = MEL.get_material_property_input_node(
            material, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
        if wpo is None:
            require(not tagged, "stray owned nodes exist while WPO is empty")
            build_binding(material, mpc)
            graph_changed = True
            action = "created_binding"
        else:
            require(node_desc(wpo) == MARKER + "wpo_root",
                    "WPO is occupied by an unowned graph: %s (%s)" %
                    (wpo.get_class().get_name(), node_desc(wpo)))
            graph_changed = False
            action = "noop"

        compile_errors = [str(value) for value in (MEL.recompile_material(material) or [])]
        require(not compile_errors, "material compile errors: %s" % compile_errors)
        # Verify reachability before any save. A silently failed connect is never persisted.
        graph = verify_graph(material, mpc)

        saves = {"mpc_needed": bool(mpc_created or mpc_changed),
                 "material_needed": bool(graph_changed),
                 "mpc": None, "material": None}
        if mpc_created or mpc_changed:
            saves["mpc"] = bool(unreal.EditorAssetLibrary.save_asset(MPC_PATH))
            require(saves["mpc"], "failed to save MPC_Water")
        if graph_changed:
            saves["material"] = bool(unreal.EditorAssetLibrary.save_asset(MATERIAL_PATH))
            require(saves["material"], "failed to save M_Water_Island")

        collection = verify_collection(mpc)
        graph = verify_graph(material, mpc)
        level = verify_level_binding(instance)
        map_after = sha256_file(MAP_FILE)
        require(map_before == map_after,
                "L_Island changed during a read-only binding audit: %s -> %s" %
                (map_before, map_after))

        post_hashes = {
            "mpc": sha256_file(MPC_FILE),
            "material": sha256_file(MATERIAL_FILE),
            "instance": sha256_file(INSTANCE_FILE),
            "map": map_after,
        }
        require(post_hashes["mpc"] is not None, "MPC_Water asset was not persisted")
        require(post_hashes["material"] is not None, "water material asset disappeared")
        require(post_hashes["instance"] == pre_hashes["instance"],
                "MI_Water_Island changed even though the transaction must not edit it")

        evidence.update({
            "action": action,
            "parameter_changes": parameter_changes,
            "compile_errors": compile_errors,
            "saves": saves,
            "collection": collection,
            "material": graph,
            "instance": {"path": asset_path(instance),
                         "parent": asset_path(instance.get_editor_property("parent"))},
            "level_binding": level,
            "map_unchanged": True,
            "post_sha256": post_hashes,
            "idempotent_noop": action == "noop" and not mpc_changed,
            "pass0_visible_displacement_cm": 0.0,
            "ok": True,
            "result": "PASS",
        })
        write_json(EVIDENCE_PATH, evidence)
        print("WATER_MPC_PASS action=%s bindings=%d map=%s evidence=%s" %
              (action, len(graph["reachable_mpc_bindings"]), map_after, EVIDENCE_PATH))
    except Exception as error:
        evidence.update({
            "error": str(error),
            "traceback": traceback.format_exc(),
            "post_sha256": {
                "mpc": sha256_file(MPC_FILE),
                "material": sha256_file(MATERIAL_FILE),
                "instance": sha256_file(INSTANCE_FILE),
                "map": sha256_file(MAP_FILE),
            },
        })
        write_json(EVIDENCE_PATH, evidence)
        print("WATER_MPC_FAIL %s evidence=%s" % (error, EVIDENCE_PATH))
        raise


main()
