import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows={}; total=0
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if not lbl.startswith("VegHISM_"): continue
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        m=c.get_editor_property("static_mesh")
        n=c.get_instance_count()
        total+=n
        rows[lbl]={"mesh":m.get_name() if m else None,"instances":n,
                   "visible":bool(c.is_visible()),
                   "cast_shadow":bool(c.get_editor_property("cast_shadow")),
                   "mat0":(c.get_material(0).get_name() if c.get_material(0) else None)}
out={"actors":len(rows),"total_instances":total,"rows":rows}
open(os.path.join(SP,"out","verify_hism.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
