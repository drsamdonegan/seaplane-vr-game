"""Author the twenty journey actions, six contexts and config through a fixed MCP entrypoint.

New assets only on APPLY. AUDIT is read-only and verifies every serialized mapping/modifier,
action type, reset hold and config reference. Device/behavior acceptance is separate.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import re
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("journey_input_profile", HERE / "journey_input_profile.py")
profile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(profile)
MODE = os.environ.get("SEAPLANE_JOURNEY_INPUT_MODE", "AUDIT")
EVIDENCE = Path(os.environ.get("SEAPLANE_JOURNEY_INPUT_EVIDENCE", str(ROOT / "gates/journey_input.json")))

def require(value, message):
    if not value:
        raise RuntimeError(message)

def path(name):
    return profile.PACKAGE + "/" + name

def enum_member(enum_class, name):
    snake = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    snake = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", snake).upper()
    return getattr(enum_class, snake)

def new_modifier(kind, outer):
    if kind in ("negate", "negate_y"):
        obj = unreal.new_object(unreal.InputModifierNegate, outer=outer)
        obj.set_editor_property("x", kind == "negate")
        obj.set_editor_property("y", True)
        obj.set_editor_property("z", kind == "negate")
    elif kind == "swizzle_y":
        obj = unreal.new_object(unreal.InputModifierSwizzleAxis, outer=outer)
        obj.set_editor_property("order", unreal.InputAxisSwizzle.YXZ)
    elif kind == "deadzone":
        obj = unreal.new_object(unreal.InputModifierDeadZone, outer=outer)
        obj.set_editor_property("lower_threshold", profile.DEADZONE[0])
        obj.set_editor_property("upper_threshold", profile.DEADZONE[1])
        obj.set_editor_property("type", unreal.DeadZoneType.RADIAL)
    else:
        raise RuntimeError("Unknown modifier " + kind)
    return obj

def modifier_kind(obj):
    if isinstance(obj, unreal.InputModifierNegate):
        xyz = tuple(bool(obj.get_editor_property(axis)) for axis in ("x", "y", "z"))
        require(xyz in ((True, True, True), (False, True, False)), "Unexpected negation axes")
        return "negate" if xyz[0] else "negate_y"
    if isinstance(obj, unreal.InputModifierSwizzleAxis):
        require(obj.get_editor_property("order") == unreal.InputAxisSwizzle.YXZ, "Wrong swizzle")
        return "swizzle_y"
    if isinstance(obj, unreal.InputModifierDeadZone):
        require(all(abs(float(obj.get_editor_property(key)) - val) < 1e-6 for key, val in
                    zip(("lower_threshold", "upper_threshold"), profile.DEADZONE)), "Wrong deadzone")
        require(obj.get_editor_property("type") == unreal.DeadZoneType.RADIAL, "Wrong deadzone type")
        return "deadzone"
    raise RuntimeError("Unexpected mapping modifier " + obj.get_class().get_name())

def mappings(context):
    return list(context.get_editor_property("default_key_mappings").get_editor_property("mappings"))

def main():
    report = {"result": "FAIL", "ok": False, "mode": MODE, "acceptance_eligible": False,
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                (Path(__file__), HERE / "journey_input_profile.py")}}
    try:
        require(MODE in ("APPLY", "AUDIT"), "Unknown mode")
        # UE 5.8 UKismetInputLibrary has ScriptName="InputLibrary".
        # Resolve all registered keys before allocating any asset.
        registered_keys = {}
        for rows in profile.MAPPINGS.values():
            for _, key_name, _ in rows:
                key = unreal.Key()
                key.set_editor_property("key_name", key_name)
                require(unreal.InputLibrary.key_is_valid(key), "Unregistered engine key " + key_name)
                registered_keys[key_name] = key
        expected_names = ["IA_" + n for n, _ in profile.ACTIONS] + [n for _, n in profile.CONTEXTS] + ["DA_JourneyInput"]
        existing = {name: unreal.EditorAssetLibrary.load_asset(path(name)) for name in expected_names
                    if unreal.EditorAssetLibrary.does_asset_exist(path(name))}
        require(not existing or len(existing) == len(expected_names), "Partial destination; inspect/repair before retry")
        create = not existing and MODE == "APPLY"
        require(create or len(existing) == len(expected_names), "Journey input assets missing")
        actions, contexts = {}, {}
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        for semantic, value in profile.ACTIONS:
            name = "IA_" + semantic
            asset = tools.create_asset(name, profile.PACKAGE, unreal.InputAction, unreal.InputAction_Factory()) if create else existing[name]
            require(isinstance(asset, unreal.InputAction), "Wrong action class " + name)
            if create:
                asset.set_editor_property("value_type", getattr(unreal.InputActionValueType, value))
                asset.set_editor_property("accumulation_behavior", unreal.InputActionAccumulationBehavior.CUMULATIVE
                    if semantic in profile.CUMULATIVE_ACTIONS else unreal.InputActionAccumulationBehavior.TAKE_HIGHEST_ABSOLUTE_VALUE)
                asset.set_editor_property("modifiers", [])
                asset.set_editor_property("triggers", [])
                if semantic == "Reset":
                    hold = unreal.new_object(unreal.InputTriggerHold, outer=asset)
                    hold.set_editor_property("hold_time_threshold", profile.RESET_HOLD_SECONDS)
                    hold.set_editor_property("is_one_shot", True)
                    asset.set_editor_property("triggers", [hold])
            actions[semantic] = asset
        for semantic, name in profile.CONTEXTS:
            asset = tools.create_asset(name, profile.PACKAGE, unreal.InputMappingContext, unreal.InputMappingContext_Factory()) if create else existing[name]
            require(isinstance(asset, unreal.InputMappingContext), "Wrong context class " + name)
            if create:
                for action, key_name, _ in profile.MAPPINGS[semantic]:
                    asset.map_key(actions[action], registered_keys[key_name])
                rows = mappings(asset)
                require(len(rows) == len(profile.MAPPINGS[semantic]), "MapKey count mismatch")
                for row, (_, _, kinds) in zip(rows, profile.MAPPINGS[semantic]):
                    row.set_editor_property("modifiers", [new_modifier(k, asset) for k in kinds])
                    row.set_editor_property("triggers", [])
                data = unreal.InputMappingContextMappingData()
                data.set_editor_property("mappings", rows)
                asset.set_editor_property("default_key_mappings", data)
                asset.set_editor_property("mapping_profile_overrides", {})
            contexts[semantic] = asset
        if create:
            factory = unreal.DataAssetFactory()
            factory.set_editor_property("data_asset_class", unreal.JourneyInputConfig)
            config = tools.create_asset("DA_JourneyInput", profile.PACKAGE, unreal.JourneyInputConfig, factory)
            config.set_editor_property("actions", {enum_member(unreal.JourneyAction, n): a for n, a in actions.items()})
            config.set_editor_property("contexts", {enum_member(unreal.JourneyContext, n): a for n, a in contexts.items()})
        else:
            config = existing["DA_JourneyInput"]
        require(isinstance(config, unreal.JourneyInputConfig), "Wrong config class")
        for semantic, value in profile.ACTIONS:
            asset = actions[semantic]
            require(asset.get_editor_property("value_type") == getattr(unreal.InputActionValueType, value), "Wrong action type " + semantic)
            require(asset.get_editor_property("accumulation_behavior") ==
                    (unreal.InputActionAccumulationBehavior.CUMULATIVE if semantic in profile.CUMULATIVE_ACTIONS
                     else unreal.InputActionAccumulationBehavior.TAKE_HIGHEST_ABSOLUTE_VALUE), "Wrong accumulation " + semantic)
            require(not list(asset.get_editor_property("modifiers")), "Unexpected action modifiers")
            triggers = list(asset.get_editor_property("triggers"))
            if semantic == "Reset":
                require(len(triggers) == 1 and isinstance(triggers[0], unreal.InputTriggerHold), "Reset hold missing")
                require(abs(triggers[0].get_editor_property("hold_time_threshold") - profile.RESET_HOLD_SECONDS) < 1e-6
                        and triggers[0].get_editor_property("is_one_shot"), "Wrong reset hold")
            else:
                require(not triggers, "Unexpected action trigger")
        readback = {}
        for semantic, asset in contexts.items():
            rows = []
            for row in mappings(asset):
                action = row.get_editor_property("action")
                require(action.get_path_name() == path(action.get_name()) + "." + action.get_name(), "Foreign action reference")
                require(not list(row.get_editor_property("triggers")), "Unexpected mapping trigger")
                rows.append((action.get_name().removeprefix("IA_"), str(row.get_editor_property("key").get_editor_property("key_name")),
                             [modifier_kind(m) for m in row.get_editor_property("modifiers")]))
            require(rows == profile.MAPPINGS[semantic], "Mapping mismatch " + semantic)
            require(not asset.get_editor_property("mapping_profile_overrides"), "Unexpected mapping overrides")
            readback[semantic] = rows
        require(dict(config.get_editor_property("actions")) == {enum_member(unreal.JourneyAction, n): a for n, a in actions.items()}, "Config actions differ")
        require(dict(config.get_editor_property("contexts")) == {enum_member(unreal.JourneyContext, n): a for n, a in contexts.items()}, "Config contexts differ")
        if create:
            for name in expected_names:
                require(unreal.EditorAssetLibrary.save_asset(path(name), only_if_is_dirty=False), "Save failed " + name)
        report.update(result="PASS", ok=True, action="created" if create else "audit", actions=20, contexts=6,
                      mappings=readback, reserved_unbound=profile.UNBOUND_RESERVED,
                      runtime_unimplemented_at_recipe=profile.RUNTIME_UNIMPLEMENTED_AT_RECIPE,
                      device_binding_status="UNVERIFIED: OpenXR profile emulation candidate; real Sense test required")
    except Exception as error:
        report.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

main()
