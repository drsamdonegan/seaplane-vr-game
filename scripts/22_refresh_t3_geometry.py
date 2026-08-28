"""Replace canonical geometry in Island_T3.blend from the latest T3 NPZ files."""
import bpy, os, sys, argparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import T3_GEOMETRY_Z_SCALE

ROOT = BC.ROOT
EXP = os.path.join(ROOT, "blender", "export")
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--seabed-only", action="store_true")
A = ap.parse_args(argv)


def replace(name, npz_name, collection, material_name):
    old = bpy.data.objects.get(name)
    if old is not None:
        data = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if data.users == 0:
            bpy.data.meshes.remove(data)
    ob = BC.npz_into_scene(os.path.join(EXP, npz_name), name, collection)
    mat = bpy.data.materials.get(material_name)
    if mat is None:
        raise RuntimeError(f"missing material {material_name}")
    ob.data.materials.append(mat)
    if name == "SM_Island_Macro":
        ob.scale.z = T3_GEOMETRY_Z_SCALE
    for mod in list(ob.modifiers):
        if mod.type == 'SUBSURF':
            ob.modifiers.remove(mod)
    return ob


if not A.seabed_only:
    replace("SM_Island_Macro", "island_t3_final.npz", "03_ISLAND_MACRO",
            "MAT_Limestone_Layered")
replace("SM_Island_Seabed", "seabed_t3_final.npz", "06_BEACH_SEABED",
        "MAT_Sand_Seabed")
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
print("T3_GEOMETRY_REFRESHED", bpy.data.filepath)
