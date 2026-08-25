"""Deterministic vectorised value noise (numpy only). Seeded, reproducible."""
import numpy as np

def _hash(ix, iy, iz, seed):
    n = (ix.astype(np.int64) * np.int64(374761393)
         + iy.astype(np.int64) * np.int64(668265263)
         + iz.astype(np.int64) * np.int64(1274126177)
         + np.int64(seed) * np.int64(2654435761))
    n = n & np.int64(0x7FFFFFFF)
    n = (n ^ (n >> 13)) * np.int64(1274126177)
    n = n & np.int64(0x7FFFFFFF)
    n = n ^ (n >> 16)
    return (n & np.int64(0x7FFFFFFF)).astype(np.float32) / np.float32(0x7FFFFFFF)

def _smoother(t):
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

def value3(x, y, z, seed=0):
    """Trilinear value noise on the integer lattice. Inputs are broadcastable arrays."""
    x = np.asarray(x, np.float32); y = np.asarray(y, np.float32); z = np.asarray(z, np.float32)
    ix = np.floor(x); iy = np.floor(y); iz = np.floor(z)
    fx = _smoother(x - ix); fy = _smoother(y - iy); fz = _smoother(z - iz)
    ix = ix.astype(np.int32); iy = iy.astype(np.int32); iz = iz.astype(np.int32)
    def c(dx, dy, dz): return _hash(ix + dx, iy + dy, iz + dz, seed)
    c00 = c(0,0,0)*(1-fx) + c(1,0,0)*fx
    c10 = c(0,1,0)*(1-fx) + c(1,1,0)*fx
    c01 = c(0,0,1)*(1-fx) + c(1,0,1)*fx
    c11 = c(0,1,1)*(1-fx) + c(1,1,1)*fx
    c0 = c00*(1-fy) + c10*fy
    c1 = c01*(1-fy) + c11*fy
    return (c0*(1-fz) + c1*fz) * 2.0 - 1.0          # -1..1

def value2(x, y, seed=0):
    return value3(x, y, np.float32(0.5), seed)

def fbm3(x, y, z, freq, octaves=4, lac=2.03, gain=0.5, seed=0):
    a = 1.0; f = freq; tot = np.zeros(np.broadcast(x, y, z).shape, np.float32); norm = 0.0
    for o in range(octaves):
        tot += a * value3(x*f, y*f, z*f, seed + o*1013)
        norm += a; a *= gain; f *= lac
    return tot / norm

def fbm2(x, y, freq, octaves=4, lac=2.03, gain=0.5, seed=0):
    a = 1.0; f = freq; tot = np.zeros(np.broadcast(x, y).shape, np.float32); norm = 0.0
    for o in range(octaves):
        tot += a * value2(x*f, y*f, seed + o*1013)
        norm += a; a *= gain; f *= lac
    return tot / norm

def ridged2(x, y, freq, octaves=4, lac=2.05, gain=0.5, seed=0):
    a = 1.0; f = freq; tot = np.zeros(np.broadcast(x, y).shape, np.float32); norm = 0.0
    for o in range(octaves):
        tot += a * (1.0 - np.abs(value2(x*f, y*f, seed + o*7717)))
        norm += a; a *= gain; f *= lac
    return (tot / norm) * 2.0 - 1.0

# ---- smooth boolean ops (polynomial) -------------------------------------
def smin(a, b, k):
    if k <= 1e-6: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5*(b - a)/k, 0.0, 1.0)
    return b*(1-h) + a*h - k*h*(1-h)

def smax(a, b, k):
    if k <= 1e-6: return np.maximum(a, b)
    return -smin(-a, -b, k)

def smoothstep(e0, e1, x):
    t = np.clip((x - e0)/(e1 - e0 + 1e-9), 0.0, 1.0)
    return t*t*(3 - 2*t)

def pwl(table, x):
    """Piecewise-linear lookup from [(x0,y0),(x1,y1),...] (sorted)."""
    xs = np.array([t[0] for t in table], np.float32)
    ys = np.array([t[1] for t in table], np.float32)
    return np.interp(x, xs, ys).astype(np.float32)

def blocky2(x, y, cell, seed=0, warp=0.0):
    """Piecewise-CONSTANT 2D value noise: one value per cell, hard edge between.

    fbm2 warps a field smoothly, and smooth is exactly the wrong answer for
    bedding. Where a fault or a major joint crosses a cliff the courses STEP - the
    bed on one side does not line up with the bed on the other - and it is that
    discontinuity, not any amount of undulation, that stops a bedded face from
    reading as wood grain. `warp` bends the cell boundaries off the lattice so the
    breaks do not form a visible grid.
    """
    x = np.asarray(x, np.float32)/np.float32(cell)
    y = np.asarray(y, np.float32)/np.float32(cell)
    if warp:
        wx = x + warp*fbm2(x, y, 0.7, 2, seed=seed+7)
        wy = y + warp*fbm2(x, y, 0.7, 2, seed=seed+11)
        x, y = wx, wy
    ix = np.floor(x).astype(np.int32); iy = np.floor(y).astype(np.int32)
    return (_hash(ix, iy, np.zeros_like(ix), seed)*2.0 - 1.0).astype(np.float32)


def panel_tilt(x, y, cell, seed, amp):
    """Per-panel bedding tilt: a small plane rotation that resets at each cell.

    A jog moves a whole panel of bedding up or down but leaves every course in it
    parallel to every course next door, so the wall still reads as one set of
    contour lines. Giving each panel its own dip makes the courses meet the panel
    boundary at an angle, which is what real jointed bedding does and what finally
    stops a cliff looking like a topographic map.
    """
    x = np.asarray(x, np.float32); y = np.asarray(y, np.float32)
    c = np.float32(cell)
    ix = np.floor(x/c); iy = np.floor(y/c)
    cx = (ix + 0.5)*c; cy = (iy + 0.5)*c
    tx = (_hash(ix.astype(np.int32), iy.astype(np.int32),
                np.zeros_like(ix, np.int32), seed)*2.0 - 1.0)
    ty = (_hash(ix.astype(np.int32), iy.astype(np.int32),
                np.ones_like(ix, np.int32), seed + 17)*2.0 - 1.0)
    return (amp*(tx*(x - cx) + ty*(y - cy))).astype(np.float32)



def blocky3(x, y, z, cell_xy, cell_z, seed=0, warp=0.0):
    """Piecewise-CONSTANT 3D value noise: one value per block, hard face between.

    blocky2 with a third axis, and blocks wider than they are tall - which is what
    a bedded limestone actually breaks into. Without the warp the world is on a
    perfect axis-aligned grid and the seams run dead straight for a hundred metres.
    """
    x = np.asarray(x, np.float32)/np.float32(cell_xy)
    y = np.asarray(y, np.float32)/np.float32(cell_xy)
    z = np.asarray(z, np.float32)/np.float32(cell_z)
    if warp:
        wx = x + warp*fbm2(x, y, 0.7, 2, seed=seed+7)
        wy = y + warp*fbm2(x, y, 0.7, 2, seed=seed+11)
        x, y = wx, wy
    ix = np.floor(x).astype(np.int32)
    iy = np.floor(y).astype(np.int32)
    iz = np.floor(z).astype(np.int32)
    return (_hash(ix, iy, iz, seed)*2.0 - 1.0).astype(np.float32)
