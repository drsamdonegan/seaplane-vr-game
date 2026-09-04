"""Pines have a much thinner silhouette than the blob crowns they replaced, so the same
count leaves the plateau bald. Clone existing canopy positions with small XY jitter --
this keeps every new tree on ground that was authored for the visible island, which
scattering from the sector collision meshes would not."""
import unreal, os, json, random
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
CFG=json.load(open(os.environ["SEAPLANE_DENSIFY"]))
random.seed(CFG.get("seed",9))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
info={}
# clear previous clones so re-runs do not compound
old=[a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Canopy_Fill_")]
for a in old: eas.destroy_actor(a)
info["removed_previous"]=len(old)
src=[]
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    if "Pine" in c.static_mesh.get_name() and not a.get_actor_label().startswith("Canopy_Fill_"):
        if a.get_editor_property("hidden"): continue
        src.append(a)
info["source_trees"]=len(src)
pines=[]
ar=unreal.AssetRegistryHelpers.get_asset_registry()
for x in ar.get_assets_by_path("/Game/SeaplaneVR/Environment/Trees",recursive=True):
    if str(x.asset_class_path.asset_name)=="StaticMesh":
        m=unreal.EditorAssetLibrary.load_asset(str(x.package_name))
        if m: pines.append(m)
bark=unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Materials/M_Bark_Island")
leaf=unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Materials/"+CFG.get("leaf_mi","MI_Leaves_Mid"))
per=CFG.get("clones_per_tree",2); jit=CFG.get("jitter_m",3.2)*100.0
# spatial grid of existing canopy XY: a clone is only kept if it lands INSIDE the canopy
# body (enough neighbours nearby), otherwise jitter pushes trees off cliff edges into air
cell=jit*2.0
grid={}
for a in src:
    L=a.get_actor_location()
    grid.setdefault((int(L.x//cell),int(L.y//cell)),[]).append((L.x,L.y))
def neighbours(x,y,r):
    gx,gy=int(x//cell),int(y//cell); n=0
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for (px,py) in grid.get((gx+dx,gy+dy),()):
                if (px-x)**2+(py-y)**2 <= r*r: n+=1
    return n
min_nb=CFG.get("min_neighbours",3)
rejected=0
cap=CFG.get("max_clones",4000); made=0
hr=CFG.get("height_range_m",[5.0,11.0])
for a in src:
    if made>=cap: break
    base=a.get_actor_location()
    for k in range(per):
        if made>=cap: break
        p=random.choice(pines)
        nx=base.x+random.uniform(-jit,jit); ny=base.y+random.uniform(-jit,jit)
        if neighbours(nx,ny,jit*2.2) < min_nb:
            rejected+=1
            continue
        loc=unreal.Vector(nx, ny, base.z+random.uniform(-0.3,0.1)*100.0)
        act=eas.spawn_actor_from_class(unreal.StaticMeshActor, loc,
                                       unreal.Rotator(0,0,random.uniform(0,360)))
        act.set_actor_label("Canopy_Fill_%05d"%made)
        c=act.static_mesh_component
        c.set_static_mesh(p)
        for i in range(c.get_num_materials()):
            c.set_material(i, bark if i==0 else leaf)
        c.set_editor_property("cast_shadow",True)
        try: c.set_editor_property("collision_enabled",unreal.CollisionEnabled.NO_COLLISION)
        except Exception: pass
        mh=p.get_bounds().box_extent.z*2.0
        tgt=random.uniform(*hr)*100.0
        s=(tgt/mh) if mh>1e-3 else 1.0
        act.set_actor_scale3d(unreal.Vector(s,s,s))
        made+=1
info["clones"]=made
info["rejected_off_canopy"]=rejected

# Isolated canopy trees sit past the cliff edge and read as floating now that the crowns
# are thin pines rather than overlapping blobs. Hide any with too few neighbours.
iso=0
allc=[]
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if c and c.static_mesh and "Pine" in c.static_mesh.get_name():
        L=a.get_actor_location(); allc.append((a,L.x,L.y))
g2={}
cell2=CFG.get("isolate_radius_m",9.0)*100.0
for (a,x,y) in allc: g2.setdefault((int(x//cell2),int(y//cell2)),[]).append((x,y))
r2=(CFG.get("isolate_radius_m",9.0)*100.0)**2
for (a,x,y) in allc:
    gx,gy=int(x//cell2),int(y//cell2); n=0
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for (px,py) in g2.get((gx+dx,gy+dy),()):
                if (px-x)**2+(py-y)**2<=r2: n+=1
    if n < CFG.get("isolate_min",4):
        a.set_editor_property("hidden",True); iso+=1
info["hidden_isolated"]=iso
info["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","densify.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
