"""Host-only regression: replace the live HISM on every editor-property notification."""
from pathlib import Path
import hashlib
import json
import sys
import types

U = types.ModuleType("unreal")
sys.modules["unreal"] = U
import place_foliage_rollout as P
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs/audits/2026-09-05-foliage-native-rollout/placement-next-pass-bindings"
checks=[]


def check(label,value):
    if not value: raise AssertionError(label)
    checks.append(label)


class Body:
    def __init__(self, values, owner=None): self.values,self.owner=dict(values),owner
    def copy(self): return Body(self.values)
    def set_editor_property(self,key,value):
        if self.owner is not None: raise AssertionError("owner-backed BodyInstance view edited")
        self.values[key]=value


class Asset:
    def __init__(self,path): self.path=path
    def get_path_name(self): return self.path
    def get_editor_property(self,key):
        if key != "static_materials": raise KeyError(key)
        return [types.SimpleNamespace(get_editor_property=lambda name:"MAT_Bark")]


class Component:
    def __init__(self,actor,props=None):
        self.actor=actor;self.count=0
        self.props=dict(props) if props else {"static_mesh":None,"instancing_random_seed":0,
            "instance_start_cull_distance":0,"instance_end_cull_distance":0,"bounds_scale":1.0,
            "body_instance":{"auto_weld":True,"simulate_physics":False}}
    def valid(self):
        if self is not self.actor.live: raise AssertionError("stale reconstructed component used")
    def get_owner(self): self.valid();return self.actor
    def get_path_name(self): self.valid();return self.actor.get_path_name()+".HISM"
    def get_instance_count(self): self.valid();return self.count
    def get_editor_property(self,key):
        self.valid();return Body(self.props[key],self) if key=="body_instance" else self.props[key]
    def set_editor_property(self,key,value):
        self.valid();self.actor.events.append("editor:"+key)
        props=dict(self.props);props[key]=value.values.copy() if isinstance(value,Body) else value
        self.actor.live=Component(self.actor,props)  # Same UObject path; a replacement wrapper and empty data.
    def __getattr__(self,method):
        mapping={"set_mobility":"mobility","set_static_mesh":"static_mesh",
            "set_collision_profile_name":"collision_profile","set_collision_enabled":"collision_enabled","set_cast_shadow":"cast_shadow",
            "set_visibility":"visible","set_hidden_in_game":"hidden_in_game","set_render_in_main_pass":"render_in_main_pass"}
        def call(*args):
            self.valid();self.actor.events.append("public:"+method)
            if method=="set_cull_distances":
                if not self.actor.bad_cull:self.props.update(instance_start_cull_distance=args[0],instance_end_cull_distance=args[1])
            elif method=="set_material":self.props["material"+str(args[0])]=args[1]
            elif method=="set_bounds_scale":self.props["bounds_scale"]=args[0]
            elif method in mapping:self.props[mapping[method]]=args[0]
            else:raise AttributeError(method)
        if method in mapping or method in ("set_cull_distances", "set_material", "set_bounds_scale"):return call
        raise AttributeError(method)
    def add_instances(self,transforms,return_indices,world_space,update_navigation):
        self.valid();self.actor.events.append("add_instances")
        if (return_indices,world_space,update_navigation)!=(False,True,False):raise AssertionError("instance API options changed")
        self.count=len(transforms)-(1 if self.actor.drop else 0)


class Actor:
    def __init__(self,bad_cull=False,drop=False):
        self.bad_cull,self.drop,self.events=bad_cull,drop,[];self.live=Component(self)
    def get_components_by_class(self,kind):return [self.live]
    def get_path_name(self):return "synthetic_actor"


