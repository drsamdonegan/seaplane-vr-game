"""Engine-free rollout controls; actual arrays, synthetic native streams only."""
from pathlib import Path
import argparse
import ast
import copy
import json
import sys
import tempfile
import types
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("--support-root", type=Path)
args = parser.parse_args()
ROOT = Path(__file__).resolve().parents[2]
SUPPORT = args.support_root.resolve() if args.support_root else ROOT
sys.path.append(str(SUPPORT / "scripts/game"))
import foliage_rollout_profile as c
import verify_foliage_rollout as v
import foliage_rollout_recovery as recovery
import make_foliage_triangle_bounds as bounds_generator

checks = []
def check(name, value):
    if not value: raise AssertionError(name)
    checks.append(name)

def reject(name, fn):
    try: fn()
    except (ValueError, KeyError): checks.append(name)
    else: raise AssertionError("negative accepted: " + name)

contract = c.profile(ROOT, SUPPORT)
plan = contract["plan"]
supplemental = json.loads((ROOT / c.TRIANGLE_BOUNDS).read_text())
check("pinned63 triangle bounds reproduce serialized source", bounds_generator.build() == supplemental)
small_vertices=np.array([[0.,0.,0.],[1.,0.,0.],[0.,1.,0.],[0.,0.,1000.]])
small_faces=np.array([[0,1,2]],dtype=np.int32)
measured=bounds_generator.facts(small_vertices,small_faces)
check("unused extremal control point excluded only from corner bounds", measured["unused_control_point_count"]==1
    and measured["all_control_point_bounds_unreal_cm"][1][2]==1000 and measured["triangle_bounds_unreal_cm"][1][2]==0)
expected_bounds={"bounds_unreal_cm":measured["all_control_point_bounds_unreal_cm"],"triangle_bounds_unreal_cm":measured["triangle_bounds_unreal_cm"]}
c.check_triangle_bounds(measured["triangle_bounds_unreal_cm"],expected_bounds)
check("triangle referenced bounds accepted at unchanged tolerance",True)
reject("all-point bounds cannot substitute visible triangle bounds",lambda:c.check_triangle_bounds(measured["all_control_point_bounds_unreal_cm"],expected_bounds))
bad=copy.deepcopy(measured["triangle_bounds_unreal_cm"]);bad[1][0]+=.021
reject("real triangle extent error remains rejected",lambda:c.check_triangle_bounds(bad,expected_bounds))
reject("invalid topology cannot hide lost geometry",lambda:bounds_generator.facts(small_vertices,np.array([[0,1,4]])))
reject("empty triangles cannot yield vacuous bounds",lambda:bounds_generator.facts(small_vertices,np.empty((0,3),dtype=int)))
preserved=recovery.evidence(SUPPORT)
check("exact failed receipt archive and saved16 still pinned",len(preserved["saved"])==16)
for label,mutate in (("partial promoted to success",lambda x:x.update(ok=True,status="NATIVE_COLLECTED_HOST_PENDING")),
    ("missing saved-prefix row",lambda x:x["rows"].pop(c.NAMES[5])),
    ("failed row claimed saved",lambda x:x["rows"][c.NAMES[16]].update(package_sha256="0"*64)),
    ("wrong prior process",lambda x:x.update(editor_pid=999)),
    ("prefix stage substituted",lambda x:x["rows"][c.NAMES[5]].update(mode="AUDIT"))):
    altered=copy.deepcopy(preserved["receipt"]);mutate(altered)
    reject(label,lambda altered=altered:recovery.prefix(altered))
native_prefix=[]
for index,spec in enumerate(plan["prototypes"][:16]):
    result=v.verify_row(SUPPORT,spec,preserved["receipt"]["rows"][spec["prototype"]],"AUDIT" if index==0 else "IMPORT",recovery.FAILED_RUN+f"-{index:02d}")
    native_prefix.append(result)
    check(spec["prototype"]+" actual saved native source/render correspondence",len(result["lower_lods"])==3)
failed_spec=plan["prototypes"][16]["lods"][1]
failed_stream=SUPPORT/"unreal/SeaplaneVR/Saved/FoliagePilot/foliage-rollout-import-1-16-lod1/derivative_SM_Veg_broadleaf_rim_04_LOD1.bin"
check("failedLOD1 raw native stream exact identity",c.sha(failed_stream)=="23b17d2ab06e63bdcab54261db4c99754afdac7048a3133e23b9c3a5e7b8568f")
with np.load(ROOT/failed_spec["serialized_arrays"]["file"],allow_pickle=False) as source:
    failed_data={k:source[k].copy() for k in source.files}
