"""Final high-quality pass: every reference camera plus the close diagnostics.

Samples and resolution only - the bounce counts are deliberately left where the
grade was calibrated, so this is the same picture with the noise taken out rather
than a different one.

    blender -b blender/Island_Master.blend --python scripts/31_showcase.py -- \
        --out renders/showcase --samples 512 --scale 1.0
"""
import bpy, sys, os, time, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import CAMERAS

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="renders/showcase")
ap.add_argument("--samples", type=int, default=512)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--only", default="")
A = ap.parse_args(argv)

SHOTS = [c for c in CAMERAS if c.startswith("CAM_REF_")] + [
    "CAM_DIAG_LAGOON_45", "CAM_DIAG_PLAYER_BEACH",
    "CAM_DIAG_SAND_MACRO", "CAM_DIAG_WATERLINE_CLOSE",
]
if A.only:
    want = set(A.only.split(","))
    SHOTS = [s for s in SHOTS if s in want]

os.makedirs(os.path.join(BC.ROOT, A.out), exist_ok=True)
BC.setup_render(samples=A.samples)
times = {}
for cam in SHOTS:
    if cam not in bpy.data.objects:
        print(f"  SKIP {cam} (not in scene)", flush=True)
        continue
    t = time.time()
    BC.render_camera(cam, f"{A.out}/{cam}", scale=A.scale, samples=A.samples)
    times[cam] = round(time.time()-t, 1)
    print(f"  SHOT {cam} {times[cam]}s", flush=True)
print("SHOWCASE_DONE " + json.dumps(times))
