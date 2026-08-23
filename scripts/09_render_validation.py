"""Render the six reference cameras (+ optional diagnostics) from Island_Master.blend.

Run: blender -b blender/Island_Master.blend --python scripts/09_render_validation.py -- \
        --out renders/iterations/iter000 --scale 0.5 --samples 32 [--diag] [--clay] [--mode beauty|clay|silhouette]
"""
import bpy, os, sys, json, time, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import CAMERAS, DIAG_CAMERAS

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="renders/iterations/iter000")
ap.add_argument("--scale", type=float, default=0.5)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--diag", action="store_true")
ap.add_argument("--mode", default="beauty", choices=["beauty", "clay", "silhouette", "flat"])
ap.add_argument("--only", default="")
A = ap.parse_args(argv)

OUT = os.path.join(ROOT, A.out)
os.makedirs(OUT, exist_ok=True)

def hide_veg_free(): pass

if A.mode in ("clay", "silhouette", "flat"):
    clay = BC.clay_material("MAT_Clay_Render", (0.63, 0.62, 0.60))
    if A.mode == "silhouette":
        clay.use_nodes = True
        nt = clay.node_tree; nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0, 0, 0, 1)
        nt.links.new(e.outputs[0], o.inputs["Surface"])
        # white world
        w = bpy.context.scene.world; w.use_nodes = True
        wnt = w.node_tree; wnt.nodes.clear()
        wo = wnt.nodes.new("ShaderNodeOutputWorld"); wb = wnt.nodes.new("ShaderNodeBackground")
        wb.inputs[0].default_value = (1, 1, 1, 1); wb.inputs[1].default_value = 1.0
        wnt.links.new(wb.outputs[0], wo.inputs["Surface"])
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and not ob.name.startswith("NOEXPORT_"):
            ob.data.materials.clear(); ob.data.materials.append(clay)
    # hide the water preview for clay/silhouette reads
    wp = bpy.data.collections.get("10_WATER_PREVIEW")
    if wp:
        for ob in wp.objects:
            ob.hide_render = (A.mode != "beauty")

BC.setup_render(samples=A.samples)
if A.mode == "silhouette":
    bpy.context.scene.cycles.samples = 4
    bpy.context.scene.view_settings.view_transform = 'Standard'

names = list(CAMERAS.keys())
if A.diag: names += list(DIAG_CAMERAS.keys())
if A.only: names = [n for n in names if A.only in n]

log = {}
for n in names:
    t = time.time()
    p = os.path.join(OUT, n + ".png")
    BC.render_camera(n, p, scale=A.scale)
    log[n] = round(time.time()-t, 2)
    print(f"RENDERED {n} {log[n]}s -> {os.path.relpath(p, ROOT)}", flush=True)

with open(os.path.join(OUT, "render_log.json"), "w") as f:
    json.dump(dict(mode=A.mode, scale=A.scale, samples=A.samples, times=log), f, indent=2)
print("RENDER_DONE", json.dumps(log))
