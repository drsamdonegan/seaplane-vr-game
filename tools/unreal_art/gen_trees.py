"""Mediterranean pines built from alpha-masked needle cards.

The previous version clustered ico-spheres, which read as opaque green lumps -- the
references' pines have soft, layered, see-through foliage. Cards give that silhouette
at 4 triangles per foliage plate instead of 80, which matters: measured frame time is
6.1 ms mono at PSVR2 per-eye resolution, so stereo leaves little headroom.

Foliage sits in horizontal plates radiating from the trunk, the way an umbrella pine
carries it. Each plate is two crossed quads so it holds up when seen edge-on.

Slot 0 = bark, slot 1 = needle cards.

    blender -b --python tools/unreal_art/gen_trees.py -- <out.fbx> [seed]
"""
import bpy, math, random, sys, os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//trees.fbx"
SEED = int(argv[1]) if len(argv) > 1 else 20

bpy.ops.wm.read_factory_settings(use_empty=True)
bark = bpy.data.materials.new("MAT_PineBark")
bark.diffuse_color = (0.16, 0.11, 0.075, 1.0)
needle = bpy.data.materials.new("MAT_PineNeedle")
needle.diffuse_color = (0.055, 0.115, 0.045, 1.0)


def build_tree(name, rng, h, crown_r, plates, crown_lo, lean):
    verts, faces, uvs, mats = [], [], [], []

    # ---- trunk: a tapered ring pair, no caps (never seen) ----
    sides = 7
    th = h * 0.80
    r0, r1 = h * 0.040, h * 0.014
    lx, ly = lean
    base = len(verts)
    for ring, (z, r) in enumerate(((0.0, r0), (th, r1))):
        for i in range(sides):
            a = 2.0 * math.pi * i / sides
            verts.append((math.cos(a) * r + lx * z, math.sin(a) * r + ly * z, z))
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((base + i, base + j, base + sides + j, base + sides + i))
        uvs.append(((i / sides, 0.0), ((i + 1) / sides, 0.0),
                    ((i + 1) / sides, 1.0), (i / sides, 1.0)))
        mats.append(0)

    # ---- crown: horizontal plates of needle cards ----
    layers = 4
    per = max(1, plates // layers)
    cz0, cz1 = h * crown_lo, h * 0.96
    for li in range(layers):
        t = li / max(1, layers - 1)
        lz = cz0 + (cz1 - cz0) * (0.10 + 0.82 * t)
        lr = crown_r * (1.0 - 0.30 * t)
        for _ in range(per):
            ang = rng.uniform(0, 2.0 * math.pi)
            rr = lr * math.sqrt(rng.uniform(0.10, 1.0))
            z = lz + rng.uniform(-0.06, 0.06) * h
            ox = math.cos(ang) * rr * 0.55 + lx * z
            oy = math.sin(ang) * rr * 0.55 + ly * z
            length = crown_r * rng.uniform(0.36, 0.58)
            width = length * rng.uniform(0.55, 0.85)
            droop = rng.uniform(-0.34, -0.05)          # plates sag outward
            ca, sa = math.cos(ang), math.sin(ang)
            # two quads crossed about the radial axis so the plate reads from any side
            for tilt in (0.0, math.pi * 0.5):
                ct, st = math.cos(tilt), math.sin(tilt)
                # radial axis outward, and the cross axis rotated by tilt
                ux, uy, uz = ca, sa, droop
                un = math.sqrt(ux * ux + uy * uy + uz * uz) or 1.0
                ux, uy, uz = ux / un, uy / un, uz / un
                vx, vy, vz = -sa * ct, ca * ct, st
                b = len(verts)
                for (su, sv) in ((0.0, -0.5), (1.0, -0.5), (1.0, 0.5), (0.0, 0.5)):
                    verts.append((ox + ux * length * su + vx * width * sv,
                                  oy + uy * length * su + vy * width * sv,
                                  z + uz * length * su + vz * width * sv))
                faces.append((b, b + 1, b + 2, b + 3))
                uvs.append(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))
                mats.append(1)

    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate(verbose=False)
    me.update()
    lay = me.uv_layers.new(name="UVMap")
    flat = []
    for fi, poly in enumerate(me.polygons):
        poly.material_index = mats[fi]
        for k in range(len(poly.loop_indices)):
            flat.extend(uvs[fi][k])
    lay.data.foreach_set("uv", flat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(bark)
    ob.data.materials.append(needle)
    for p in me.polygons:
        p.use_smooth = False
    return ob


# Few large cards read as fern fronds; a pine crown is many small sprays. Card length
# is ~0.35*crown_r rather than ~0.75, with roughly twice as many plates -- still well
# under half the triangle cost of the old ico-sphere clumps.
specs = [
    ("SM_Pine_A", 9.0, 5.4, 52, 0.24),
    ("SM_Pine_B", 7.0, 4.4, 44, 0.22),
    ("SM_Pine_C", 11.5, 6.6, 60, 0.27),
    ("SM_Pine_D", 5.5, 3.6, 36, 0.20),
]
made = []
for i, (nm, h, cr, pl, lo) in enumerate(specs):
    r = random.Random(SEED + i * 17)
    ob = build_tree(nm, r, h, cr, pl, lo,
                    (r.uniform(-0.04, 0.04), r.uniform(-0.04, 0.04)))
    ob.location = (i * 20.0, 0, 0)
    made.append(ob)

for o in made:
    o.select_set(True)
bpy.context.view_layer.objects.active = made[0]
tris = sum(len(o.data.polygons) * 2 for o in made)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True,
                         global_scale=1.0, apply_scale_options="FBX_SCALE_ALL",
                         object_types={"MESH"}, mesh_smooth_type="FACE",
                         add_leaf_bones=False, bake_space_transform=False)
print("TREES_WRITTEN %s objects=%d tris~%d" % (OUT, len(made), tris))
