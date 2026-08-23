"""Phase 11: build the Unreal export package.

Splits the island and seabed into named sectors, adds UVs and vertex-colour masks,
generates collision, and writes FBX (primary) + USD (secondary) plus manifests.

blender -b blender/Island_Master.blend --python scripts/10_unreal_export.py -- \
    [--quality working] [--no-usd] [--decimate 0.12]
"""
import bpy, bmesh, os, sys, json, math, time, argparse
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import sectors as SEC
import rebuild as RB
from params import P, SEED, CAMERAS

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--quality", default="working")
ap.add_argument("--no-usd", action="store_true")
ap.add_argument("--decimate", type=float, default=0.10)
A = ap.parse_args(argv)

EXP = os.path.join(ROOT, "exports")
for d in ("fbx", "usd", "textures", "foliage", "collision"):
    os.makedirs(os.path.join(EXP, d), exist_ok=True)


def load(name):
    d = np.load(os.path.join(ROOT, "blender/export", f"{name}_{A.quality}.npz"))
    return d["verts"], d["faces"], d["colors"]


def centroids(v, f):
    return (v[f[:, 0]] + v[f[:, 1]] + v[f[:, 2]]) / 3.0


def drop_degenerate(v, f, cols, eps=1e-6):
    """Marching cubes emits sliver triangles at the voxel scale. Below ~1e-6 m2 they
    are degenerate for Unreal's importer, so they are dropped before export."""
    a = v[f[:, 0]]; b = v[f[:, 1]]; c = v[f[:, 2]]
    area = 0.5*np.linalg.norm(np.cross(b-a, c-a), axis=1)
    keep = area > eps
    if keep.all(): return v, f, cols, 0
    f2 = f[keep]
    used = np.unique(f2)
    remap = -np.ones(len(v), np.int32); remap[used] = np.arange(len(used))
    return v[used], remap[f2], cols[used], int((~keep).sum())