adapted_failed={"verts":failed_data["vertices_cm"]/100,"faces":failed_data["faces"],"loop_vertices":failed_data["faces"].reshape(-1)}
failed_measured=[]
for stage,(corners,uv) in zip(("source","render"),v.pilot.nav.read_binary(failed_stream)):
    extent=[corners[:,:,:3].reshape(-1,3).min(0).tolist(),corners[:,:,:3].reshape(-1,3).max(0).tolist()]
    c.check_triangle_bounds(extent,failed_spec)
    correspondence=v.pilot.nav.compare(adapted_failed,corners,uv,stage,0,failed_data["corner_normals"])
    failed_measured.append({"stage":stage,"bounds_cm":extent,**correspondence})
    check("failedLOD1 actual "+stage+" triangle extent and complete correspondence",True)
check("fixed21 order and18367 instances", len(plan["prototypes"]) == 21 and sum(r["instance_count"] for r in plan["prototypes"]) == 18367)
check("accepted pilot bytes retained", c.sha(c.package(SUPPORT, c.NAMES[0])) == c.PILOT_SHA)
check("native extension profile binding", c.sha(ROOT / c.NATIVE) == c.NATIVE_SHA)
native = json.loads((ROOT / c.NATIVE).read_text())
check("exact42 native whitelist", len(set(native["exact_mesh_paths"])) == 42 and tuple(native["names"]) == c.NAMES)
nav_pin = next(r["sha256"] for r in plan["reviewed_helper_sources"] if r["file"].endswith("SeaplaneNavigationAuditLibrary.cpp"))
check("historical107 native collector unchanged", c.sha(SUPPORT / "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneNavigationAuditLibrary.cpp") == nav_pin)
all_ids = []
for spec in plan["prototypes"]:
    poses = c.poses(ROOT, spec)
    all_ids.extend(p[0] for p in poses)
    for expected in poses:
        c.verify_pose(expected[1] + expected[2] + expected[3], expected)
    check(spec["prototype"] + " source poses/count/frame", len(poses) == spec["instance_count"])
    expected = poses[0]
    actual = expected[1] + expected[2] + expected[3]
    equivalent = actual.copy(); equivalent[3:7] = [-x for x in equivalent[3:7]]
    c.verify_pose(equivalent, expected)
    check(spec["prototype"] + " quaternion sign equivalence", True)
    for lod in spec["lods"][1:]:
        with np.load(ROOT / lod["serialized_arrays"]["file"], allow_pickle=False) as npz:
            data = {k: npz[k].copy() for k in npz.files}
        actual_corners = np.ones((lod["triangles"],3,10),dtype=np.float32)
        actual_corners[:,:,:3] = (data["vertices_cm"] * [1,-1,1])[data["faces"]]
        actual_corners[:,:,3:6] = (data["corner_normals"] * [1,-1,1]).reshape(-1,3,3)
        adapted = {"verts": data["vertices_cm"]/100,"faces":data["faces"],"loop_vertices":data["faces"].reshape(-1)}
        for stage in ("source","render"):
            result = v.pilot.nav.compare(adapted,actual_corners,0,stage,0,data["corner_normals"])
            check(f"{spec['prototype']} LOD{lod['lod']} synthetic {stage}",result["triangles"] == lod["triangles"])
        result = v.pilot.compare_membership(data,actual_corners,data["material_indices"],lod["material_slots"],lod["material_slots"])
        check(f"{spec['prototype']} LOD{lod['lod']} named triangle membership",result["material_membership_equal"])
check("all18367 IDs globally unique",len(all_ids)==len(set(all_ids))==18367)
surface={"schema":"production-aircraft-surfaces-v1","mode":"AUDIT","run_id":"surface-audit","map":c.MAP,
    "ok":True,"result":"FRESH_TEN_OVERRIDES_VERIFIED","acceptance_eligible":False,"fresh_process_audit":True,
    "protected_unchanged":True,"source_inputs_unchanged":True,"component_paths":{str(i):"component"+str(i) for i in range(10)},"map_sha256":"a"*64}
c.validate_surface_checkpoint(surface,"surface-audit","a"*64);check("fresh surface checkpoint accepted",True)
for label,change in (("failed surface audit",{"ok":False}),("wrong surface map",{"map_sha256":"b"*64}),
    ("nonfresh surface checkpoint",{"fresh_process_audit":False}),("duplicate surface identities",{"component_paths":{str(i):"same" for i in range(10)}})):
    reject(label,lambda change=change:c.validate_surface_checkpoint({**surface,**change},"surface-audit","a"*64))
for label,index,value in (("extra tree scale",7,1.1),("missing Y reflection",1,-actual[1]),("double units",0,actual[0]*100),
                          ("invalid quaternion",6,0.),("nonfinite pose",2,float("nan"))):
    bad=actual.copy();bad[index]=value
    reject(label,lambda bad=bad:c.verify_pose(bad,expected))
