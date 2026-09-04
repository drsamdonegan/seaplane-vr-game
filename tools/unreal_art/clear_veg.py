"""Delete all vegetation actors and save, as its own editor session.

Destroying and respawning in one session leaves the new HISM components unable to
accept a static mesh, so add_instances discards every batch without raising. A probe
spawning into an untouched level works fine, so the two phases are now separate runs.
"""
import unreal, os, json
SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PREFIX = ("Veg_Cliff_", "Veg_Plateau_", "Canopy_Fill_", "VegHISM_", "ZZZ_HISM_Probe", "ZZZPROBE_")
removed = 0
for a in list(eas.get_all_level_actors()):
    lbl = a.get_actor_label()
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    is_plant = c and c.static_mesh and (
        "Foliage_Sources" in c.static_mesh.get_name() or
        "Pine" in c.static_mesh.get_name() or
        "TropicalTree" in c.static_mesh.get_name())
    if lbl.startswith(PREFIX) or is_plant:
        eas.destroy_actor(a); removed += 1
left = sum(1 for a in eas.get_all_level_actors() if a.get_actor_label().startswith("VegHISM_"))
out = {"removed": removed, "veg_actors_left": left, "saved": str(les.save_current_level())}
open(os.path.join(SP, "out", "clear_veg.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()
