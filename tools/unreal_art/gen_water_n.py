import numpy as np
from PIL import Image
import os, sys
SP = os.path.dirname(os.path.abspath(__file__))
N = 1024
def periodic(beta, lo, hi, seed):
    r = np.random.default_rng(seed)
    spec = np.fft.fft2(r.normal(size=(N, N)))
    fy = np.fft.fftfreq(N)[:, None] * N
    fx = np.fft.fftfreq(N)[None, :] * N
    f = np.sqrt(fx**2 + fy**2); f[0,0] = 1e-6
    spec = spec / (f ** beta)
    spec[f < lo] = 0; spec[f > hi] = 0
    out = np.real(np.fft.ifft2(spec))
    return out / (out.std() + 1e-9)
# elongated swell + fine chop
# Sun sparkle at distance comes from HIGH-frequency slope, not from swell. The old
# weights (1.00/0.55/0.28) plus strength 1.6 made a near-flat map, so the sea rendered
# glassy. Push the chop bands up and steepen the whole thing.
h = (0.70 * periodic(1.5, 3, 14, 5)
     + 0.85 * periodic(1.2, 14, 48, 9)
     + 0.70 * periodic(1.0, 48, 150, 17)
     + 0.42 * periodic(0.9, 150, 380, 23))
h = h / (np.abs(h).max() + 1e-9)
strength = float(os.environ.get('SEAPLANE_WATER_N', '0.28'))
gy, gx = np.gradient(h * strength)
nz = np.ones_like(h)
nx, ny = -gx * N / 64.0, -gy * N / 64.0
ln = np.sqrt(nx**2 + ny**2 + nz**2)
nx, ny, nz = nx/ln, ny/ln, nz/ln
img = np.stack([(nx*0.5+0.5), (ny*0.5+0.5), (nz*0.5+0.5)], axis=-1)
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(os.path.join(SP, "T_Water_Normal.png"))
print("wrote water normal")
