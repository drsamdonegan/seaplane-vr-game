import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cls=unreal.EditorAssetLibrary.load_blueprint_class(PKG+"/Blueprints/BP_VegHISM")
M=["/Game/SeaplaneVR/Environment/Trees/SM_Pine_A",
   "/Game/Generated/Island/Foliage/Foliage_Sources_SM_Veg_shrub_00",
   "/Game/Generated/Island/Foliage/Foliage_Sources_SM_ShoreRock_00"]
out={"steps":[]}
for i,mp in enumerate(M):
    mesh=unreal.EditorAssetLibrary.load_asset(mp)
    a=eas.spawn_actor_from_class(cls, unreal.Vector(0,0,0))
    a.set_actor_label("ZZZPROBE_%d"%i)
    comps=a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    r={"mesh":mp.split("/")[-1],"comps":len(comps),
       "mesh_slots":len(mesh.static_materials) if mesh else -1}
    if comps:
        c=comps[0]
        r["slots_before"]=c.get_num_materials()
        c.set_static_mesh(mesh)
        r["slots_after"]=c.get_num_materials()
        r["mesh_on_comp"]=(c.get_editor_property("static_mesh").get_name()
                           if c.get_editor_property("static_mesh") else None)
        xf=[unreal.Transform(unreal.Vector(k*300,0,4000),unreal.Rotator(0,0,0),unreal.Vector(1,1,1))
            for k in range(5)]
        try:
            c.add_instances(xf,False,True,False); r["batch_err"]=None
        except Exception as e: r["batch_err"]=str(e)[:120]
        r["count_after_batch"]=c.get_instance_count()
        if r["count_after_batch"]==0:
            try:
                for t in xf: c.add_instance(t,True)
                r["single_err"]=None
            except Exception as e: r["single_err"]=str(e)[:120]
            r["count_after_single"]=c.get_instance_count()
    out["steps"].append(r)
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith("ZZZPROBE_"): eas.destroy_actor(a)
open(os.path.join(SP,"out","probe_hism.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
