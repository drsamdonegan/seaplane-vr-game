"""Scatter vegetation onto the cliff faces and ledges.

The references show shrubs, ferns and small trees growing out of every ledge and crack on
both the outer cliffs and the bowl walls; the build only had a rim canopy.

Placement samples the COLQ collision meshes, which are ~10x decimations of the very
sector meshes that render, so points land on the visible surface. (The T3 proxy is NOT
usable as a scatter surface -- it is a different, larger shape, reaching X=228m where the
sectors stop at 120m. Line traces are also out: the collision is authored
complex-as-simple, and UE 5.8's Python HitResult exposes no location/normal.)
"""
import unreal, os, json, math, random

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.environ["SEAPLANE_SCATTER"]))
random.seed(CFG.get("seed", 12345))
log = {}
M = 100.0

GEO = "/Game/Generated/Island/Geometry/"
surfaces = []
total_tris = 0
for nm in CFG.get("surface_meshes", []):
    a = unreal.EditorAssetLibrary.load_asset(GEO + nm)
    if not a:
        continue
    v, t, nr, uv, tn = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(a, 0, 0)
    surfaces.append((nm, v, t, nr))
    total_tris += len(t) // 3
log["source_meshes"] = len(surfaces)
log["source_tris"] = total_tris

# ---------------------------------------------------------------- sample triangles
min_z = CFG.get("min_z", 1.2) * M
max_z = CFG.get("max_z", 62.0) * M
LEDGE = CFG.get("ledge_max_nz", 0.80)
STEEP = CFG.get("steep_max_nz", 0.40)
per_m2 = CFG.get("per_m2", 0.030)

samples = []
for _nm, verts, tris, norms in surfaces:
  for t in range(0, len(tris), 3):
    i0, i1, i2 = tris[t], tris[t + 1], tris[t + 2]
    p0, p1, p2 = verts[i0], verts[i1], verts[i2]
    cz = (p0.z + p1.z + p2.z) / 3.0
    # coarse reject; every produced sample is re-checked against min_z/max_z below
    if cz < min_z - 1500.0 or cz > max_z + 1500.0:
        continue
    n = unreal.Vector((norms[i0].x + norms[i1].x + norms[i2].x) / 3.0,
                      (norms[i0].y + norms[i1].y + norms[i2].y) / 3.0,
                      (norms[i0].z + norms[i1].z + norms[i2].z) / 3.0)
    nl = math.sqrt(n.x * n.x + n.y * n.y + n.z * n.z) or 1.0
    n = unreal.Vector(n.x / nl, n.y / nl, n.z / nl)
    if abs(n.z) > LEDGE:
        continue                                    # flat top: rim canopy covers it
    if n.z < CFG.get("min_nz", -0.10):
        continue                                    # underside of an overhang
    ux, uy, uz = p1.x - p0.x, p1.y - p0.y, p1.z - p0.z
    vx, vy, vz = p2.x - p0.x, p2.y - p0.y, p2.z - p0.z
    cx = uy * vz - uz * vy
    cy = uz * vx - ux * vz
    cc = ux * vy - uy * vx
    area_m2 = 0.5 * math.sqrt(cx * cx + cy * cy + cc * cc) / (M * M)
    kind = "face" if abs(n.z) < STEEP else "ledge"
    dens = per_m2 * (CFG.get("face_density_mul", 0.5) if kind == "face" else 1.0)
    # thin out toward the waterline so the splash zone stays bare rock
    hz = cz / M
    sb = CFG.get("sparse_below_m", 14.0)
    if hz < sb:
        dens *= 0.15 + 0.85 * max(0.0, (hz - CFG.get("min_z", 1.2)) / max(1e-6, sb - CFG.get("min_z", 1.2)))
    k = area_m2 * dens
    count = int(k) + (1 if random.random() < (k - int(k)) else 0)
    for _ in range(count):
        a, b = random.random(), random.random()
        if a + b > 1.0:
            a, b = 1.0 - a, 1.0 - b
        px = p0.x + ux * a + vx * b
        py = p0.y + uy * a + vy * b
        pz = p0.z + uz * a + vz * b
        if pz < min_z or pz > max_z:      # per-sample, not per-triangle
            continue
        samples.append((unreal.Vector(px, py, pz), n, kind))
log["sampled"] = len(samples)

