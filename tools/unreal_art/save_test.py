import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
out={}
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world=ues.get_editor_world()
out["world"]=str(world.get_name()) if world else None
cube=unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
a=eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0,0,20000))
a.set_actor_label("ZZZ_SaveProbe")
a.static_mesh_component.set_static_mesh(cube)
a.set_actor_scale3d(unreal.Vector(20,20,20))
out["spawned"]=a.get_actor_label()
out["count_before_save"]=sum(1 for x in eas.get_all_level_actors() if x.get_actor_label()=="ZZZ_SaveProbe")
try: out["save_current_level"]=str(les.save_current_level())
except Exception as e: out["save_current_level"]="ERR "+str(e)[:70]
try:
    out["save_dirty"]=str(unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True))
except Exception as e: out["save_dirty"]="ERR "+str(e)[:70]
try:
    pkg=world.get_outer() if hasattr(world,"get_outer") else None
    out["save_map"]=str(unreal.EditorLoadingAndSavingUtils.save_map(world,"/Game/SeaplaneVR/Maps/L_Island"))
except Exception as e: out["save_map"]="ERR "+str(e)[:70]
open(os.path.join(SP,"out","save_test.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
