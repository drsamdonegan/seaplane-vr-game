"""Reference|render crop sheets for the cliff work.

    python3 scripts/cliffcmp.py <render.png> <out.png> [zoom]

zoom: 'wall' (back wall band), 'full' (whole frame), 'lip' (upper ledges),
      'base' (wall foot + waterline)
"""
import sys
from PIL import Image

REF = "references/original/REF_03_INTERIOR_UPWARD.png"
BOXES = {
    "full": (0, 0, 640, 1064),
    "wall": (150, 300, 470, 620),
    "lip":  (170, 180, 490, 420),
    "base": (120, 520, 500, 760),
}

def main():
    render, out = sys.argv[1], sys.argv[2]
    zoom = sys.argv[3] if len(sys.argv) > 3 else "wall"
    box = BOXES[zoom]
    r = Image.open(REF).convert("RGB")
    g = Image.open(render).convert("RGB")
    if g.size != r.size:
        g = g.resize(r.size, Image.LANCZOS)
    w = box[2]-box[0]; h = box[3]-box[1]
    s = min(2.0, 640.0/w)
    tw, th = int(w*s), int(h*s)
    a = r.crop(box).resize((tw, th), Image.LANCZOS)
    b = g.crop(box).resize((tw, th), Image.LANCZOS)
    sheet = Image.new("RGB", (tw*2+10, th), (18, 18, 18))
    sheet.paste(a, (0, 0)); sheet.paste(b, (tw+10, 0))
    sheet.save(out)
    print("wrote", out, sheet.size)

main()