bad=copy.deepcopy(spec);bad["expected_world_poses_digest"]="0"*64
reject("reordered/substituted source digest",lambda:c.poses(ROOT,bad))
reject("unknown prototype",lambda:c.package(ROOT,"SM_Veg_unknown_00"))
for name in ("", "../x", "a"*41, "x y"):
    reject("unsafe operation ID "+repr(name),lambda name=name:c.safe_run(name))

folder_root=ROOT/"docs/audits/2026-09-05-foliage-native-rollout"
with tempfile.TemporaryDirectory(prefix="host-fixture-",dir=folder_root) as folder:
    folder=Path(folder)
    for name in c.NAMES:
        for role,lod,prefix in (("original",0,"/Game/Generated/Island/Foliage"),("derivative",3,c.DESTINATION)):
            native_id="a"*40+"-20-final"
            path=folder/"unreal/SeaplaneVR/Saved/FoliagePilot"/native_id/f"{role}_{name}_LOD{lod}.bin"
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b"identity fixture only")
            row={"ok":True,"schema":"foliage-pilot-native-v1","acceptance_eligible":False,"run_id":native_id,
                 "role":role,"mesh":prefix+"/"+name+"."+name,"lod":lod,"file":str(path),"sha256":c.sha(path)}
            check("native exact identity "+role+" "+name,c.native_file(folder,row,native_id)==path.resolve())
    for label,change in (("unknown prefixed native",{"mesh":c.DESTINATION+"/SM_Veg_unknown_00.SM_Veg_unknown_00"}),
        ("nested native path",{"mesh":row["mesh"].replace("/SM_Veg_","/Nested/SM_Veg_")}),
        ("wrong native LOD",{"lod":4}),("stale native hash",{"sha256":"0"*64}),
        ("failed native result",{"ok":False}),("unbound run",{"run_id":"other"})):
        reject(label,lambda change=change:c.native_file(folder,{**row,**change},native_id))

# Import source with an empty Unreal namespace only; no API is supplied or called.
sys.modules["unreal"]=types.ModuleType("unreal")
import place_foliage_rollout as placement
fake_nav=types.SimpleNamespace(C=types.SimpleNamespace(equal=lambda a,b,label:c.require(a==b,label)))
before={"actors":{"cockpit":{"mesh":"retained","materials":["paint"],"transform":[1,2,3]}},"world_defaults":{"game_mode":"Journey"},"supplemental":{"fog":True}}
after=copy.deepcopy(before);after["actors"]["new_tree"]={"mesh":"tree"}
placement.preserve(fake_nav,before,after,["new_tree"]);check("preserve complete original scene with exact addition",True)
for label,mutate in (("changed cockpit mesh",lambda x:x["actors"]["cockpit"].update(mesh="wrong")),
    ("changed cockpit material",lambda x:x["actors"]["cockpit"].update(materials=["wrong"])),
    ("unexpected actor",lambda x:x["actors"].update(extra={})),
    ("changed world default",lambda x:x["world_defaults"].update(game_mode="wrong")),
    ("changed supplemental",lambda x:x["supplemental"].update(fog=False))):
    bad=copy.deepcopy(after);mutate(bad)
    reject(label,lambda bad=bad:placement.preserve(fake_nav,before,bad,["new_tree"]))
for filename in ("foliage_rollout_profile.py","foliage_rollout_recovery.py","make_foliage_triangle_bounds.py","import_foliage_rollout.py","verify_foliage_rollout.py","place_foliage_rollout.py","foliage_rollout_selftest.py"):
    ast.parse(Path(__file__).with_name(filename).read_text());check("static parse "+filename,True)
report={"schema":1,"status":"HOST_ROLLOUT_CONTROLS_PASS","acceptance_eligible":False,"checks":checks,"count":len(checks),
    "source_plan_sha256":c.PLAN_SHA,"native_profile_sha256":c.NATIVE_SHA,
    "script_hashes":{name:c.sha(Path(__file__).with_name(name)) for name in
        ("foliage_rollout_profile.py","foliage_rollout_recovery.py","make_foliage_triangle_bounds.py","import_foliage_rollout.py","verify_foliage_rollout.py","place_foliage_rollout.py","foliage_rollout_selftest.py")},
    "actual_preserved_native_prefix":native_prefix,"failed_receipt_sha256":recovery.FAILED_SHA,
    "actual_failed_lod1_triangle_correspondence":failed_measured,
    "archive_manifest_sha256":recovery.ARCHIVE_SHA,"triangle_bounds_sha256":c.TRIANGLE_BOUNDS_SHA,
    "limits":"Host controls plus actual saved16 native correspondence from failed cycle1. Recovery5/fresh21/HISM/visual/performance remain unrun; original batch remains FAIL."}
(folder_root/"cycle-2/host-controls.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
print(json.dumps({"status":report["status"],"checks":len(checks)}))
