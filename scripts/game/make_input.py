"""Create and strictly verify the Pass-0 Enhanced Input contract (P0.H1 / P0.I1).

The script is intentionally idempotent. It only saves assets when their serialized contract is
missing or wrong; a second editor process must therefore report ``action=audit`` and leave all
eight package hashes unchanged. UE 5.8 stores live mappings in ``DefaultKeyMappings``. Always use
``InputMappingContext.map_key`` rather than assigning the removed legacy ``Mappings`` property.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import traceback

import unreal


SCHEMA_VERSION = 1
PACKAGE = "/Game/SeaplaneVR/Input"
SCRIPT_PATH = os.path.abspath(__file__)
GAME_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EVIDENCE_PATH = os.path.abspath(os.environ.get(
    "SEAPLANE_INPUT_EVIDENCE",
    os.path.join(GAME_ROOT, "gates", "input_contract.json")))
MODE = os.environ.get("SEAPLANE_INPUT_MODE", "APPLY").upper()

AXIS = unreal.InputActionValueType.AXIS1D
BOOL = unreal.InputActionValueType.BOOLEAN
ACTIONS = (
    ("IA_Pitch", AXIS),
    ("IA_Roll", AXIS),
    ("IA_Yaw", AXIS),
    ("IA_Throttle", AXIS),
    ("IA_Reset", BOOL),
    ("IA_EngineToggle", BOOL),
    ("IA_Recenter", BOOL),
)

# (action, key name, negate). Stick forward (+Y) means nose down, hence pitch is negated.
MAPPINGS = (
    ("IA_Pitch", "Gamepad_LeftY", True),
    ("IA_Roll", "Gamepad_LeftX", False),
    ("IA_Yaw", "Gamepad_RightShoulder", False),
    ("IA_Yaw", "Gamepad_LeftShoulder", True),
    ("IA_Throttle", "Gamepad_RightTriggerAxis", False),
    ("IA_Throttle", "Gamepad_LeftTriggerAxis", True),
    ("IA_Reset", "Gamepad_FaceButton_Top", False),
    ("IA_EngineToggle", "Gamepad_FaceButton_Right", False),
    ("IA_Recenter", "Gamepad_Special_Right", False),
    # Keyboard fallback retained for flat automation and users without a gamepad.
    ("IA_Pitch", "S", False),
    ("IA_Pitch", "W", True),
    ("IA_Roll", "D", False),
    ("IA_Roll", "A", True),
    ("IA_Yaw", "E", False),
    ("IA_Yaw", "Q", True),
    ("IA_Throttle", "Up", False),
    ("IA_Throttle", "Down", True),
    ("IA_Reset", "R", False),
    ("IA_EngineToggle", "I", False),
    ("IA_Recenter", "Home", False),
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256_file(path: str) -> str | None:
    if not os.path.isfile(path):
        return None
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    os.replace(temporary, path)


def asset_path(name: str) -> str:
    return "%s/%s" % (PACKAGE, name)


def action_value_name(value_type) -> str:
    text = str(value_type)
    return text.rsplit(".", 1)[-1]


def get_default_mappings(context) -> list:
    """Read UE 5.8's DefaultKeyMappings without touching the deprecated Mappings array."""
    data = context.get_editor_property("default_key_mappings")
    try:
        return list(data.get_editor_property("mappings"))
    except AttributeError:
        return list(data.mappings)


def mapping_row(mapping) -> tuple[str, str, bool]:
    action = mapping.get_editor_property("action")
    key = mapping.get_editor_property("key")
    modifiers = list(mapping.get_editor_property("modifiers"))
    triggers = list(mapping.get_editor_property("triggers"))
    require(action is not None, "mapping has no action")
    require(key is not None, "mapping has no key")
    require(not triggers, "mapping %s/%s has unexpected triggers" %
            (action.get_name(), str(key.get_editor_property("key_name"))))
    expected_action_path = "%s/%s.%s" % (PACKAGE, action.get_name(), action.get_name())
    require(action.get_path_name() == expected_action_path,
            "mapping action path is %s, expected %s" %
            (action.get_path_name(), expected_action_path))
    negate = False
    if len(modifiers) == 1 and isinstance(modifiers[0], unreal.InputModifierNegate):
        modifier = modifiers[0]
        require(bool(modifier.get_editor_property("x"))
                and bool(modifier.get_editor_property("y"))
                and bool(modifier.get_editor_property("z")),
                "negate modifier must negate x/y/z")
        negate = True
    require(len(modifiers) == (1 if negate else 0),
            "mapping %s/%s has an unexpected modifier stack" %
            (action.get_name(), str(key.get_editor_property("key_name"))))
    return (
        action.get_name(),
        str(key.get_editor_property("key_name")),
        negate,
    )


