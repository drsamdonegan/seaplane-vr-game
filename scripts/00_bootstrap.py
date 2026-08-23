"""Phase 1/3/4: create the Blender master file - units, collections, cameras,
scale proxies, lighting, and the current blockout geometry.

Run:  blender -b --python scripts/00_bootstrap.py -- [quality]
"""
import bpy, os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import P

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
QUALITY = argv[0] if argv else "blockout"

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

# Preview water is built by scripts/12_lighting.py (depth-graded surface + surf).
BC.clear_collection("10_WATER_PREVIEW")

BC.setup_render(samples=48)
out = BC.save_blend(os.path.join(ROOT, "blender/Island_Master.blend"))
print("SAVED", out)
