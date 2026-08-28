"""Refresh every camera in the master file from params.py and save.

Camera tweaks are the fastest iteration in the whole pipeline, so they get their
own entry point instead of forcing a full rebuild:

    blender -b blender/Island_Master.blend --python scripts/19_cameras.py
"""
import bpy, os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import CAMERAS, DIAG_CAMERAS

BC.ensure_collections()
BC.build_cameras()
for n in list(CAMERAS) + list(DIAG_CAMERAS):
    ob = bpy.data.objects.get(n)
    if ob is None: continue
    d = math.degrees
    print(f"  {n:32s} loc=({ob.location.x:.1f},{ob.location.y:.1f},{ob.location.z:.1f}) "
          f"rot=({d(ob.rotation_euler.x):.1f},{d(ob.rotation_euler.y):.1f},{d(ob.rotation_euler.z):.1f})")
BC.save_blend(bpy.data.filepath or os.path.join(BC.ROOT, "blender/Island_Master.blend"))
print("CAMERAS_DONE")
