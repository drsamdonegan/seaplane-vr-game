import unreal, json
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\probe_foliage_result.json"
r={}
r["foliage_classes"]=[c for c in dir(unreal) if 'Foliage' in c][:30]
r["hism_exists"]=hasattr(unreal,'HierarchicalInstancedStaticMeshComponent')
a=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
r["actor_methods"]=[m for m in dir(a) if 'component' in m.lower()][:40]
try:
    r["ifa_methods"]=[m for m in dir(unreal.InstancedFoliageActor) if not m.startswith('_')][:40]
except Exception as e: r["ifa_err"]=str(e)
try:
    r["ftype_ism"]=hasattr(unreal,'FoliageType_InstancedStaticMesh')
except Exception: pass
# does StaticMeshActor expose its component + can we spawn a HISM-bearing actor?
try:
    r["subsystems"]=[c for c in dir(unreal) if c.endswith('Subsystem') and ('Foliage' in c or 'Actor' in c)][:20]
except Exception: pass
unreal.EditorLevelLibrary.destroy_actor(a)
open(OUT,'w').write(json.dumps(r,indent=2,default=str))
