"""Ground truth: which mesh actors are actually renderable right now."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

rows = []
for act in eas.get_all_level_actors():
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh:
        continue
    mesh = c.static_mesh.get_name()
    if "Foliage_Sources" in mesh or "TropicalTree" in mesh:
        continue
    hid_a = bool(act.get_editor_property("hidden"))
    vis_c = bool(c.get_editor_property("visible"))
    hig_c = bool(c.get_editor_property("hidden_in_game"))
    renderable = (not hid_a) and vis_c and (not hig_c)
    try:
        tris = c.static_mesh.get_num_triangles(0)
    except Exception:
        tris = -1
    rows.append({"label": act.get_actor_label(), "mesh": mesh, "tris": tris,
                 "renderable": renderable, "hidden_actor": hid_a,
                 "comp_visible": vis_c, "comp_hidden_in_game": hig_c})

rows.sort(key=lambda r: (not r["renderable"], -r["tris"]))
open(os.path.join(SP, "out", "whodraws.json"), "w").write(json.dumps(rows, indent=1))
unreal.SystemLibrary.quit_editor()
