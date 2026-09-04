"""Put the T3 island meshes back.

Correction to an earlier assumption: the T3 "reference" meshes ARE the visible island.
The Island_Sectors_SM_* actors carry 3.4M triangles and report renderable, but draw
nothing. Destroying the T3 actors removed the island entirely.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
recs = json.load(open(os.path.join(SP, "out", "retired_proxy_actors.json")))
log = []

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
have = {a.get_actor_label() for a in eas.get_all_level_actors()}

for r in recs:
    if r["label"] in have:
        log.append("already present: " + r["label"])
        continue
    mesh = unreal.EditorAssetLibrary.load_asset(r["mesh"])
    if not mesh:
        log.append("MESH MISSING " + str(r["mesh"]))
        continue
    loc = unreal.Vector(*r["location"])
    rot = unreal.Rotator(r["rotation"][0], r["rotation"][1], r["rotation"][2])
    act = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
    act.set_actor_label(r["label"])
    act.set_actor_scale3d(unreal.Vector(*r["scale"]))
    c = act.static_mesh_component
    c.set_static_mesh(mesh)
    for i, mp in enumerate(r.get("materials", [])):
        m = unreal.EditorAssetLibrary.load_asset(mp) if mp else None
        if m:
            c.set_material(i, m)
    # T3_Reference_Island was hidden in the original level; keep it that way
    if r["label"] == "T3_Reference_Island":
        act.set_editor_property("hidden", True)
        c.set_editor_property("visible", False)
    log.append("restored " + r["label"])

log.append("saved=" + str(les.save_current_level()))
open(os.path.join(SP, "out", "restore_proxy.json"), "w").write(json.dumps(log, indent=1))
unreal.SystemLibrary.quit_editor()