def inspect_contract(actions: dict, context) -> dict:
    expected_types = {name: action_value_name(value_type) for name, value_type in ACTIONS}
    actual_types = {
        name: action_value_name(action.get_editor_property("value_type"))
        for name, action in actions.items()
    }
    action_stacks_exact = True
    for name, action in actions.items():
        modifiers = list(action.get_editor_property("modifiers"))
        triggers = list(action.get_editor_property("triggers"))
        if modifiers:
            action_stacks_exact = False
        if name == "IA_Reset":
            action_stacks_exact = action_stacks_exact and len(triggers) == 1
            if len(triggers) == 1:
                trigger = triggers[0]
                action_stacks_exact = action_stacks_exact and isinstance(
                    trigger, unreal.InputTriggerHold)
                if isinstance(trigger, unreal.InputTriggerHold):
                    action_stacks_exact = action_stacks_exact and abs(float(
                        trigger.get_editor_property("hold_time_threshold")) - 1.0) < 1.0e-6
                    action_stacks_exact = action_stacks_exact and bool(
                        trigger.get_editor_property("is_one_shot"))
        elif triggers:
            action_stacks_exact = False
    rows = [mapping_row(mapping) for mapping in get_default_mappings(context)]
    return {
        "action_count": len(actions),
        "action_types": actual_types,
        "mapping_count": len(rows),
        "mappings": [
            {"action": action, "key": key, "negate": negate}
            for action, key, negate in rows
        ],
        "checks": {
            "exact_seven_actions": len(actions) == 7 and set(actions) == set(expected_types),
            "action_types_exact": actual_types == expected_types,
            "action_stacks_exact": action_stacks_exact,
            "exact_20_mappings": len(rows) == 20 and rows == list(MAPPINGS),
            "gamepad_fallback_present": any(key.startswith("Gamepad_") for _, key, _ in rows),
            "keyboard_fallback_present": any(not key.startswith("Gamepad_") for _, key, _ in rows),
            "mapping_profile_overrides_clear":
                len(context.get_editor_property("mapping_profile_overrides")) == 0,
        },
    }


def load_assets() -> tuple[dict, object | None]:
    actions = {}
    for name, _value_type in ACTIONS:
        path = asset_path(name)
        action = (unreal.EditorAssetLibrary.load_asset(path)
                  if unreal.EditorAssetLibrary.does_asset_exist(path) else None)
        if action is not None:
            actions[name] = action
    context_path = asset_path("IMC_Gamepad")
    context = (unreal.EditorAssetLibrary.load_asset(context_path)
               if unreal.EditorAssetLibrary.does_asset_exist(context_path) else None)
    return actions, context


def contract_is_exact(actions: dict, context) -> bool:
    if context is None or len(actions) != len(ACTIONS):
        return False
    try:
        report = inspect_contract(actions, context)
        return all(report["checks"].values())
    except Exception:
        return False


def action_stack_is_exact(name: str, action) -> bool:
    if list(action.get_editor_property("modifiers")):
        return False
    triggers = list(action.get_editor_property("triggers"))
    if name != "IA_Reset":
        return not triggers
    if len(triggers) != 1 or not isinstance(triggers[0], unreal.InputTriggerHold):
        return False
    return (abs(float(triggers[0].get_editor_property("hold_time_threshold")) - 1.0) < 1.0e-6
            and bool(triggers[0].get_editor_property("is_one_shot")))


