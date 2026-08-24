"""Render one reference camera from several candidate placements in a single
Blender session, so a framing decision costs one process start instead of N.

  blender -b <blend> --python scripts/20_cam_sweep.py -- --cam CAM_REF_03_INTERIOR_UPWARD \
      --out renders/diagnostics/sweep --specs "x,y,z,pitch,yaw,lens; ..."
"""
import bpy, os, sys, math, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import CAMERAS

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--cam", default="CAM_REF_03_INTERIOR_UPWARD")
ap.add_argument("--out", default="renders/diagnostics/sweep")
ap.add_argument("--scale", type=float, default=0.55)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--specs", required=True)
A = ap.parse_args(argv)

BC.setup_render(samples=A.samples)
ob = bpy.data.objects[A.cam]
out = os.path.join(BC.ROOT, A.out)
os.makedirs(out, exist_ok=True)
for i, spec in enumerate([s for s in A.specs.split(";") if s.strip()]):
    x, y, z, pitch, yaw, lens = [float(v) for v in spec.split(",")]
    ob.location = (x, y, z)
    ob.rotation_euler = [math.radians(pitch), 0.0, math.radians(yaw)]
    ob.data.lens = lens
    p = os.path.join(out, "cand_%02d.png" % i)
    BC.render_camera(A.cam, p, scale=A.scale)
    print(f"CAND {i:02d} loc=({x},{y},{z}) pitch={pitch} yaw={yaw} lens={lens} -> {p}", flush=True)
print("SWEEP_DONE")