def make_object(name, v, f, cols, collection):
    me = RB.fast_mesh(name, v, f)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    att = me.color_attributes.new(name="MASKS", type='FLOAT_COLOR', domain='POINT')
    att.data.foreach_set("color", np.ascontiguousarray(cols, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    return ob


def smart_uv(ob, angle=66.0, margin=0.004):
    """Lightmap / bake UVs. The runtime material is triplanar, so these only need to
    be non-overlapping, not beautiful."""
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode='OBJECT')


def collision_hull(ob, name):
    """Convex hull collider - valid UCX for Unreal (it convex-hulls UCX anyway)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    try:
        res = bmesh.ops.convex_hull(bm, input=bm.verts, use_existing_faces=False)
        bmesh.ops.delete(bm, geom=res.get("geom_interior", []), context='VERTS')
    except Exception:
        pass
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    col = bpy.data.objects.new(name, me)
    BC.coll("12_COLLISION").objects.link(col)
    return col


def decimated_collision(ob, name, ratio):
    """Simplified triangle collider for walkable / complex surfaces."""
    me = ob.data.copy()
    col = bpy.data.objects.new(name, me)
    BC.coll("12_COLLISION").objects.link(col)
    m = col.modifiers.new("dec", 'DECIMATE')
    m.ratio = max(0.01, min(1.0, ratio))
    dg = bpy.context.evaluated_depsgraph_get()
    ev = col.evaluated_get(dg)
    baked = bpy.data.meshes.new_from_object(ev)
    col.modifiers.clear()
    old = col.data
    col.data = baked
    bpy.data.meshes.remove(old)
    return col


def main():
    t0 = time.time()
    BC.ensure_collections()
    BC.clear_collection("13_EXPORT")
    BC.clear_collection("12_COLLISION")
    dst = BC.coll("13_EXPORT")

    iv, if_, ic = load("island")
    sv, sf, sc = load("seabed")
    ilab, inames = SEC.classify_island(centroids(iv, if_))
    slab, snames = SEC.classify_seabed(centroids(sv, sf))
    parts = {}
    parts.update({k: (a, b, ic[c]) for k, (a, b, c) in SEC.split(iv, if_, ilab, inames).items()})
    parts.update({k: (a, b, sc[c]) for k, (a, b, c) in SEC.split(sv, sf, slab, snames).items()})

    manifest = {"units": "metres", "up_axis": "Z", "forward": "-Y is the sea entrance",
                "seed": SEED, "quality": A.quality, "sectors": {}}
    mat = bpy.data.materials.get("MAT_Limestone_Layered")
    sand = bpy.data.materials.get("MAT_Sand_Seabed")

    walkable = {"SM_Island_Beach", "SM_Island_Plateau_L", "SM_Island_Plateau_R",
                "SM_Island_Plateau_Rear", "SM_Island_LagoonFloor"}
    hullable = {"SM_Island_DeepSeabed"}      # a flat far-field plate; a hull is fine
    print(f"[export] {len(parts)} sectors", flush=True)
    dropped_total = 0
    for name, (v, f, c) in sorted(parts.items()):
        v, f, c, dropped = drop_degenerate(v, f, c)
        dropped_total += dropped
        ob = make_object(name, v, f, c, dst)
        BC.assign_material(ob, sand if name in SEC.SEABED_SECTORS else mat)
        smart_uv(ob)
        # transforms are identity: the meshes are authored in world space already
        ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
        # A convex hull is the WRONG collider for a cliff sector - it would seal off
        # the whole cove. Unreal's UCX_ prefix always convex-hulls, so the cliffs get a
        # simplified COL_ mesh instead, to be assigned as the sector's Complex
        # Collision Mesh. UCX convex hulls are reserved for the small discrete rocks
        # where a hull genuinely is the right shape.
        if name in hullable:
            col = collision_hull(ob, f"UCX_{name}_00")
            ctype = "UCX convex hull"
        else:
            ratio = A.decimate*2.2 if name in walkable else A.decimate
            col = decimated_collision(ob, f"COL_{name}", ratio)
            ctype = "COL simplified mesh -> assign as Complex Collision Mesh"
        manifest["sectors"][name] = dict(
            verts=int(len(v)), tris=int(len(f)),
            bbox=[v.min(0).round(3).tolist(), v.max(0).round(3).tolist()],
            nanite=name in SEC.NANITE,
            collision=dict(object=col.name, type=ctype,
                           tris=int(len(col.data.polygons))),
            material="MAT_Sand_Seabed" if name in SEC.SEABED_SECTORS else "MAT_Limestone_Layered",
            uv="UVMap (Smart UV Project) - lightmap/bake only; runtime material is triplanar",
            vertex_colors="MASKS: R=geology G=moss B=wetness A=sand")
        print(f"  {name:32s} {len(f):7d} tris  collision {ctype}", flush=True)

    # ---- FBX (primary) ------------------------------------------------------
    bpy.ops.object.select_all(action='DESELECT')
    for ob in list(dst.objects) + list(BC.coll("12_COLLISION").objects):
        ob.select_set(True)
    fbx = os.path.join(EXP, "fbx", "Island_Sectors.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx, use_selection=True, apply_unit_scale=True,
        global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Z', axis_up='Y', object_types={'MESH'},
        use_mesh_modifiers=True, mesh_smooth_type='FACE',
        colors_type='SRGB', use_tspace=True, bake_space_transform=False,
        path_mode='COPY', embed_textures=False)
    manifest["fbx"] = os.path.relpath(fbx, ROOT)
    print(f"[export] FBX -> {manifest['fbx']}", flush=True)

    # ---- USD (secondary, never allowed to block the FBX) --------------------
    if not A.no_usd:
        try:
            usd = os.path.join(EXP, "usd", "Island_Sectors.usdc")
            bpy.ops.wm.usd_export(filepath=usd, selected_objects_only=True,
                                  export_materials=False, export_uvmaps=True)
            manifest["usd"] = os.path.relpath(usd, ROOT)
            print(f"[export] USD -> {manifest['usd']}", flush=True)
        except Exception as e:
            manifest["usd_error"] = str(e)[:300]
            print("[export] USD skipped:", str(e)[:160], flush=True)

    manifest["validation_cameras"] = {
        k: dict(loc=list(v["loc"]), rot_deg=list(v["rot"]), lens_mm=v["lens"],
                sensor_mm=36.0, res=list(v["res"]), reference=v["ref"])
        for k, v in CAMERAS.items()}
    manifest["scale_check"] = dict(
        seaplane_wingspan_m=11.5, player_capsule_m=1.8, unit_cube_m=1.0,
        island_width_m=round(float(iv[:, 0].max()-iv[:, 0].min()), 2),
        island_depth_m=round(float(iv[:, 1].max()-iv[:, 1].min()), 2),
        island_height_m=round(float(iv[:, 2].max()), 2))
    manifest["degenerate_faces_removed"] = dropped_total
    manifest["seconds"] = round(time.time()-t0, 1)
    with open(os.path.join(EXP, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
    print("EXPORT_DONE", len(parts), "sectors in", manifest["seconds"], "s", flush=True)
    BC.save_blend(os.path.join(ROOT, "blender/Island_Export.blend"))


if __name__ == "__main__":
    main()
