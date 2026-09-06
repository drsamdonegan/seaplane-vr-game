"""Read-only fixed five-mesh assignment plan. No Unreal import or scene mutation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
ACTOR_TAG = "navruntime:aircraft"
PROFILE_SHA = "e606efa5e713dd51559f8fbbd97b3b842bc498e877e7509a4692001f1ae7e071"
IMPORT_RECEIPT = "gates/mcp/cockpit-close-import-1/builder.json"
IMPORT_SHA = "8c0c88d9722824c6d221bf508f5411e6460824ddc945c58cf5c6a8f24d629b39"
REOPEN_RECEIPT = "gates/mcp/cockpit-close-fresh-audit-1/builder.json"
REOPEN_SHA = "62750abc09e16e277b631c554c06dbd76fcfc827602680f816e243dbcdfd5fd1"
L1_PROFILE = "scripts/game/aircraft_profiles/s21_l1_recovered.json"
RUNTIME = "artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json"
RUNTIME_SHA = "eaa86b9dbcd8765bc68b90d6f83e28e8c328b37dccd105110098c444b1c41d46"
ROTATION_RUN = "journey-rotation-production-fresh-audit-1"
ROTATION_SHA = "d06a0e596e9db575b286c9532a6ac431e8cd5075869e62401d41af6ed2dff0c6"
ROTATION_MAP_SHA = "5caa67cec7c56fa7bed9e60723e364910e1fc9b8f65ce73ee21ed9bc7b210016"


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def close(a, b):
    return len(a) == len(b) and max(abs(x-y) for x,y in zip(a,b)) <= .001


def make_plan(root=ROOT):
    root = Path(root).resolve()
    spec = importlib.util.spec_from_file_location("production_cockpit_source", HERE / "cockpit_close_profile.py")
    C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
    profile = C.validate(root)
    require(C.identity(profile) == PROFILE_SHA, "close cockpit authored source changed")
    pins = dict(profile["source_pins"])
    rotation_receipt = "gates/mcp/" + ROTATION_RUN + "/builder.json"
    for path, expected in ((IMPORT_RECEIPT,IMPORT_SHA),(REOPEN_RECEIPT,REOPEN_SHA),(RUNTIME,RUNTIME_SHA),(rotation_receipt,ROTATION_SHA)):
        require(sha(root/path) == expected, "frozen proof changed: " + path)
        pins[path] = expected
    created, reopened, runtime = load(root/IMPORT_RECEIPT), load(root/REOPEN_RECEIPT), load(root/RUNTIME)
    rotation = load(root / rotation_receipt)
    require(rotation["schema"] == "journey-rotation-repair-v1" and rotation["target"] == "PRODUCTION"
            and rotation["mode"] == "AUDIT" and rotation["ok"] is True and rotation["result"] == "PASS"
            and rotation["acceptance_eligible"] is False and rotation["fresh_process_audit"] is True
            and rotation["run_id"] == ROTATION_RUN and rotation["map"] == MAP
            and rotation["map_sha256"] == ROTATION_MAP_SHA, "frozen actual production rotation proof differs")
    require(created["result"] == "ASSETS_SAVED_SUMMARY_VERIFIED" and created["mode"] == "APPLY"
            and reopened["result"] == "AUDIT_NOOP_SUMMARY_VERIFIED" and reopened["mode"] == "AUDIT"
            and created["editor_pid"] != reopened["editor_pid"], "distinct successful import/reopen required")
    wanted = {n+".uasset" for n in C.PARTS} | {"M_Cockpit_"+r+".uasset" for r in C.ROLES}
    for receipt in (created,reopened):
        require(receipt["ok"] is True and receipt["acceptance_eligible"] is False
                and receipt["authored_sha256"] == PROFILE_SHA and receipt["protected_unchanged"] is True
                and receipt["dirty_after"] == [] and set(receipt["final_files"]) == wanted,
                "asset summary receipt scope or outcome differs")
    require(created["final_files"] == reopened["final_files"], "reopen changed imported packages")
    for name, expected in reopened["final_files"].items():
        path = "unreal/SeaplaneVR/Content/" + C.DEST[6:] + "/" + name
        require(sha(root/path) == expected, "saved cockpit package changed: " + name)
        pins[path] = expected
    l1 = load(root/L1_PROFILE)
    pins[L1_PROFILE] = sha(root/L1_PROFILE)
    hull = l1["identities"]["Hull"]["world_origin_cm"]
    require(close(hull, [0,0,15.000000953674316]), "unexpected baseline Hull frame")
    assignments = []
    for name in C.PARTS:
        identity, row = l1["identities"][name], profile["parts"][name]
        require(identity["parent"] not in l1["meshes"] and identity["rotation_deg"] == [0,0,0]
                and identity["scale"] == [1,1,1], name + " no longer attaches rigidly to PhysicsBody")
        previous = [identity["world_origin_cm"][i]-hull[i] for i in range(3)]
        if name == "Throttle":
            previous = [previous[i] + runtime["throttle_runtime_override"]["unreal_translation_delta_cm"][i] for i in range(3)]
        require(close(previous,row["unreal_hull_origin_cm"]), name + " now needs an unreviewed placement change")
        assignments.append({"part":name,"component_tag":"seaplane-part:"+name,
            "old_mesh":"/Game/SeaplaneVR/Aircraft/S21_L1/"+l1["asset_names"][name],
            "new_mesh":C.DEST+"/"+name,"parent":"PhysicsBody",
            "required_existing_relative_cm":row["unreal_hull_origin_cm"],
            "required_existing_quaternion_xyzw":[0,0,0,1],"required_existing_scale":[1,1,1],
            "allowed_mutation":"StaticMesh reference only; existing material override array must be empty",
            "transform_write":False,"required_used_sections":row["used_material_sections"],
            "material_roles":row["used_material_slots"],"triangles":row["triangles"]})
    stick = profile["parts"]["Stick"]["unreal_hull_origin_cm"]
    pivot = runtime["stick_runtime_grip"]["pivot_in_physics_cm"]
    local_pivot = [pivot[i]-stick[i] for i in range(3)]
    require(close(local_pivot,[0,0,-22.5]), "native stick presenter needs an unreviewed pivot change")
    throttle = profile["parts"]["Throttle"]["unreal_hull_origin_cm"]
    require(throttle[1] == -45 and close(throttle,runtime["anchors"]["throttle_grip_in_physics"]["translation_cm"]),
            "left throttle/grip frame differs")
    return {"schema":"cockpit-production-assignment-plan-v1","status":"SOURCE_READY_BOUND_NATIVE_ROTATION_ASSIGNMENT_PENDING",
        "acceptance_eligible":False,"plan_only":True,"engine_operation_performed":False,
        "map":MAP,"actor_tag":ACTOR_TAG,"actor_class":"/Script/SeaplaneVR.SeaplaneJourneyAircraft",
        "required_actor_count":1,"required_visual_count":28,"required_presenter_count":1,
        "new_static_mesh_component_count":0,"assignments":assignments,
        "asset_evidence":{"import_pid":created["editor_pid"],"fresh_reopen_pid":reopened["editor_pid"],
            "same_saved_packages":13,"native_corners":"UNVERIFIED","live_gauges_or_switches":False},
        "presenter":{"class":"/Script/SeaplaneVR.SeaplaneAircraftPresentationComponent",
            "stick_base_local_cm":local_pivot,"required_native_stick_base_local_cm":[0,0,-22.5],
            "stick_height_cm":45,"stick_travel_cm":12,"throttle_travel_cm":18,
            "stick_grip_in_physics":runtime["anchors"]["stick_grip_in_physics"],
            "throttle_grip_in_physics":runtime["anchors"]["throttle_grip_in_physics"],
            "control_component_replacement_or_reparenting":False,"second_throttle_offset_cm":[0,0,0]},
        "required_production_pose_binding":{"map_sha256":ROTATION_MAP_SHA,"audit_run_id":ROTATION_RUN,"audit_sha256":ROTATION_SHA,
            "required_schema":"journey-rotation-repair-v1","required_target":"PRODUCTION",
            "required_mode":"AUDIT","required_fresh_process_audit":True,
            "rotation_contract":"unreal-pitch-yaw-roll-explicit-keywords-independent-axes-v1",
            "aircraft_world_cm":runtime["aircraft_pose"]["physics_world_unreal_cm"],
            "aircraft_yaw_deg":runtime["aircraft_pose"]["heading_unreal_yaw_deg"]},
        "protected":{"all_blueprints":True,"fixture_map":True,"imported_mesh_material_packages":True,
            "traversal_26ucx":True,"all_anchors_physics_data_inputs_and_reviewed_flags":True,
            "all_other_world_actors_and_components":True,"default_maps":True},
        "clearance":{"current_simple_query_collision":"preserve exact asset/transform/profile/responses; no changes",
            "new_visual_vs_head_hands_and_control_sweeps":"UNVERIFIED; must be inspected independently of query clearance",
            "head_radius_cm":10,"hand_radius_cm":4,"upper_seat_adjustment_obstruction":"retain runtime rejection; never mark complete envelope clear"},
        "source_and_saved_asset_pins":pins}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    plan=make_plan(args.source_root)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(plan,stream,indent=2,allow_nan=False);stream.write("\n")
    print(json.dumps({"result":plan["status"],"file":str(args.output),"sha256":sha(args.output)}))
