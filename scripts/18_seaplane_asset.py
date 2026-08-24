"""Convert the supplied Savoia S.21 GLB into a lean, correctly-scaled Blender asset.

Run once (or whenever the source GLB changes):
    Blender -b --python scripts/18_seaplane_asset.py -- --src <path.glb>

Produces:
    assets/Seaplane_S21.blend   one mesh object, origin at the float keels,
                                nose along -Y, wingspan = SEAPLANE_WINGSPAN metres
    textures/seaplane/*.png     the GLB's PBR maps, unpacked so the master .blend
                                stays small

The source is a ~1.5 M triangle scan normalised to a unit bounding box. It is
decimated to TARGET_TRIS because the aircraft never covers more than a few percent
of any reference frame - all of its read comes from the textures, not the mesh.
"""
import bpy, os, sys, math, argparse
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "lib"))
from params import SEAPLANE_WINGSPAN

TARGET_TRIS = 260_000
OBJ_NAME = "NOEXPORT_Seaplane_S21"
DEFAULT_SRC = "/Users/samdonegan/Downloads/f55504fed6f8490a.glb"


def wipe():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for d in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.collections):
        for x in list(d):
            try: d.remove(x)
            except Exception: pass


def world_bbox(ob):
    mn = [1e30]*3; mx = [-1e30]*3
    for c in ob.bound_box:
        w = ob.matrix_world @ mathutils.Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return mn, mx


def main(src):
    wipe()
    bpy.ops.import_scene.gltf(filepath=src)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if not meshes:
        raise SystemExit("no meshes in " + src)
    print(f"imported {len(meshes)} parts")

    # --- join into one object ---------------------------------------------
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = OBJ_NAME
    ob.data.name = OBJ_NAME
    tris_before = len(ob.data.loop_triangles) or len(ob.data.polygons)
    print("joined ->", tris_before, "polys")

    # --- decimate ----------------------------------------------------------
    n = len(ob.data.polygons)
    if n > TARGET_TRIS:
        mod = ob.modifiers.new("Decimate", 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = TARGET_TRIS / n
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        print(f"decimated {n} -> {len(ob.data.polygons)} polys")

    # --- orient / scale ----------------------------------------------------
    # glTF Y-up becomes Blender Z-up on import. Verified against orthographic
    # probes: the widest axis (X) is the wingspan and the propeller sits at -Y,
    # which is already Blender's own "front = -Y" convention. No rotation needed.
    mn, mx = world_bbox(ob)
    span = mx[0] - mn[0]
    s = SEAPLANE_WINGSPAN / span
    print(f"wingspan {span:.4f} -> x{s:.3f} -> {SEAPLANE_WINGSPAN} m")

    # origin: centred in X and Y, Z at the float keels so location.z is the
    # height of the floats above the waterline.
    for v in ob.data.vertices:
        v.co.x = (v.co.x - 0.5*(mn[0]+mx[0])) * s
        v.co.y = (v.co.y - 0.5*(mn[1]+mx[1])) * s
        v.co.z = (v.co.z - mn[2]) * s
    ob.matrix_world = mathutils.Matrix.Identity(4)
    ob.data.update()
    # bound_box is cached, so measure the vertices themselves.
    vs = [v.co for v in ob.data.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]
    mx = [max(v[i] for v in vs) for i in range(3)]
    print("final dims  span=%.2f  length=%.2f  height=%.2f  z0=%.3f" %
          (mx[0]-mn[0], mx[1]-mn[1], mx[2]-mn[2], mn[2]))

    # --- materials ---------------------------------------------------------
    # Rename so nothing downstream mistakes these for island materials, and warm
    # the red slightly - the GLB albedo is a touch darker than the reference's
    # vermilion once it is lit by our sun.
    for slot in ob.material_slots:
        m = slot.material
        if not m: continue
        if not m.name.startswith("MAT_Seaplane_"):
            m.name = "MAT_Seaplane_" + m.name.replace("_primitive0_material", "")
        m.use_backface_culling = False

    # --- textures out of the blend ----------------------------------------
    tex_dir = os.path.join(ROOT, "textures", "seaplane")
    os.makedirs(tex_dir, exist_ok=True)
    kept = 0
    for img in list(bpy.data.images):
        if img.users == 0 or img.type != 'IMAGE':
            continue
        img.name = "SEAPLANE_" + img.name
        path = os.path.join(tex_dir, img.name + ".png")
        img.filepath_raw = path
        img.file_format = 'PNG'
        try:
            img.save()
            img.filepath = bpy.path.relpath(path, start=os.path.join(ROOT, "assets"))
            img.source = 'FILE'
            img.packed_file and img.unpack(method='REMOVE')
            kept += 1
        except Exception as e:
            print("  ! could not externalise", img.name, e)
    print("externalised", kept, "textures ->", tex_dir)

    # --- collection + save -------------------------------------------------
    for c in list(bpy.data.collections):
        try: bpy.data.collections.remove(c)
        except Exception: pass
    col = bpy.data.collections.new("SEAPLANE_ASSET")
    bpy.context.scene.collection.children.link(col)
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    col.objects.link(ob)

    out = os.path.join(ROOT, "assets", "Seaplane_S21.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
    print("SAVED", out, "%.1f MB" % (os.path.getsize(out)/1e6))
    print("SEAPLANE_ASSET_DONE")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC)
    A = ap.parse_args(argv)
    main(A.src)
