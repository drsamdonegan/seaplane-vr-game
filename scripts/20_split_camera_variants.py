"""Split the transient dual-geometry master into memory-safe camera files.

The full rebuild temporarily carries both final terrains so materials, lighting,
and Geometry Nodes can be applied in one deterministic pass.  Keeping both
three-million-triangle meshes in the interactive .blend exceeds the stable GUI
memory budget, so this final stage writes one canonical master and one REF_06
camera file.  ``blender_common.render_camera`` switches between them on demand.
"""
import bpy, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import T3_GEOMETRY_Z_SCALE

ROOT = BC.ROOT
MASTER = os.path.join(ROOT, "blender", "Island_Master.blend")
T3_FILE = os.path.join(ROOT, "blender", "Island_T3.blend")


def remove_object(ob):
    data = getattr(ob, "data", None)
    bpy.data.objects.remove(ob, do_unlink=True)
    if data is not None and getattr(data, "users", 1) == 0:
        try:
            bpy.data.meshes.remove(data)
        except (TypeError, RuntimeError):
            pass


def make_t3_file():
    for name in ("SM_Island_Macro", "SM_Island_Seabed"):
        ob = bpy.data.objects.get(name)
        if ob is not None:
            remove_object(ob)

    for base, alt in (("SM_Island_Macro", "NOEXPORT_SM_Island_Macro_T3"),
                      ("SM_Island_Seabed", "NOEXPORT_SM_Island_Seabed_T3")):
        ob = bpy.data.objects.get(alt)
        if ob is None:
            raise RuntimeError(f"missing camera variant object {alt}")
        ob.name = base
        ob.data.name = base
        ob.hide_render = False
        if base == "SM_Island_Macro":
            ob.scale.z = T3_GEOMETRY_Z_SCALE

    for ob in list(bpy.data.objects):
        if ob.name.startswith("GN_Veg_"):
            remove_object(ob)
    for ob in list(bpy.data.objects):
        prefix = "NOEXPORT_GN_Veg_T3_"
        if ob.name.startswith(prefix):
            suffix = ob.name[len(prefix):]
            ob.name = "GN_Veg_" + suffix
            ob.data.name = "GN_VegPoints_" + suffix
            ob.hide_render = False

    # T4-only foreground trees are irrelevant to REF_06 and need not consume
    # depsgraph or save-file memory in the alternate camera file.
    t4 = bpy.data.objects.get("NOEXPORT_GN_Veg_T4Foreground")
    if t4 is not None:
        remove_object(t4)

    bpy.ops.wm.save_as_mainfile(filepath=T3_FILE, compress=True)
    print("T3_VARIANT_SAVED", T3_FILE)


def strip_master():
    bpy.ops.wm.open_mainfile(filepath=MASTER)
    for name in ("NOEXPORT_SM_Island_Macro_T3", "NOEXPORT_SM_Island_Seabed_T3"):
        ob = bpy.data.objects.get(name)
        if ob is not None:
            remove_object(ob)
    for ob in list(bpy.data.objects):
        if ob.name.startswith("NOEXPORT_GN_Veg_T3_"):
            remove_object(ob)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True)
    print("MASTER_VARIANT_STRIPPED", MASTER)


if __name__ == "__main__":
    make_t3_file()
    strip_master()
    print("VARIANTS_SPLIT_DONE")
