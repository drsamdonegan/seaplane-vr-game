"""Turn the planned placements into HISM instances and retire the per-plant actors."""
import unreal, os, json, math

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PLAN = json.load(open(os.environ["SEAPLANE_PLACEMENTS"]))
PKG = "/Game/SeaplaneVR/Environment"
BPPATH = PKG + "/Blueprints/BP_VegHISM"
M = 100.0
info = {}

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# Vegetation removal happens in clear_veg.py, as a SEPARATE editor session --
# see the note there. This script only creates.
info["removed_actors"] = "see clear_veg.py"

bark = (unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/MI_Bark_Island") or
        unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/M_Bark_Island"))
leaf = unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/MI_Leaves_Mid")
rock = unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/MI_Rock_Island")
# pines are alpha-masked needle cards now, not opaque sphere clumps
needle = (unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/MI_Needle_Card") or
          unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/M_Needle_Card") or leaf)
cls = unreal.EditorAssetLibrary.load_blueprint_class(BPPATH)
info["bp_class"] = bool(cls)

# Preload every mesh BEFORE spawning anything. A component whose static mesh is not
# yet resident reports get_num_materials()==0 and silently discards add_instances --
# no exception, no log line. Previously only the pines survived, because canopyrim
# warmed them and the canopy group then reused them; every first-use group came out
# empty while the script still reported success.
meshes_by_path = {}
for g in PLAN["groups"]:
    for mp in g["meshes"]:
        if mp not in meshes_by_path:
            meshes_by_path[mp] = unreal.EditorAssetLibrary.load_asset(mp)
info["preloaded"] = sum(1 for v in meshes_by_path.values() if v)
info["preload_failed"] = sorted(k for k, v in meshes_by_path.items() if not v)

made = {}
diag = []
pending = []
for g in PLAN["groups"]:
    lean = g.get("lean", 0.2)
    by_mesh = {}
    for inst in g["instances"]:
        by_mesh.setdefault(inst[8], []).append(inst)
    for mi, rows in by_mesh.items():
        mesh_path = g["meshes"][mi]
        mesh = meshes_by_path.get(mesh_path) or unreal.EditorAssetLibrary.load_asset(mesh_path)
        if not mesh:
            info.setdefault("missing_mesh", []).append(mesh_path)
            continue
        act = eas.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
        short = mesh.get_name().replace("Foliage_Sources_SM_Veg_", "").replace("SM_", "")
        act.set_actor_label("VegHISM_%s_%s" % (g["name"], short))
        comps = act.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        if not comps:
            continue
        c = comps[0]
        c.set_static_mesh(mesh)
        # confirm the component actually took the mesh before adding instances
        nslots = c.get_num_materials()
        for _ in range(4):
            if nslots > 0:
                break
            c.set_static_mesh(mesh)
            nslots = c.get_num_materials()
        for si in range(nslots):
            if "Pine" in mesh.get_name():
                c.set_material(si, bark if si == 0 else needle)
            elif "ShoreRock" in mesh.get_name():
                c.set_material(si, rock)
            else:
                c.set_material(si, leaf)
        xf = []
        for (x, y, z, nx, ny, nz, s, yaw, _mi) in rows:
            ax, ay = nx * lean, ny * lean
            az = nz * lean + (1.0 - lean)
            ln = math.sqrt(ax * ax + ay * ay + az * az) or 1.0
            rot = unreal.MathLibrary.make_rot_from_z(unreal.Vector(ax / ln, ay / ln, az / ln))
            xf.append(unreal.Transform(unreal.Vector(x * M, y * M, z * M),
                                       unreal.Rotator(rot.roll, rot.pitch, yaw),
                                       unreal.Vector(s, s, s)))
        err = None
        try:
            c.add_instances(xf, False, True, False)
        except Exception as e:
            err = "batch:" + str(e)[:120]
            try:
                for t in xf:
                    c.add_instance(t, True)
            except Exception as e2:
                err += " | single:" + str(e2)[:120]
        got = c.get_instance_count()
        made["%s/%s" % (g["name"], short)] = len(xf)
        pending.append((c, g["name"]))
        diag.append({"group": g["name"], "mesh": short, "asked": len(xf), "got": got,
                     "err": err, "comps": len(comps), "nslots": nslots,
                     "bark": bool(bark), "leaf": bool(leaf), "rock": bool(rock)})

# Component properties go on LAST. Writing cast_shadow=False onto a Blueprint-inherited
# component re-instances it from the CDO and drops the static mesh assigned moments
# earlier, after which add_instances discards the batch and returns cleanly. Only the
# canopy group survived, because it was the one group whose value was True (a no-op).
for c, gname in pending:
    casts = (gname == "canopy")     # rim trees overhang the lagoon; the rest are too small
    c.set_editor_property("cast_shadow", casts)
    try:
        c.set_editor_property("cast_dynamic_shadow", casts)
    except Exception:
        pass
    try:
        c.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)
    except Exception:
        pass

# Verify inside this process. `made` records what we ASKED for; a batch add that
# silently drops instances, or another editor clobbering the map, both look like
# success from the outside.
actual = {}
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if not lbl.startswith("VegHISM_"):
        continue
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        actual[lbl] = c.get_instance_count()
info["verified_instances"] = sum(actual.values())
info["verified_empty"] = sorted(k for k, v in actual.items() if v == 0)

info["diag"] = diag
info["hism_actors"] = len(made)
info["instances"] = sum(made.values())
info["per_group"] = made
info["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "apply_scatter.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()
