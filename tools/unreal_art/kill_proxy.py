"""Retire the 15k-tri T3 island proxy so the 3.4M-tri sector meshes are what renders.

Hiding does not persist on A_Island_T3_Reference_UV (verified: the flags read back
correct in-session, then revert after save+reload), so the actor is destroyed instead.
The mesh asset is untouched and the transform is recorded below, so it can be replaced.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
TARGETS = {"A_Island_T3_Reference_UV", "T3_Reference_Island", "T3_Reference_Seabed"}
log = []

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

for act in list(eas.get_all_level_actors()):
    lbl = act.get_actor_label()
    if lbl not in TARGETS:
        continue
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    rec = {"label": lbl,
           "mesh": c.static_mesh.get_path_name() if (c and c.static_mesh) else None,
           "location": [act.get_actor_location().x, act.get_actor_location().y,
                        act.get_actor_location().z],
           "rotation": [act.get_actor_rotation().roll, act.get_actor_rotation().pitch,
                        act.get_actor_rotation().yaw],
           "scale": [act.get_actor_scale3d().x, act.get_actor_scale3d().y,
                     act.get_actor_scale3d().z],
           "materials": [m.get_path_name() if m else None for m in c.get_materials()] if c else []}
    eas.destroy_actor(act)
    rec["destroyed"] = True
    log.append(rec)

les.save_current_level()
open(os.path.join(SP, "out", "retired_proxy_actors.json"), "w").write(json.dumps(log, indent=1))
unreal.SystemLibrary.quit_editor()
