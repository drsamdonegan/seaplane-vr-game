"""Tileable stratified limestone: bedding planes, joints, mottling. sRGB base + normal + roughness."""
import numpy as np, json, sys, os
from PIL import Image

CFG = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
S = CFG.get("size", 2048)
SPAN = CFG.get("span_m", 14.0)          # metres covered by one tile
rng = np.random.default_rng(CFG.get("seed", 3))

def pnoise(lo, hi, beta, seed, n=S):
    r = np.random.default_rng(seed)
    spec = np.fft.fft2(r.normal(size=(n, n)))
    fy = np.fft.fftfreq(n)[:, None] * n
    fx = np.fft.fftfreq(n)[None, :] * n
    f = np.sqrt(fx**2 + fy**2); f[0, 0] = 1e-6
    spec = spec / (f ** beta); spec[f < lo] = 0; spec[f > hi] = 0
    o = np.real(np.fft.ifft2(spec))
    return o / (o.std() + 1e-9)

def anoise(fxlo, fxhi, fylo, fyhi, beta, seed, n=S):
    """Anisotropic band noise - use a narrow fy band for near-vertical structure."""
    r = np.random.default_rng(seed)
    spec = np.fft.fft2(r.normal(size=(n, n)))
    fy = np.abs(np.fft.fftfreq(n)[:, None] * n)
    fx = np.abs(np.fft.fftfreq(n)[None, :] * n)
    f = np.sqrt(fx**2 + fy**2); f[0, 0] = 1e-6
    spec = spec / (f ** beta)
    spec[(fx < fxlo) | (fx > fxhi) | (fy < fylo) | (fy > fyhi)] = 0
    o = np.real(np.fft.ifft2(spec))
    return o / (o.std() + 1e-9)

def smooth(e0, e1, x):
    d = e1 - e0
    if abs(d) < 1e-12: d = 1e-12
    t = np.clip((x - e0) / d, 0, 1)
    return t * t * (3 - 2 * t)

yy, xx = np.mgrid[0:S, 0:S].astype(float)
v = yy / S                                    # 0..1 vertical
# warp bedding so beds are not dead straight
warp = (pnoise(2, 7, 1.6, 11) * 0.62 + pnoise(8, 30, 1.3, 12) * 0.38) * CFG.get("warp", 0.012)
vv = v + warp

# ---- bedding: stack of beds with varying thickness ----
nbeds = CFG.get("beds", 26)
_w = rng.uniform(0.35, 1.0, nbeds) ** 2.1     # squared -> a few thick beds dominate
_w = _w / _w.sum()
edges = np.concatenate([[0.0], np.cumsum(_w)])
edges[-1] = 1.0
bed_id = np.zeros_like(vv); bed_tone = np.zeros_like(vv); contact = np.zeros_like(vv)
tones = rng.uniform(0.86, 1.07, nbeds)
for i in range(nbeds):
    lo, hi = edges[i], edges[i + 1]
    m = (np.mod(vv, 1.0) >= lo) & (np.mod(vv, 1.0) < hi)
    bed_id[m] = i
    bed_tone[m] = tones[i]
    # dark recessed line at the base of each bed
    d = np.abs(np.mod(vv, 1.0) - lo)
    contact += np.exp(-(d / CFG.get("contact_w", 0.0022)) ** 2)
contact = np.clip(contact, 0, 1)

# ---- vertical joints ----
jf = anoise(CFG.get("joint_fx", [5, 22])[0], CFG.get("joint_fx", [5, 22])[1], 0, 4, 0.9, 23)
jt = CFG.get("joint_thr", 1.35)
joints = smooth(jt, jt + 0.45, np.abs(jf))
# joints fade in and out vertically instead of running the full height
jmask = joints * smooth(0.15, 0.75, np.abs(anoise(0, 3, 2, 9, 1.2, 29)))

# ---- vertical water staining: dark streaks running down from ledges ----
streak_seed = CFG.get("streak_seed", 71)
streak = anoise(CFG.get("streak_fx", [8, 40])[0], CFG.get("streak_fx", [8, 40])[1],
                0, 3, 0.8, streak_seed)
streak = smooth(CFG.get("streak_thr", 0.55), CFG.get("streak_thr", 0.55) + 0.9, np.abs(streak))
# stains start at a contact and fade downward
fade = np.zeros_like(streak)
run = CFG.get("streak_run", 0.16)
acc = np.zeros(S)
for r in range(S):
    acc = np.maximum(acc * (1.0 - 1.0 / (run * S)), contact[r])
    fade[r] = acc
streak = streak * fade * CFG.get("streak_amt", 0.55)

# ---- blocky breakout: bite irregular chunks out of the bed edges ----
blk = anoise(CFG.get("block_fx", [10, 46])[0], CFG.get("block_fx", [10, 46])[1],
             2, 20, 0.9, CFG.get("block_seed", 83))
breakout = smooth(CFG.get("block_thr", 1.10), CFG.get("block_thr", 1.10) + 0.35, np.abs(blk))
breakout = breakout * smooth(0.0, 0.45, contact + 0.25 * jmask)

