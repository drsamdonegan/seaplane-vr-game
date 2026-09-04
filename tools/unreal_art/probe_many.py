import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cls=unreal.EditorAssetLibrary.load_blueprint_class(PKG+"/Blueprints/BP_VegHISM")
MP=["/Game/SeaplaneVR/Environment/Trees/SM_Pine_A","/Game/SeaplaneVR/Environment/Trees/SM_Pine_B",
    "/Game/Generated/Island/Foliage/Foliage_Sources_SM_Veg_shrub_00",
    "/Game/Generated/Island/Foliage/Foliage_Sources_SM_Veg_fern_00"]
rows=[]
for i in range(12):
    mp=MP[i%len(MP)]
    mesh=unreal.EditorAssetLibrary.load_asset(mp)
    a=eas.spawn_actor_from_class(cls, unreal.Vector(0,0,0))
    a.set_actor_label("ZZZMANY_%02d"%i)
    comps=a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    c=comps[0] if comps else None
    r={"i":i,"mesh":mp.split("/")[-1],"comps":len(comps)}
    if c:
        c.set_static_mesh(mesh)
        r["slots"]=c.get_num_materials()
        xf=[unreal.Transform(unreal.Vector(i*300,k*300,4000),unreal.Rotator(0,0,0),unreal.Vector(1,1,1)) for k in range(4)]
        try: c.add_instances(xf,False,True,False); r["err"]=None
        except Exception as e: r["err"]=str(e)[:80]
        r["got"]=c.get_instance_count()
    rows.append(r)
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith("ZZZMANY_"): eas.destroy_actor(a)
open(os.path.join(SP,"out","probe_many.json"),"w").write(json.dumps(rows,indent=1))
unreal.SystemLibrary.quit_editor()
