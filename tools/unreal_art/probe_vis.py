import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows=[]
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if lbl.startswith("VegHISM_"): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m=c.get_editor_property("static_mesh")
        if not m: continue
        try: rmp=bool(c.get_editor_property("render_in_main_pass"))
        except Exception: rmp=None
        o=c.get_editor_property("bounds_scale")
        b=a.get_actor_bounds(False)
        rows.append({"actor":lbl,"mesh":m.get_name(),
                     "vis":bool(c.is_visible()),"main_pass":rmp,
                     "hidden_game":bool(a.get_editor_property("hidden")) if hasattr(a,"get_editor_property") else None,
                     "ext_m":[round(b[1].x/100,1),round(b[1].y/100,1),round(b[1].z/100,1)],
                     "tris":m.get_num_triangles(0)})
rows.sort(key=lambda r:-r["tris"])
open(os.path.join(SP,"out","probe_vis.json"),"w").write(json.dumps(rows,indent=1))
unreal.SystemLibrary.quit_editor()
