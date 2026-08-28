"""Phase 1/3/4: create the Blender master file - units, collections, cameras,
scale proxies, lighting, and the current blockout geometry.

Run:  blender -b --python scripts/00_bootstrap.py -- [quality] [--base-only]
"""
import bpy, os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import P

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
QUALITY = argv[0] if argv else "blockout"
BASE_ONLY = "--base-only" in argv

bpy.ops.wm.read_factory_settings(use_empty=True)
BC.setup_units()
BC.ensure_collections()
BC.build_cameras()
BC.build_scale_proxies()
BC.build_lighting()

clay = BC.clay_material("MAT_Clay_Rock", (0.60, 0.575, 0.545))
sandclay = BC.clay_material("MAT_Clay_Sand", (0.74, 0.66, 0.50))

EXP = os.path.join(ROOT, "blender/export")
isl = os.path.join(EXP, f"island_{QUALITY}.npz")
sea = os.path.join(EXP, f"seabed_{QUALITY}.npz")
isl_t3 = os.path.join(EXP, f"island_t3_{QUALITY}.npz")
sea_t3 = os.path.join(EXP, f"seabed_t3_{QUALITY}.npz")

required = (isl, sea) if BASE_ONLY else (isl, sea, isl_t3, sea_t3)
missing = [path for path in required if not os.path.isfile(path)]
if missing:
    raise FileNotFoundError(
        "bootstrap requires a complete base+T3 geometry set; missing: "
        + ", ".join(missing))

BC.clear_collection("03_ISLAND_MACRO")
BC.clear_collection("06_BEACH_SEABED")
if os.path.exists(isl):
    ob = BC.npz_into_scene(isl, "SM_Island_Macro", "03_ISLAND_MACRO")
    BC.assign_material(ob, clay)
    print("island:", len(ob.data.vertices), "verts", len(ob.data.polygons), "faces")
if os.path.exists(sea):
    ob2 = BC.npz_into_scene(sea, "SM_Island_Seabed", "06_BEACH_SEABED")
    BC.assign_material(ob2, sandclay)
    print("seabed:", len(ob2.data.vertices), "verts")
if not BASE_ONLY and os.path.exists(isl_t3):
    ob3 = BC.npz_into_scene(
        isl_t3, "NOEXPORT_SM_Island_Macro_T3", "03_ISLAND_MACRO")
    BC.assign_material(ob3, clay)
    ob3.hide_render = True
    print("t3 island:", len(ob3.data.vertices), "verts",
          len(ob3.data.polygons), "faces")
if not BASE_ONLY and os.path.exists(sea_t3):
    ob4 = BC.npz_into_scene(
        sea_t3, "NOEXPORT_SM_Island_Seabed_T3", "06_BEACH_SEABED")
    BC.assign_material(ob4, sandclay)
    ob4.hide_render = True
    print("t3 seabed:", len(ob4.data.vertices), "verts")

# Preview water is built by scripts/12_lighting.py (depth-graded surface + surf).
BC.clear_collection("10_WATER_PREVIEW")

BC.setup_render(samples=48)
out = BC.save_blend(os.path.join(ROOT, "blender/Island_Master.blend"))
print("SAVED", out)
expected = ["SM_Island_Macro", "SM_Island_Seabed"]
if not BASE_ONLY:
    expected += ["NOEXPORT_SM_Island_Macro_T3", "NOEXPORT_SM_Island_Seabed_T3"]
bad = [name for name in expected
       if bpy.data.objects.get(name) is None
       or bpy.data.objects[name].type != 'MESH'
       or len(bpy.data.objects[name].data.vertices) == 0]
if bad:
    raise RuntimeError("bootstrap saved incomplete geometry: " + ", ".join(bad))
print("BOOTSTRAP_DONE", QUALITY, "base-only" if BASE_ONLY else "base+t3", flush=True)
