"""Export the full-resolution T3 island from its NPZ.

The island Unreal renders is a 15k-triangle decimation of `island_t3_final.npz`, which
holds 4.05M triangles of the SAME silhouette (identical bounds). Re-exporting it at a
usable density restores the weathered macro form that no texture can fake.

The NPZ also carries per-vertex `cavity` (crevice/AO, 0 = deep crevice) and `colors`.
Unreal static meshes have one vertex-colour channel, so cavity is packed into ALPHA and
the authored colour into RGB. The material can then use alpha as free contact shadowing --
which is the closest thing to the GI bounce forward shading cannot produce.

    blender -b --python tools/unreal_art/gen_island_hi.py -- <npz> <out.fbx> <ratio> <name>
"""
import bpy, bmesh, sys, os
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NPZ = argv[0]
OUT = argv[1]
RATIO = float(argv[2]) if len(argv) > 2 else 0.25
NAME = argv[3] if len(argv) > 3 else "SM_Island_T3_Hi"

d = np.load(NPZ)
verts = d["verts"].astype(np.float64)
faces = d["faces"].astype(np.int64)
colors = d["colors"] if "colors" in d.files else None
cavity = d["cavity"] if "cavity" in d.files else None
print("LOADED verts=%d faces=%d" % (len(verts), len(faces)))

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new(NAME)
me.from_pydata(verts.tolist(), [], faces.tolist())
me.validate(verbose=False)
me.update()
ob = bpy.data.objects.new(NAME, me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)

# pack colour + cavity into a single vertex-colour layer (UE keeps only one)
if colors is not None or cavity is not None:
    n = len(me.vertices)
    rgb = colors[:, :3] if colors is not None else np.ones((n, 3), np.float32)
    a = cavity[:, 0] if cavity is not None else np.ones(n, np.float32)
    # The raw cavity spans -6.8..6.8 but is crushed against the top: median 0.989, and
    # 42% clip to exactly 1.0. Packed straight into alpha it carries almost no AO, so
    # only hairline crevices ever darkened and RockCavityAmount appeared to do nothing --
    # which is why the shaded rock stayed light and blue against the reference's deep
    # recesses. A gamma spreads the signal across the surface.
    a = np.clip(a, 0.0, 1.0)
    gamma = float(os.environ.get("SEAPLANE_CAVITY_GAMMA", "6.0"))
    a = np.power(a, gamma)
    print("CAVITY p10 %.3f p50 %.3f p90 %.3f (gamma %.1f)"
          % (np.percentile(a, 10), np.percentile(a, 50), np.percentile(a, 90), gamma))
    rgba = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)[:, None]], axis=1).astype(np.float32)
    lay = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT")
    lay.data.foreach_set("color", rgba.reshape(-1))
    print("VCOL_PACKED rgb=authored alpha=cavity")

# smooth shading with an angle split keeps the strata crisp without hard faceting
for p in me.polygons:
    p.use_smooth = True

# The T3 source carries thin flake/spike features a metre or two across. On a shaded
# cliff they angle toward the sun and read as pale ribbons hanging in mid-air -- they
# survive every decimation ratio because they are in the source, not the simplification.
# A light smoothing pass removes them; the strata relief is carried by the normal map,
# not by geometry at this scale.
SMOOTH = int(os.environ.get("SEAPLANE_SMOOTH", "0"))
if SMOOTH:
    sm = ob.modifiers.new("smooth", "SMOOTH")
    sm.factor = float(os.environ.get("SEAPLANE_SMOOTH_FACTOR", "0.5"))
    sm.iterations = SMOOTH
    bpy.ops.object.modifier_apply(modifier=sm.name)
    print("SMOOTHED factor=%.2f iters=%d" % (sm.factor, SMOOTH))

if RATIO < 0.999:
    m = ob.modifiers.new("dec", "DECIMATE")
    m.ratio = RATIO
    m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=m.name)
    print("DECIMATED to %d faces" % len(ob.data.polygons))

# Blender's collapse decimator bridges distant vertices: the source mesh has a max edge
# of 0.8 m, the 0.22 decimation has edges up to 155 m. Those are thin fins spanning open
# air between the coast and the deep skirt, and they render as pale splinters hanging
# across the whole scene. Cut them out -- they are spurious, not surface.
LIMIT = float(os.environ.get("SEAPLANE_EDGE_LIMIT", "6.0"))
_bm = bmesh.new()
_bm.from_mesh(ob.data)
_bad = [f for f in _bm.faces if max(e.calc_length() for e in f.edges) > LIMIT]
print("SLIVERS %d of %d faces exceed %.1f m" % (len(_bad), len(_bm.faces), LIMIT))
if _bad:
    bmesh.ops.delete(_bm, geom=_bad, context="FACES")
    _bm.to_mesh(ob.data)
    ob.data.update()
_bm.free()
print("AFTER_CLEAN faces=%d" % len(ob.data.polygons))

# UV unwrap so the world-space rock material still has a UV set to fall back on,
# and so a future lightmap bake has something usable
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
try:
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002)
except Exception as e:
    print("UV_SKIP", e)
bpy.ops.object.mode_set(mode="OBJECT")

# Also dump the POST-DECIMATION mesh. Scatter must be planned against the surface that
# actually renders: decimation moves vertices, and planning on the 4M source left plants
# floating above / sunk below the 892k export.
import numpy as _np
_me = ob.data
_v = _np.empty(len(_me.vertices) * 3, dtype=_np.float32)
_me.vertices.foreach_get("co", _v)
_v = _v.reshape(-1, 3)
_me.calc_loop_triangles()
_t = _np.empty(len(_me.loop_triangles) * 3, dtype=_np.int32)
_me.loop_triangles.foreach_get("vertices", _t)
_t = _t.reshape(-1, 3)
_npz = OUT.rsplit(".", 1)[0] + "_decimated.npz"
_np.savez_compressed(_npz, verts=_v, faces=_t)
print("DECIMATED_NPZ %s verts=%d faces=%d" % (_npz, len(_v), len(_t)))

bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True,
                         global_scale=1.0, apply_scale_options="FBX_SCALE_ALL",
                         object_types={"MESH"}, mesh_smooth_type="FACE",
                         colors_type="LINEAR", add_leaf_bones=False,
                         bake_space_transform=False)
print("ISLAND_HI_WRITTEN %s faces=%d" % (OUT, len(ob.data.polygons)))
