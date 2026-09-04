"""Generate Mediterranean-style pine meshes to replace the blob canopy.

Run with Blender in background mode:
    blender -b --python tools/unreal_art/gen_trees.py -- <out.fbx> [seed]

The reference canopy is Adriatic/Aleppo pine: a bare leaning trunk, then a broad,
irregular, slightly flat-topped crown with visible gaps -- not a sphere. Each tree is
built from a tapered trunk plus rejection-sampled clumps inside a flattened ellipsoid,
which keeps the silhouette ragged while staying cheap enough for VR.

Slot 0 = bark, slot 1 = needles, so Unreal can drive them with separate materials.
"""
import bpy, bmesh, math, random, sys, os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//trees.fbx"
SEED = int(argv[1]) if len(argv) > 1 else 20

bpy.ops.wm.read_factory_settings(use_empty=True)

bark = bpy.data.materials.new("MAT_PineBark")
bark.diffuse_color = (0.16, 0.11, 0.075, 1.0)
needle = bpy.data.materials.new("MAT_PineNeedle")
needle.diffuse_color = (0.055, 0.115, 0.045, 1.0)


def add_trunk(h, r_base, r_top, lean, sides=7):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r_base, radius2=r_top,
                                    depth=h, location=(0, 0, h * 0.5))
    o = bpy.context.active_object
    o.rotation_euler = (lean[0], lean[1], 0.0)
    return o


def add_clump(loc, r, squash):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=loc)
    o = bpy.context.active_object
    o.scale = (1.0, 1.0, squash)
    return o


def make_tree(name, rng, h, crown_r, clumps, crown_lo, squash, flat_top):
    parts = []
    lean = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
    # stop the trunk below the top plate; a full-height trunk pokes through the
    # crown and reads as a thin dark spike above every tree from the air
    trunk = add_trunk(h * 0.76, h * 0.040, h * 0.014, lean)
    parts.append(trunk)

    cz0 = h * crown_lo
    cz1 = h * (1.0 if not flat_top else 0.94)
    # Umbrella pines carry their foliage in flat horizontal PLATES, not as a filled
    # ellipsoid. Sampling a solid volume gave round lumps that read as broccoli from
    # the air; layering wide flat clumps with a thin centre gives the tiered, gappy
    # silhouette the references have.
    layers = 3 if clumps >= 15 else 2
    per = max(1, clumps // layers)
    made = 0
    for li in range(layers):
        # lower plates are widest, the top plate is small and offset -> ragged crown
        t = li / max(1, layers - 1)
        lz = cz0 + (cz1 - cz0) * (0.12 + 0.80 * t)
        lr = crown_r * (1.0 - 0.34 * t)
        for _ in range(per):
            if made >= clumps:
                break
            a = rng.uniform(0, 2.0 * math.pi)
            # push mass to the rim of each plate so the crown is not a solid dome
            rr = lr * math.sqrt(rng.uniform(0.28, 1.0))
            x = math.cos(a) * rr
            y = math.sin(a) * rr
            z = lz + rng.uniform(-0.10, 0.10) * h
            rad = crown_r * rng.uniform(0.26, 0.40) * (1.0 - 0.18 * t)
            parts.append(add_clump((x + lean[1] * z, y - lean[0] * z, z), rad,
                                   squash * rng.uniform(0.85, 1.15)))
            made += 1

    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = trunk
    bpy.ops.object.join()
    tree = bpy.context.active_object
    tree.name = name

    # slot 0 bark on the trunk, slot 1 needles on everything else
    tree.data.materials.clear()
    tree.data.materials.append(bark)
    tree.data.materials.append(needle)
    me = tree.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    trunk_faces = set(range(0, len(bm.faces)))
    # the trunk was the first joined mesh; identify it by radius from the axis
    for f in bm.faces:
        c = f.calc_center_median()
        f.material_index = 0 if (math.hypot(c.x, c.y) < h * 0.06 and c.z < h * crown_lo * 1.15) else 1
    bm.to_mesh(me); bm.free()
    bpy.ops.object.shade_smooth()
    bpy.ops.object.select_all(action="DESELECT")
    return tree


rng = random.Random(SEED)
# name, height, crown radius, clumps, crown start (frac of h), squash, flat top.
# Crown radius is ~0.6*h so the crown is WIDER than tall, and it starts at ~0.4*h so
# the trunk is mostly hidden -- the umbrella-pine read in the references. The previous
# 0.35*h crown starting at 0.55*h made a picket fence of bare trunks from the lagoon.
# Crown starts at ~0.3*h. Seen from the lagoon the rim trees are viewed from BELOW,
# so any trunk above the crown base is silhouetted against sky and pale rock -- at
# 0.4*h that read as a picket fence of dark bars right across the reference's
# cleanest edge. Wind-pruned Aleppo pines carry their crowns low anyway.
specs = [
    ("SM_Pine_A", 9.0, 6.1, 17, 0.26, 0.56, True),
    ("SM_Pine_B", 7.0, 5.0, 16, 0.24, 0.54, True),
    ("SM_Pine_C", 11.5, 7.4, 18, 0.29, 0.52, True),
    ("SM_Pine_D", 5.5, 4.2, 14, 0.22, 0.60, False),
]
made = []
for i, (nm, h, cr, cl, lo, sq, ft) in enumerate(specs):
    t = make_tree(nm, random.Random(SEED + i * 17), h, cr, cl, lo, sq, ft)
    t.location = (i * 20.0, 0, 0)
    made.append(t)

tris = sum(len(o.data.polygons) for o in made)
for o in made:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True,
                         global_scale=1.0, apply_scale_options="FBX_SCALE_ALL",
                         object_types={"MESH"}, mesh_smooth_type="FACE",
                         add_leaf_bones=False, bake_space_transform=False)
print("TREES_WRITTEN %s objects=%d faces=%d" % (OUT, len(made), tris))
