"""Bounded host policy checks; measured billboard flags and synthetic primitive scopes."""
from pathlib import Path
import ast
import copy
import hashlib
import json
import sys
import types

sys.modules["unreal"] = types.ModuleType("unreal")
import place_foliage_rollout as placement

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "docs/audits/2026-09-05-foliage-native-rollout/placement-cycle-2"
checks = []


def check(name, condition):
    if not condition: raise AssertionError(name)
    checks.append(name)


def reject(name, rows):
    try: placement.classify_primitives(rows)
    except (ValueError, KeyError): checks.append(name)
    else: raise AssertionError("accepted invalid scope: "+name)


raw = (HERE / "billboard-properties.json").read_bytes()
check("exact root-owned native billboard flags", hashlib.sha256(raw).hexdigest() == "e020ca038a71902ced8f8b0dab4b72ef9f4e5b67d8d8535445a35eee81219ab6")
measured = json.loads(json.loads(raw)["returnValue"])
body = measured["bodyInstance"]
billboard = {"path": "actor.editor_sprite", "class": "/Script/Engine.BillboardComponent",
    **{python:measured[native] for python,native in (("is_editor_only","bIsEditorOnly"),
        ("hidden_in_game","bHiddenInGame"),("visible","bVisible"),("generate_overlap_events","bGenerateOverlapEvents"),
        ("render_in_main_pass","bRenderInMainPass"),("cast_shadow","castShadow"))},
    "collision_profile": body["collisionProfileName"], "no_collision": body["collisionEnabled"] == "NoCollision",
    "simulating_physics": body["bSimulatePhysics"], "body_simulate_physics": body["bSimulatePhysics"], "auto_weld": body["bAutoWeld"]}
hism = {**billboard, "path": "actor.hism", "class": "/Script/Engine.HierarchicalInstancedStaticMeshComponent",
        "is_editor_only": False, "hidden_in_game": False, "cast_shadow": True}
check("one runtime HISM template allowed", placement.classify_primitives([hism])["editor_decoration_count"] == 0)
check("one HISM plus measured inert sprite allowed", placement.classify_primitives([hism,billboard])["editor_decoration_count"] == 1)
check("classification independent of enumeration order", placement.classify_primitives([billboard,hism])["runtime_hism"] == hism["path"])
reject("missing runtime HISM", [billboard])
reject("empty primitive scope", [])
reject("second runtime HISM", [hism,{**hism,"path":"actor.hism2"}])
reject("editor-only HISM is not a runtime renderer", [{**hism,"is_editor_only":True},billboard])
reject("extra runtime static mesh", [hism,{**billboard,"class":"/Script/Engine.StaticMeshComponent","is_editor_only":False}])
reject("hidden editor mesh is not approved billboard", [hism,{**billboard,"class":"/Script/Engine.StaticMeshComponent"}])
reject("second editor decoration", [hism,billboard,{**billboard,"path":"actor.sprite2"}])
reject("duplicate primitive path", [hism,{**billboard,"path":hism["path"]}])
for key in ("is_editor_only","hidden_in_game","visible","generate_overlap_events","render_in_main_pass",
            "cast_shadow","no_collision","simulating_physics","body_simulate_physics","auto_weld"):
    reject("unapproved billboard "+key, [hism,{**billboard,key:not billboard[key]}])
reject("colliding profile", [hism,{**billboard,"collision_profile":"BlockAll"}])
missing=copy.deepcopy(billboard);missing.pop("is_editor_only")
reject("unknown editor-only state fails closed", [hism,missing])
ast.parse(Path(placement.__file__).read_text())
check("placement source parses without engine import", True)
result={"schema":"foliage-placement-primitive-controls-v1","status":"HOST_POLICY_CONTROLS_PASS","acceptance_eligible":False,
    "count":len(checks),"checks":checks,"measured_billboard_properties_sha256":hashlib.sha256(raw).hexdigest(),
    "source_sha256":{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (__file__,placement.__file__)},
    "limits":"Native flags were read by root; host scopes are synthetic. No Blueprint-template API, spawn, placement, save/reload or HISM runtime call performed here."}
(HERE / "host-controls.json").write_bytes((json.dumps(result,indent=2)+"\n").encode())
print(json.dumps({"status":result["status"],"checks":len(checks)}))
