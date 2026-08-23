"""Host-python (PIL/numpy/scipy) image helpers for reference analysis and comparison."""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def load_rgb(path, max_w=None):
    im = Image.open(path).convert("RGB")
    if max_w and im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    return im

def to_arr(im):
    return np.asarray(im).astype(np.float32) / 255.0

def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    idx = m & (mx == r); h[idx] = ((g - b)[idx] / d[idx]) % 6
    idx = m & (mx == g); h[idx] = ((b - r)[idx] / d[idx]) + 2
    idx = m & (mx == b); h[idx] = ((r - g)[idx] / d[idx]) + 4
    h = h / 6.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx

def save_mask(mask, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8)).save(path)

def largest_component(mask):
    from scipy import ndimage
    lab, n = ndimage.label(mask)
    if n == 0: return mask
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    return (lab == (int(np.argmax(sizes)) + 1))

def fill_holes(mask):
    from scipy import ndimage
    return ndimage.binary_fill_holes(mask)

def bbox_norm(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0: return None
    h, w = mask.shape
    return dict(x0=float(xs.min()/w), x1=float(xs.max()/w),
                y0=float(ys.min()/h), y1=float(ys.max()/h),
                cx=float(xs.mean()/w), cy=float(ys.mean()/h),
                area_frac=float(mask.sum()/(w*h)))

def grid_overlay(im, path, step=0.05, label_step=0.10):
    im = im.convert("RGB").copy(); d = ImageDraw.Draw(im, "RGBA")
    w, h = im.size
    try: font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", max(11, w//80))
    except Exception: font = ImageFont.load_default()
    n = int(round(1/step))
    for i in range(n+1):
        f = i*step
        major = abs((f/label_step) - round(f/label_step)) < 1e-6
        col = (255,0,0,190) if major else (255,255,255,90)
        d.line([(f*w,0),(f*w,h)], fill=col, width=2 if major else 1)
        d.line([(0,f*h),(w,f*h)], fill=col, width=2 if major else 1)
        if major:
            d.text((f*w+3, 3), f"{f:.2f}", fill=(255,255,0,255), font=font,
                   stroke_width=2, stroke_fill=(0,0,0,255))
            d.text((3, f*h+3), f"{f:.2f}", fill=(0,255,255,255), font=font,
                   stroke_width=2, stroke_fill=(0,0,0,255))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return im

def contact_sheet(items, path, cols=3, cell=(640,420), pad=8, bg=(24,24,28)):
    """items: list of (label, PIL.Image or path)."""
    rows = (len(items)+cols-1)//cols
    W = cols*(cell[0]+pad)+pad; H = rows*(cell[1]+pad+22)+pad
    sheet = Image.new("RGB", (W,H), bg); d = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 15)
    except Exception: font = ImageFont.load_default()
    for i,(label,img) in enumerate(items):
        if isinstance(img,str):
            img = Image.open(img).convert("RGB") if os.path.exists(img) else Image.new("RGB",cell,(60,20,20))
        im = img.convert("RGB").copy(); im.thumbnail(cell, Image.LANCZOS)
        r,c = divmod(i, cols)
        x = pad + c*(cell[0]+pad) + (cell[0]-im.width)//2
        y = pad + r*(cell[1]+pad+22) + 20
        sheet.paste(im,(x,y))
        d.text((pad + c*(cell[0]+pad), pad + r*(cell[1]+pad+22)+2), label, fill=(235,235,235), font=font)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    return path

def overlay_pair(ref_path, render_path, out_path, alpha=0.5):
    a = Image.open(ref_path).convert("RGB")
    b = Image.open(render_path).convert("RGB").resize(a.size, Image.LANCZOS)
    Image.blend(a, b, alpha).save(out_path)
    return out_path

def iou(m1, m2):
    m1 = m1.astype(bool); m2 = m2.astype(bool)
    u = (m1|m2).sum()
    return float((m1&m2).sum()/u) if u else 0.0