# ---------------------------------------------------------------- thin by spacing
cell = CFG.get("spacing_m", 2.2) * M
grid = set()
kept = []
random.shuffle(samples)
for loc, n, kind in samples:
    key = (int(loc.x // cell), int(loc.y // cell), int(loc.z // cell))
    if key in grid:
        continue
    grid.add(key)
    kept.append((loc, n, kind))
log["kept"] = len(kept)

# ---------------------------------------------------------------- species
FOL = "/Game/Generated/Island/Foliage/"


def load(names):
    out = []
    for n in names:
        path = n if n.startswith("/") else FOL + n
        a = unreal.EditorAssetLibrary.load_asset(path)
        if a:
            out.append(a)
    return out


face_set = load(CFG.get("face_meshes", []))
ledge_set = load(CFG.get("ledge_meshes", []))
log["face_meshes"], log["ledge_meshes"] = len(face_set), len(ledge_set)
if not face_set or not ledge_set:
    log["ERROR"] = "foliage meshes failed to load"
    open(os.path.join(SP, "out", "scatter_cliff.json"), "w").write(json.dumps(log, indent=1))
    unreal.SystemLibrary.quit_editor()
    raise SystemExit

buckets = {m.get_name(): {"mesh": m, "xf": []} for m in set(face_set + ledge_set)}
lean = CFG.get("normal_lean", 0.55)
sink = CFG.get("sink_m", 0.35) * M
for loc, n, kind in kept:
    m = random.choice(face_set if kind == "face" else ledge_set)
    ax, ay = n.x * lean, n.y * lean
    az = n.z * lean + (1.0 - lean)
    ln = math.sqrt(ax * ax + ay * ay + az * az) or 1.0
    rot = unreal.MathLibrary.make_rot_from_z(unreal.Vector(ax / ln, ay / ln, az / ln))
    rot = unreal.Rotator(rot.roll, rot.pitch, random.uniform(0, 360))
    s = random.uniform(*CFG.get("scale_range", [0.55, 1.15]))
    if kind == "face":
        s *= CFG.get("face_scale_mul", 0.75)
    p = unreal.Vector(loc.x - n.x * sink, loc.y - n.y * sink, loc.z - n.z * sink)
    buckets[m.get_name()]["xf"].append(unreal.Transform(p, rot, unreal.Vector(s, s, s)))

# ---------------------------------------------------------------- build actors
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

PREFIX = CFG.get("label_prefix", "Veg_Cliff_")
existing = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(PREFIX)]
for a in existing:
    eas.destroy_actor(a)
log["removed_previous"] = len(existing)

# UE 5.8 Python cannot add components to a spawned actor (no add_component_by_class),
# so each plant is its own StaticMeshActor. That matches how the existing rim trees are
# authored; see the perf note in docs/ART_MATCH_GOAL.md.
leaf_mat = unreal.EditorAssetLibrary.load_asset(CFG["leaf_material"]) if CFG.get("leaf_material") else None
cap = CFG.get("max_actors", 3000)
made = {}
placed = 0
for name, b in buckets.items():
    if not b["xf"]:
        continue
    short = name.replace("Foliage_Sources_SM_Veg_", "").replace("SM_Pine_", "Pine")
    n = 0
    for xf in b["xf"]:
        if placed >= cap:
            break
        act = eas.spawn_actor_from_class(unreal.StaticMeshActor, xf.translation, xf.rotation.rotator())
        act.set_actor_label("%s%s_%04d" % (PREFIX, short, n))
        act.set_actor_scale3d(xf.scale3d)
        c = act.static_mesh_component
        c.set_static_mesh(b["mesh"])
        c.set_editor_property("cast_shadow", CFG.get("cast_shadow", True))
        if leaf_mat:
            for si in range(c.get_num_materials()):
                c.set_material(si, leaf_mat)
        try:
            c.set_editor_property("collision_enabled",
                                  unreal.CollisionEnabled.NO_COLLISION)
        except Exception:
            pass
        n += 1
        placed += 1
    made[PREFIX + short] = n

log["placed"] = made
log["total_placed"] = sum(made.values())
les.save_current_level()
open(os.path.join(SP, "out", "scatter_cliff.json"), "w").write(json.dumps(log, indent=1))
unreal.SystemLibrary.quit_editor()