U.HierarchicalInstancedStaticMeshComponent=Component
U.ComponentMobility=types.SimpleNamespace(MOVABLE="Movable")
U.CollisionEnabled=types.SimpleNamespace(NO_COLLISION="NoCollision")
U.Name=str
U.load_asset=lambda path:Asset(path)
spec={"derivative_mesh_proposed":"/Game/FixedMesh.FixedMesh","material_mapping":{"MAT_Bark":"/Game/FixedBark.FixedBark"}}
settings={"cast_shadow":True,"instancing_seed":42173,"start_cull_distance_cm":0,"end_cull_distance_cm":150000}
actor=Actor();steps=[]
P.populate_hism(actor,spec,settings,[1,2,3],steps)
check("live replacement component retains all requested instances",actor.live.count==3)
check("body copy sets flags without touching owner-backed view",actor.live.props["body_instance"]=={"auto_weld":False,"simulate_physics":False})
check("editor notifications replace component and are reacquired",sum(r.get("same_python_wrapper_as_write_target") is False for r in steps)==4)
check("all editor writes precede public setters and addition",actor.events[:4]==["editor:body_instance","editor:generate_overlap_events","editor:cast_dynamic_shadow","editor:instancing_random_seed"]
    and all(not e.startswith("editor:") for e in actor.events[4:]))
check("overlap disabled without an unavailable Python method",actor.live.props["generate_overlap_events"] is False
    and not hasattr(actor.live,"set_generate_overlap_events"))
check("native bounds refresh follows population at unchanged scale",actor.events[-2:]==["add_instances","public:set_bounds_scale"] and actor.live.props["bounds_scale"]==1.0)
check("live count trace is empty until final addition",all(r["instance_count"]==0 for r in steps[:-2]) and all(r["instance_count"]==3 for r in steps[-2:]))
check("live seed and cull survive",actor.live.props["instancing_random_seed"]==42173 and actor.live.props["instance_end_cull_distance"]==150000)
check("identity trace distinguishes wrappers even when paths remain equal",len({r["component"] for r in steps})==1 and any(r.get("same_python_wrapper_as_write_target") is False for r in steps))
for label,broken in (("lost cull readback refuses before instances",Actor(bad_cull=True)),("dropped live instances refused immediately",Actor(drop=True))):
    trace=[]
    try:P.populate_hism(broken,spec,settings,[1,2,3],trace)
    except ValueError:checks.append(label)
    else:raise AssertionError(label)
    check(label+" preserves stage and count facts",bool(trace) and "instance_count" in trace[-1])
    if broken.bad_cull:check("failed configuration never calls AddInstances","add_instances" not in broken.events)
old=Actor();stale=old.live;stale.set_editor_property("instancing_random_seed",1)
try:stale.get_instance_count()
except AssertionError:checks.append("fixture rejects stale-wrapper reuse")
else:raise AssertionError("stale fixture guard ineffective")
# These are capability-check controls only, not proof of native Python exposure.
class BoundMethods:pass
for method in P.HISM_MUTATOR_METHODS:setattr(BoundMethods,method,lambda *args:None)
U.HierarchicalInstancedStaticMeshComponent=BoundMethods
check("class capability preflight accepts complete callable inventory",all(P.hism_python_bindings().values()))
for method in P.HISM_MUTATOR_METHODS:
    setattr(BoundMethods,method,None)
    observed=P.hism_python_bindings()
    check("class capability preflight detects missing "+method,[k for k,v in observed.items() if not v]==[method])
    setattr(BoundMethods,method,lambda *args:None)
check("excluded BlueprintSetter is not a required method","set_generate_overlap_events" not in P.HISM_MUTATOR_METHODS)
OUTPUT.mkdir(parents=True,exist_ok=True)
report={"schema":"foliage-placement-reconstruction-controls-v1","status":"HOST_RECONSTRUCTION_CONTROLS_PASS","acceptance_eligible":False,
    "count":len(checks),"checks":checks,"positive_steps":steps,
    "source_sha256":{Path(p).name:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (__file__,P.__file__)},
    "limits":"Synthetic replacement/stale-wrapper and class-capability controls only; no native Python exposure, population, save/reload or visual/performance pass. Placement remains parked at three attempts this pass."}
(OUTPUT/"host-controls.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
print(json.dumps({"status":report["status"],"checks":len(checks)}))