# ---- karren: vertical solution grooves ----
# The signature of weathered coastal limestone and the most obvious thing missing from
# our cliffs: narrow channels running straight down the face, cutting across the beds.
# A narrow fy band with a wide fx band gives structure that varies fast horizontally
# and slowly vertically, i.e. vertical stripes.
kf = anoise(CFG.get("karren_fx", [22, 80])[0], CFG.get("karren_fx", [22, 80])[1],
            0, 3, 0.75, CFG.get("karren_seed", 53))
kt = CFG.get("karren_thr", 0.55)
karren = smooth(kt, kt + 0.65, np.abs(kf))
# grooves deepen down-face and are interrupted where a bed juts out
karren = karren * smooth(0.0, 0.6, 1.0 - 0.7 * contact)
# A single narrow band gives evenly spaced grooves that read as corduroy. Vary depth
# and coverage with a low-frequency mask so grooves cluster, and blend a second,
# coarser band so their widths differ.
kf2 = anoise(CFG.get("karren_fx2", [6, 26])[0], CFG.get("karren_fx2", [6, 26])[1],
             0, 2, 0.9, CFG.get("karren_seed", 53) + 7)
karren2 = smooth(kt + 0.1, kt + 0.8, np.abs(kf2))
karren = np.maximum(karren * 0.75, karren2)
kmask = 0.5 + 0.5 * np.tanh(pnoise(2, 11, 1.5, CFG.get("karren_seed", 53) + 19) * 1.1)
karren = karren * smooth(0.18, 0.86, kmask)

# ---- mottling / weathering ----
mot = 0.5 + 0.5 * np.tanh(pnoise(3, 40, 1.35, 37) * 0.8)
fine = pnoise(60, 340, 1.0, 41)

# ---- height ----
h = (bed_tone - 0.9) * 0.5
h -= contact * CFG.get("contact_depth", 0.55)
h -= jmask * CFG.get("joint_depth", 0.45)
h -= breakout * CFG.get("block_depth", 0.40)
h -= karren * CFG.get("karren_depth", 0.55)
h += mot * 0.10 + fine * 0.045
h = h - h.min(); h /= max(h.max(), 1e-9)

# ---- colour ----
pale = np.array(CFG.get("pale", [226, 219, 198]), float)
mid  = np.array(CFG.get("mid",  [198, 187, 162]), float)
dark = np.array(CFG.get("dark", [150, 138, 116]), float)
stain= np.array(CFG.get("stain",[176, 156, 122]), float)
t = np.clip((bed_tone - 0.70) / 0.42, 0, 1)[..., None]
col = dark + (mid - dark) * np.clip(t*2,0,1) + (pale - mid) * np.clip(t*2-1,0,1)
col = col * (0.90 + 0.20 * mot)[..., None]
col = col * (1.0 - 0.45 * contact)[..., None]
col = col * (1.0 - 0.35 * jmask)[..., None]
col = col * (1.0 - 0.30 * breakout)[..., None]
col = col * (1.0 - 0.28 * karren)[..., None]
# staining is warm grey-brown, not just darker
stain_col = np.array(CFG.get("streak_color", [96, 84, 68]), float)
sm2 = np.clip(streak, 0, 1)[..., None]
col = col * (1 - sm2) + stain_col * sm2
sm = smooth(0.45, 0.95, mot)[..., None]
col = col * (1 - sm * 0.25) + stain * (sm * 0.25)
macro = 0.5 + 0.5 * np.tanh(pnoise(1, 4, 1.7, 61) * 0.9)
col = col * (0.94 + 0.13 * macro)[..., None]
col = col + fine[..., None] * 6.0
# Measured against REF_A at matched framing: mean luminance already agreed (165 vs 165)
# but tonal spread did not -- std 29.5 against the reference's 42.0, spanning 123-203
# where the reference spans 114-236. The rock needs deeper recesses AND brighter sunlit
# faces, so expand contrast about the mean rather than shifting brightness.
_k = CFG.get("contrast", 1.0)
if _k != 1.0:
    _m = col.mean()
    col = _m + (col - _m) * _k
base = np.clip(col, 0, 255).astype(np.uint8)

# ---- normal from height ----
strength = CFG.get("normal_strength", 2.4)
gy, gx = np.gradient(h * strength)
sc = S / SPAN * 0.04
nx, ny, nz = -gx * sc, -gy * sc, np.ones_like(h)
ln = np.sqrt(nx**2 + ny**2 + nz**2)
nrm = np.stack([nx/ln * 0.5 + 0.5, ny/ln * 0.5 + 0.5, nz/ln * 0.5 + 0.5], -1)

# ---- roughness ----
rough = 0.72 + 0.20 * (1 - mot) + 0.10 * contact - 0.06 * t[..., 0]         + 0.10 * breakout + 0.06 * np.clip(streak, 0, 1)
rough = np.clip(rough, 0.35, 0.97)

out = os.path.dirname(os.path.abspath(sys.argv[1]))
Image.fromarray(base).save(os.path.join(out, "T_Rock_Base.png"))
Image.fromarray((np.clip(nrm,0,1)*255).astype(np.uint8)).save(os.path.join(out, "T_Rock_Normal.png"))
Image.fromarray((rough*255).astype(np.uint8)).save(os.path.join(out, "T_Rock_Rough.png"))
Image.fromarray(base).resize((512,512)).save(os.path.join(out, "rock_preview.png"))
print("rock textures written", base.shape)
