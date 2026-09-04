"""Equirectangular sky texture: blue gradient + cumulus clouds. Authored in sRGB."""
import numpy as np, json, sys, os
from PIL import Image

CFG = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
W, H = CFG.get("width", 4096), CFG.get("height", 2048)
SEED = CFG.get("seed", 7)

def smoothstep(e0, e1, x):
    d = e1 - e0
    if abs(d) < 1e-12: d = 1e-12
    t = np.clip((x - e0) / d, 0.0, 1.0)
    return t * t * (3 - 2 * t)

def band_noise(w, h, min_cycles, max_cycles, beta, seed):
    """Periodic band-limited noise. Cycles counted across the full width."""
    r = np.random.default_rng(seed)
    spec = np.fft.fft2(r.normal(size=(h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h * (w / h)   # normalise so cycles compare
    fx = np.fft.fftfreq(w)[None, :] * w
    f = np.sqrt(fx**2 + fy**2)
    f[0, 0] = 1e-6
    spec = spec / (f ** beta)
    spec[f < min_cycles] = 0
    spec[f > max_cycles] = 0
    out = np.real(np.fft.ifft2(spec))
    s = out.std()
    return out / (s if s > 1e-9 else 1.0)

def upto(a, w, h):
    a = a - a.min(); a = a / max(a.max(), 1e-9)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255.0

v = np.linspace(1.0, 0.0, H)[:, None]     # row 0 = zenith
u = np.linspace(0.0, 1.0, W)[None, :]
elev = (v - 0.5) * 2.0                    # +1 zenith, 0 horizon, -1 nadir
ones = np.ones((H, W, 1))

# ---------------- gradient ----------------
zen  = np.array(CFG.get("zenith",  [ 24,  84, 172]), float)
mid  = np.array(CFG.get("mid",     [ 92, 156, 220]), float)
horz = np.array(CFG.get("horizon", [196, 222, 240]), float)
belowc = np.array(CFG.get("below", [150, 178, 198]), float)
t = np.clip(elev, 0.0, 1.0)
sky = (horz + (mid - horz) * smoothstep(0.0, 0.30, t)[..., None]
            + (zen - mid) * smoothstep(0.22, 0.95, t)[..., None]) * ones
bl = smoothstep(0.0, -0.18, elev)[..., None]
sky = sky * (1 - bl) + belowc * bl

# ---------------- sun glow ----------------
sun_az = np.radians(CFG.get("sun_azimuth_deg", 10.0))
sun_el = np.radians(CFG.get("sun_elevation_deg", 58.0))
az = (u - 0.5) * 2.0 * np.pi
el = np.arcsin(np.clip(elev, -1, 1))
cosang = np.sin(el) * np.sin(sun_el) + np.cos(el) * np.cos(sun_el) * np.cos(az - sun_az)
ang = np.arccos(np.clip(cosang, -1, 1))
glow = np.exp(-(ang / np.radians(CFG.get("glow_deg", 22.0))) ** 2)
sky = sky + glow[..., None] * np.array(CFG.get("glow_color", [58, 46, 26]), float)

# ---------------- clouds ----------------
cl = CFG.get("clouds", {})
gw, gh = W // 2, H // 2
n1 = band_noise(gw, gh, cl.get("min_cycles", 14), cl.get("max_cycles", 70), cl.get("beta", 1.15), SEED)
n2 = band_noise(gw, gh, cl.get("min_cycles", 14) * 2.4, cl.get("max_cycles", 70) * 2.4,
                cl.get("beta", 1.15), SEED + 91)
field = upto(n1 + cl.get("detail_amp", 0.25) * n2, W, H)

band = smoothstep(cl.get("band_lo", -0.01), cl.get("band_hi", 0.10), elev) * \
       (1.0 - smoothstep(cl.get("fade_lo", 0.30), cl.get("fade_hi", 0.95), elev) * cl.get("zenith_clear", 0.85))
cover = cl.get("cover", 0.62)
cd = smoothstep(cover, cover + cl.get("soft", 0.10), field) * band * cl.get("opacity", 1.0)
cd = np.clip(cd, 0, 1)

# cumulus shading: bright tops, cooler flat bases
relief = np.gradient(field, axis=0)
relief = relief / (np.abs(relief).std() * 3.0 + 1e-9)
relief = np.clip(relief * cl.get("relief", 1.0), -1, 1)
top = np.array(cl.get("top", [255, 255, 255]), float)
bot = np.array(cl.get("bottom", [178, 194, 212]), float)
cloud_col = bot + (top - bot) * smoothstep(-0.55, 0.35, -relief)[..., None]
cloud_col = cloud_col + glow[..., None] * np.array(cl.get("glow", [22, 18, 10]), float)

sky = sky * (1 - cd[..., None]) + cloud_col * cd[..., None]

img = np.clip(sky, 0, 255).astype(np.uint8)
out = CFG.get("out", os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "T_Sky_Island.png"))
Image.fromarray(img).save(out)
Image.fromarray(img).resize((1200, 600), Image.BICUBIC).save(out.replace(".png", "_preview.png"))
print("wrote", out)