def create_or_repair_assets() -> tuple[dict, object, list[str]]:
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    actions, context = load_assets()
    changed = []

    for name, value_type in ACTIONS:
        action = actions.get(name)
        if action is None:
            action = asset_tools.create_asset(
                name, PACKAGE, unreal.InputAction, unreal.InputAction_Factory())
            require(action is not None, "could not create %s" % name)
            actions[name] = action
            changed.append(name)
        action_needs_repair = (
            action.get_editor_property("value_type") != value_type
            or not action_stack_is_exact(name, action))
        if action_needs_repair:
            action.set_editor_property("value_type", value_type)
            action.set_editor_property("modifiers", [])
            if name == "IA_Reset":
                hold = unreal.new_object(unreal.InputTriggerHold, outer=action)
                hold.set_editor_property("hold_time_threshold", 1.0)
                hold.set_editor_property("is_one_shot", True)
                action.set_editor_property("triggers", [hold])
            else:
                action.set_editor_property("triggers", [])
            if name not in changed:
                changed.append(name)
        if name in changed:
            require(unreal.EditorAssetLibrary.save_asset(asset_path(name)),
                    "could not save %s" % name)

    if context is None:
        context = asset_tools.create_asset(
            "IMC_Gamepad", PACKAGE,
            unreal.InputMappingContext, unreal.InputMappingContext_Factory())
        require(context is not None, "could not create IMC_Gamepad")
        changed.append("IMC_Gamepad")

    if not contract_is_exact(actions, context):
        context.unmap_all()
        context.set_editor_property("mapping_profile_overrides", {})
        for action_name, key_name, _negate in MAPPINGS:
            key = unreal.Key()
            key.set_editor_property("key_name", key_name)
            mapping = context.map_key(actions[action_name], key)
            require(mapping is not None,
                    "map_key returned no mapping for %s/%s" % (action_name, key_name))

        # UE 5.8 exposes MapKey's reference return to Python as a struct copy. Build every row
        # through MapKey (the runbook contract), then write the modified copies back through the
        # new DefaultKeyMappings struct so mapping-level modifiers actually persist.
        rebuilt_mappings = get_default_mappings(context)
        require(len(rebuilt_mappings) == len(MAPPINGS),
                "map_key created %d rows, expected %d" %
                (len(rebuilt_mappings), len(MAPPINGS)))
        for index, ((_action_name, _key_name, negate), mapping) in enumerate(
                zip(MAPPINGS, rebuilt_mappings)):
            mapping.set_editor_property("triggers", [])
            if negate:
                modifier = unreal.new_object(
                    unreal.InputModifierNegate,
                    outer=context)
                modifier.set_editor_property("x", True)
                modifier.set_editor_property("y", True)
                modifier.set_editor_property("z", True)
                mapping.set_editor_property("modifiers", [modifier])
            else:
                mapping.set_editor_property("modifiers", [])
        mapping_data = unreal.InputMappingContextMappingData()
        mapping_data.set_editor_property("mappings", rebuilt_mappings)
        context.set_editor_property("default_key_mappings", mapping_data)
        if "IMC_Gamepad" not in changed:
            changed.append("IMC_Gamepad")
        require(unreal.EditorAssetLibrary.save_asset(asset_path("IMC_Gamepad")),
                "could not save IMC_Gamepad")

    return actions, context, changed


def main() -> None:
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    evidence = {
        "schema_version": SCHEMA_VERSION,
        "started_utc": started,
        "script": SCRIPT_PATH,
        "script_sha256": sha256_file(SCRIPT_PATH),
        "engine_version": str(unreal.SystemLibrary.get_engine_version()),
        "package": PACKAGE,
        "mode": MODE,
        "ok": False,
        "result": "FAIL",
    }
    try:
        require(MODE in ("APPLY", "AUDIT"), "unknown SEAPLANE_INPUT_MODE: %s" % MODE)
        if MODE == "APPLY":
            _actions, _context, changed = create_or_repair_assets()
        else:
            changed = []
        actions, context = load_assets()
        require(context is not None, "IMC_Gamepad did not reload")
        report = inspect_contract(actions, context)
        evidence.update({
            "action": "audit" if MODE == "AUDIT" else ("updated" if changed else "noop"),
            "idempotent_noop": MODE == "AUDIT" or not changed,
            "changed_assets": changed,
            "verification": report,
        })
        write_json(EVIDENCE_PATH, evidence)
        for check_name, check_value in report["checks"].items():
            require(check_value, "input contract check failed: %s" % check_name)

        evidence.update({
            "ok": True,
            "result": "PASS",
        })
        write_json(EVIDENCE_PATH, evidence)
        print("INPUT_ASSETS_PASS action=%s actions=%d mappings=%d evidence=%s" %
              (evidence["action"], report["action_count"],
               report["mapping_count"], EVIDENCE_PATH))
    except Exception as error:
        evidence.update({
            "error": str(error),
            "traceback": traceback.format_exc(),
        })
        write_json(EVIDENCE_PATH, evidence)
        print("INPUT_ASSETS_FAIL %s evidence=%s" % (error, EVIDENCE_PATH))
        raise


main()
