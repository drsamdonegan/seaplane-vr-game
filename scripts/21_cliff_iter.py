"""Fast single-camera iteration for the cliff work.

    blender -b blender/Island_Master.blend --python scripts/21_cliff_iter.py -- \
        --cam CAM_REF_03_INTERIOR_UPWARD --out renders/iterations/cliffNNN --samples 48

Renders ONE camera and nothing else, so a shader change can be judged in ~30 s
instead of re-rendering the whole six-frame sheet.
"""
import bpy, sys, os, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--cam", default="CAM_REF_03_INTERIOR_UPWARD")
ap.add_argument("--out", default="renders/iterations/cliff")
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--clay", action="store_true")
A = ap.parse_args(argv)

if A.clay:
    # Flat grey on everything: separates FORM from SHADING. A cliff that looks
    # convincing only because of its texture will fall apart here.
    clay = BC.clay_material("MAT_ClayProbe", (0.55, 0.54, 0.52))
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            ob.data.materials.clear(); ob.data.materials.append(clay)

BC.setup_render(samples=A.samples)
BC.render_camera(A.cam, A.out, scale=A.scale, samples=A.samples)
print("CLIFF_ITER_DONE", A.out)
