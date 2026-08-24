"""Sweep REF_03 camera candidates and score each on FRAME COMPOSITION.

Percentile matching cannot fix a framing error: if a quarter of the frame is sky
where the reference has 4%, every tone statistic is measuring the wrong picture.
Score on what fraction of frame is sky / water / bright rock / dark rock, plus how
far the sunlit wall reaches across and up the frame.

    blender -b blender/Island_Master.blend --python scripts/26_cam_compose.py -- \
        --out renders/iterations/camsweep
"""
import bpy, sys, os, math, json, argparse
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import CAMERAS

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="renders/iterations/camsweep")
ap.add_argument("--samples", type=int, default=12)
A = ap.parse_args(argv)

BASE = CAMERAS["CAM_REF_03_INTERIOR_UPWARD"]
CANDIDATES = []
for pitch in (108.0, 113.0, 118.0, 123.0):
    for back in (0.0, 8.0, 16.0):
        for lens in (28.0, 34.0):
            CANDIDATES.append(dict(pitch=pitch, back=back, lens=lens))

# Reference composition, measured by scripts/23_wallstat.py's masks.
TARGET = dict(sky=0.042, water=0.230, bright=0.237, dark=0.190)


def measure(path):
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB").resize((640, 1064)), float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a.mean(2)
    foliage = (g > r + 10) & (g > b + 10)
    sky = (b > r - 12) & (lum > 120) & ~foliage
    water = (b > r + 10) & (lum <= 120) & ~foliage
    rock = ~(foliage | sky | water)
    bright = rock & (lum > 150)
    dark = rock & (lum <= 70)
    cols = bright.mean(0); ci = np.where(cols > 0.04)[0]
    rows = bright.mean(1); ri = np.where(rows > 0.04)[0]
    return dict(sky=sky.mean(), water=water.mean(), bright=bright.mean(),
                dark=dark.mean(),
                cmax=(ci[-1]/640.0 if len(ci) else 0.0),
                rmin=(ri[0]/1064.0 if len(ri) else 1.0))


def score(m):
    s = sum(abs(m[k] - TARGET[k]) for k in TARGET)
    s += 0.6*abs(m["cmax"] - 1.00)        # sunlit wall should reach the right edge
    s += 0.6*abs(m["rmin"] - 0.04)        # and start near the top of frame
    return s


cam = bpy.data.objects["CAM_REF_03_INTERIOR_UPWARD"]
yaw = math.radians(BASE["rot"][2])
# "back" retreats along the camera's own horizontal view direction; at pitch 90 the
# view direction is (-sin z, cos z, 0), so backing off is the negative of that.
vx, vy = -math.sin(yaw), math.cos(yaw)
results = []
BC.setup_render(samples=A.samples)
for i, c in enumerate(CANDIDATES):
    cam.location = (BASE["loc"][0] - vx*c["back"],
                    BASE["loc"][1] - vy*c["back"], BASE["loc"][2])
    cam.rotation_euler = (math.radians(c["pitch"]), 0.0, yaw)
    cam.data.lens = c["lens"]
    p = f"{A.out}_{i:02d}"
    BC.render_camera("CAM_REF_03_INTERIOR_UPWARD", p, samples=A.samples)
    m = measure(p + ".png")
    s = score(m)
    results.append((s, i, c, m))
    print(f"{i:02d} pitch{c['pitch']:6.1f} back{c['back']:5.1f} lens{c['lens']:5.1f} "
          f"| sky {m['sky']:.3f} water {m['water']:.3f} bright {m['bright']:.3f} "
          f"dark {m['dark']:.3f} cmax {m['cmax']:.2f} rmin {m['rmin']:.2f} | score {s:.3f}")

results.sort()
print("\nBEST")
for s, i, c, m in results[:5]:
    print(f"  {i:02d} score {s:.3f}  pitch {c['pitch']} back {c['back']} lens {c['lens']}")
print("TARGET  sky 0.042 water 0.230 bright 0.237 dark 0.190 cmax 1.00 rmin 0.04")
print("CAM_COMPOSE_DONE")
