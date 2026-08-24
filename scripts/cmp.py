"""Side-by-side reference|render sheet for one or more views. Host python3.

  python3 scripts/cmp.py <render_dir> [VIEW ...] [--out path.png] [--h 760]
"""
import sys, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[1:]
args, kw, i = [], {}, 0
while i < len(argv):
    if argv[i].startswith("--"):
        kw[argv[i][2:]] = argv[i+1]; i += 2
    else:
        args.append(argv[i]); i += 1
d = args[0]
views = args[1:] or ["REF_03_INTERIOR_UPWARD", "REF_04_LAGOON_TOPDOWN", "REF_06_ISLAND_AERIAL"]
H = int(kw.get("h", 760))
out = kw.get("out", os.path.join(ROOT, "renders/comparisons/_cmp.png"))
tiles = []
for v in views:
    rp = os.path.join(ROOT, d, "CAM_%s.png" % v)
    if not os.path.exists(rp):
        rp = os.path.join(ROOT, d, "%s.png" % v)
    ref = Image.open(os.path.join(ROOT, "references/original/%s.png" % v)).convert("RGB")
    ren = Image.open(rp).convert("RGB")
    def sc(im): return im.resize((max(1, int(im.width*H/im.height)), H), Image.LANCZOS)
    tiles += [sc(ref), sc(ren)]
w = sum(t.width for t in tiles) + 8*(len(tiles)-1)
sheet = Image.new("RGB", (w, H), (18, 18, 20))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0)); x += t.width + 8
os.makedirs(os.path.dirname(out), exist_ok=True)
sheet.save(out)
print(out, sheet.size)
