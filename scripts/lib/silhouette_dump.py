"""Render solver-grade silhouettes (Workbench + alpha) for every ref camera."""
import bpy, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import solver as S
from params import CAMERAS
ROOT = S.ROOT

def dump(out_dir, res=520, isolate=("SM_Island_Macro",)):
    os.makedirs(out_dir, exist_ok=True)
    prev = {ob.name: ob.hide_render for ob in bpy.data.objects if ob.type == 'MESH'}
    S.setup_silhouette_render()
    S.isolate(set(isolate))
    out = {}
    for c, spec in CAMERAS.items():
        rx, ry = spec["res"]
        w = res; h = max(4, int(round(res*ry/rx)))
        m = S.render_mask(c, w, h)
        g = S.ref_mask(spec["ref"], w, h)
        out[spec["ref"]] = dict(iou=round(S.iou(m, g), 4))
        rgb = np.zeros((h, w, 3), np.uint8)
        rgb[..., 0] = np.where(g & ~m, 240, 0)      # red   = reference only  (missing geometry)
        rgb[..., 1] = np.where(m & ~g, 240, 0)      # green = render only     (excess geometry)
        both = m & g
        for k in range(3): rgb[..., k] = np.where(both, 120, rgb[..., k])
        _save_rgb(rgb, os.path.join(out_dir, f"{spec['ref']}_diff.png"))
        _save_rgb(np.repeat((m*255).astype(np.uint8)[..., None], 3, 2),
                  os.path.join(out_dir, f"{spec['ref']}_render.png"))
    for ob in bpy.data.objects:
        if ob.type == 'MESH': ob.hide_render = prev.get(ob.name, False)
    return out

def _save_rgb(arr, path):
    h, w, _ = arr.shape
    img = bpy.data.images.new(os.path.basename(path), width=w, height=h, alpha=False)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = arr[::-1].astype(np.float32)/255.0
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)
