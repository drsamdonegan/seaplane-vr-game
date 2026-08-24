"""Parametric signed-distance field for the island + marching-cubes meshing.

F(x,y,z) < 0  ==  solid rock.   Runs on host python3 (numpy / scipy / skimage).

The field is assembled from, in order:
  1. a plan-view outer-coastline field           -> vertical outer cliffs
  2. a cliff-top height field                    -> the plateau + rear peak
  3. an interior-void field (lagoon + channel)   -> the cove, OVERHANGING with height
  4. a rock-bridge solid unioned back over the channel  -> the sea arch
  5. layered-limestone strata + meso fracture + micro roughness displacement
  6. a wave-cut undercut notch at the waterline

Vertex masks (R/G/B/A) are evaluated analytically at the mesh vertices, so they are
exact, cheap and transfer straight to Unreal.
"""
import os, sys, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import noise as N
from params import P as _P, SEED


# ----------------------------------------------------------------- plan fields
def outer_plan(X, Y, P, seed):
    """Negative inside the outer coastline. Approximate signed distance in metres."""
    cx, cy = P["outer_centre"]
    dx = X - cx; dy = Y - cy
    r = np.sqrt(dx*dx + dy*dy) + 1e-6
    # theta measured from -Y (front), CCW
    th = (np.arctan2(dx, -dy)) % (2*math.pi)
    radii = np.array(P["outer_radii"], np.float32)
    n = len(radii)
    t = th / (2*math.pi) * n
    i0 = np.floor(t).astype(np.int32) % n
    i1 = (i0 + 1) % n
    im1 = (i0 - 1) % n
    i2 = (i0 + 2) % n
    f = (t - np.floor(t)).astype(np.float32)
    # Catmull-Rom around the loop -> smooth, tangent-continuous coastline
    p0, p1, p2, p3 = radii[im1], radii[i0], radii[i1], radii[i2]
    R = 0.5*((2*p1) + (-p0 + p2)*f + (2*p0 - 5*p1 + 4*p2 - p3)*f*f
             + (-p0 + 3*p1 - 3*p2 + p3)*f*f*f)
    R = R + P["outer_noise_amp"] * N.fbm2(X, Y, P["outer_noise_freq"], 4, seed=seed+11)
    R = R + 0.45*P["outer_noise_amp"] * N.ridged2(X, Y, P["outer_noise_freq"]*2.7, 3, seed=seed+12)
    return (r - R).astype(np.float32)


def top_height(X, Y, P, seed):
    """Cliff-top elevation field, blended from the control points."""
    num = np.zeros_like(X); den = np.zeros_like(X)
    base = np.float32(P["top_base_height"])
    for (px, py, h, rad) in P["top_points"]:
        d = np.sqrt((X-px)**2 + (Y-py)**2)
        w = np.clip(1.0 - (d/rad)**2, 0.0, 1.0)**2
        num += w * (h - base); den += w
    H = base + num / np.maximum(den, 1e-4) * np.clip(den, 0.0, 1.0)
    H = base + (H - base)                                     # keep explicit
    # rugged the rear peak more than the plateau
    pk = np.exp(-(((X-P["peak_centre"][0])**2 + (Y-P["peak_centre"][1])**2) / (P["peak_radius"]**2)))
    H = H + P["top_noise_amp"] * N.fbm2(X, Y, P["top_noise_freq"], 4, seed=seed+21)
    H = H + (3.6*pk) * N.ridged2(X, Y, 0.045, 4, seed=seed+22)
    return H.astype(np.float32)


def _ellipse_field(X, Y, cx, cy, rx, ry, rot_deg):
    a = math.radians(rot_deg); ca, sa = math.cos(a), math.sin(a)
    u = (X-cx)*ca + (Y-cy)*sa
    v = -(X-cx)*sa + (Y-cy)*ca
    k = np.sqrt((u/rx)**2 + (v/ry)**2)
    # scale back to metres so the field behaves like a distance
    return ((k - 1.0) * min(rx, ry)).astype(np.float32)


def channel_axis_at(y, P):
    """Lateral position of the channel centre-line at a given Y."""
    y0, y1 = P["channel_y_mouth"], P["channel_y_inner"]
    tt = np.clip((np.asarray(y, np.float32) - y0) / (y1 - y0), 0.0, 1.0)
    return P["channel_axis_x"] + P["channel_bend"] * np.sin(tt*math.pi)


def channel_field(X, Y, P):
    """Negative inside the entrance channel corridor. Also returns a 0..1 'in channel' weight."""
    y0, y1 = P["channel_y_mouth"], P["channel_y_inner"]
    t = np.clip((Y - y0) / (y1 - y0), 0.0, 1.0)
    axis = P["channel_axis_x"] + P["channel_bend"] * np.sin(t*math.pi)
    # half-width: wide at the mouth, pinched at the throat, flaring into the lagoon
    tt = np.clip((Y - y0) / (P["channel_throat_y"] - y0), 0.0, 1.0)
    hw_a = P["channel_half_w"] + (P["channel_throat_w"] - P["channel_half_w"]) * N.smoothstep(0, 1, tt)
    t2 = np.clip((Y - P["channel_throat_y"]) / (y1 - P["channel_throat_y"] + 1e-6), 0.0, 1.0)
    hw = hw_a + (P["lagoon_radii"][0]*0.55 - P["channel_throat_w"]) * (t2**2.0)
    d_lat = np.abs(X - axis) - hw
    # limit along Y (open at the mouth, blends into the lagoon at the inner end)
    d_front = y0 - Y                       # negative for Y > mouth
    d_back = Y - (y1 + 26.0)
    d = np.maximum(d_lat, np.maximum(d_front, d_back))
    w = np.clip(1.0 - np.clip(d_lat / 26.0 + 1.0, 0.0, 2.0)*0.5, 0.0, 1.0)
    w = w * N.smoothstep(y1 + 14.0, y1 - 22.0, Y)
    return d.astype(np.float32), w.astype(np.float32)


def void_plan(X, Y, P, seed):
    lc = P["lagoon_centre"]; lr = P["lagoon_radii"]
    lag = _ellipse_field(X, Y, lc[0], lc[1], lr[0], lr[1], P["lagoon_rot_deg"])
    lag = lag + P["lagoon_noise_amp"] * N.fbm2(X, Y, 0.028, 4, seed=seed+31)
    ch, w = channel_field(X, Y, P)
    ch = ch + 2.6 * N.fbm2(X, Y, 0.05, 3, seed=seed+32)
    return N.smin(lag, ch, 9.0).astype(np.float32), w


# ----------------------------------------------------------------- 3D detail
def strata(X, Y, Z, P, seed, jitter2d, warp2d=None, amp2d=None, frac2d=None):
    """Layered limestone bedding, returned as a horizontal offset in metres.

    Real bedding is not a stack of identical rings. Three things break it up here:
      * band THICKNESS varies per bed (hashed off the bed index), so the spacing
        reads irregular rather than machined;
      * band HEIGHT is warped by a low-frequency 2D field, so a bed rises and falls
        as it runs around the island instead of forming a perfect contour ring;
      * band AMPLITUDE is modulated by a second 2D field, so some faces are strongly
        bedded and others are smooth - and vertical fractures cut across the beds.
    """
    tx, ty = P["strata_tilt"]
    per = P["strata_period"]
    zz = Z + tx*X + ty*Y + P["strata_jitter"]*jitter2d*per
    if warp2d is not None:
        zz = zz + warp2d                                   # beds undulate in plan
    ph = zz / per
    bed = np.floor(ph)
    # per-bed thickness jitter: a stable hash of the bed index
    hb = N.value3(bed*3.7, np.float32(0.0), np.float32(0.0), seed + 501)
    frac_in = ph - bed
    thick = 0.62 + 0.34*(0.5 + 0.5*hb)                     # where the lip sits in the bed
    a = np.clip(frac_in/np.maximum(thick, 1e-3), 0.0, 1.0)
    b = np.clip((frac_in - thick)/np.maximum(1.0 - thick, 1e-3), 0.0, 1.0)
    band = np.where(frac_in < thick, a**1.55, 1.0 - b**0.62)
    off = P["strata_amp"] * (band - 0.5) * 2.0
    if amp2d is not None:
        off = off * amp2d                                  # bedding strength varies
    if frac2d is not None:
        off = off + frac2d                                 # vertical fractures cut across
    return off.astype(np.float32)


# ----------------------------------------------------------------- main builder
def seal(F, value=8.0):
    """Force the outermost voxel shell to air.

    Marching cubes only closes a surface that is fully enclosed by air. If the
    island reaches the grid boundary the mesh is left open there, and the result
    reads as a clipped-off slab rather than an island.
    """
    F[0, :, :] = value; F[-1, :, :] = value
    F[:, 0, :] = value; F[:, -1, :] = value
    F[:, :, 0] = value; F[:, :, -1] = value
    return F


class IslandField:
    def __init__(self, P=None, seed=SEED, voxel=1.6, verbose=True):
        self.P = dict(_P if P is None else P)
        self.seed = seed
        self.v = float(voxel)
        self.verbose = verbose
        p = self.P
        self.ps = float(p.get("plan_scale", 1.0))
        self.hs = float(p.get("height_scale", 1.0))
        # Grid bounds follow the actual coastline profile (radii + noise headroom),
        # never a nominal width - otherwise marching cubes clips the island and
        # leaves an open boundary face.
        rmax = (max(p["outer_radii"]) + p["outer_noise_amp"]*1.5 + p["macro_warp_amp"]
                + p["meso_amp"] + p["strata_amp"] + p["micro_amp"] + p["rim_round"])
        hw = (rmax + p["grid_pad"]) * self.ps
        hd = (rmax + p["grid_pad"]) * self.ps
        cy = p["outer_centre"][1] * self.ps
        self.x0, self.x1 = -hw, hw
        self.y0, self.y1 = cy - hd, cy + hd
        self.z0 = (p["sea_floor_z"] - 4.0) * self.hs
        self.z1 = (max(p["peak_height"], 60.0) + 16.0) * self.hs
        self.xs = np.arange(self.x0, self.x1 + self.v, self.v, dtype=np.float32)
        self.ys = np.arange(self.y0, self.y1 + self.v, self.v, dtype=np.float32)
        self.zs = np.arange(self.z0, self.z1 + self.v, self.v, dtype=np.float32)

    def log(self, *a):
        if self.verbose: print(*a, flush=True)

    # -------------------------------------------------- cached 2D plan layers
    def plan_layers(self):
        if hasattr(self, "_plan"): return self._plan
        # sample the DESIGN-space field at world/scale, so plan_scale/height_scale
        # act as a clean global affine on the finished island
        X, Y = np.meshgrid(self.xs/self.ps, self.ys/self.ps, indexing="ij")
        p, s = self.P, self.seed
        d_out = outer_plan(X, Y, p, s)
        H = top_height(X, Y, p, s)
        d_void, wch = void_plan(X, Y, p, s)
        jit = N.fbm2(X, Y, 0.021, 3, seed=s+41)
        warp = p["macro_warp_amp"] * N.fbm2(X, Y, p["macro_warp_freq"], 3, seed=s+51)
        # bed undulation in plan (metres of vertical shift applied to the bedding)
        bwarp = p["strata_warp_amp"] * N.fbm2(X, Y, p["strata_warp_freq"], 3, seed=s+52)
        # where bedding is strong vs where the rock is massive and smooth
        bamp = np.clip(0.30 + 1.15*(0.5 + 0.5*N.fbm2(X, Y, 0.017, 3, seed=s+53)), 0.0, 1.45)
        # vertical fractures: narrow grooves, sparse, cutting across the beds
        fr = N.ridged2(X, Y, p["fracture_freq"], 3, seed=s+54)
        frac = -p["fracture_amp"] * np.clip((fr - 0.42)/0.58, 0.0, 1.0)**1.8
        # a second, finer set of vertical runnels
        fr2 = N.ridged2(X, Y, p["fracture_freq"]*2.7, 2, seed=s+55)
        frac = frac - p["fracture_amp"]*0.45 * np.clip((fr2 - 0.55)/0.45, 0.0, 1.0)**1.5
        self._plan = dict(X=X, Y=Y, d_out=d_out, H=H, d_void=d_void, wch=wch,
                          jit=jit, warp=warp, bwarp=bwarp, bamp=bamp, frac=frac)
        return self._plan

    # ------------------------------------------------------------ 3D assembly
    def _slab(self, zi0, zi1, pl):
        """Evaluate F on z-slices [zi0, zi1)."""
        p, s = self.P, self.seed
        X = pl["X"][..., None]; Y = pl["Y"][..., None]
        Z = (self.zs[zi0:zi1]/self.hs)[None, None, :]
        d_out = pl["d_out"][..., None]; H = pl["H"][..., None]
        d_void = pl["d_void"][..., None]; wch = pl["wch"][..., None]
        jit = pl["jit"][..., None]; warp = pl["warp"][..., None]
        bwarp = pl["bwarp"][..., None]; bamp = pl["bamp"][..., None]; frac = pl["frac"][..., None]

        # fluting is strongest on the cliff face and fades toward the plateau, so the
        # skyline stays clean instead of turning into a row of spikes
        flute_fade = N.smoothstep(0.0, 14.0, (H - Z))
        st = strata(X, Y, Z, p, s, jit, warp2d=bwarp, amp2d=bamp, frac2d=frac*flute_fade)
        meso = p["meso_amp"] * N.fbm3(X, Y, Z*1.8, p["meso_freq"], 4, seed=s+61)
        micro = p["micro_amp"] * N.fbm3(X, Y, Z*1.3, p["micro_freq"], 2, seed=s+62)
        detail = st + meso + micro + warp*0.35

        # --- outer solid: inside coastline AND below the cliff top --------------
        f_out = d_out + detail
        # wave-cut notch just above the waterline
        notch = p["undercut_depth"] * np.exp(-((Z - p["undercut_z"])/2.4)**2)
        f_out = f_out + notch
        f_top = Z - (H + warp*0.25 + micro*0.6)
        body = N.smax(f_out, f_top, p["rim_round"])
        body = N.smax(body, np.float32(p["sea_floor_z"]) - Z, 2.0)

        # --- interior void: expands with height -> overhanging bowl -------------
        expand = N.pwl(p["bowl_expand"], Z)
        k_ch = 1.0 - (1.0 - p["channel_expand_k"]) * wch
        f_void = d_void - expand*k_ch + detail*0.85
        F = N.smax(body, -f_void, 3.2)

        # --- rock bridge (the arch) unioned back over the channel ---------------
        F = N.smin(F, self._arch(X, Y, Z, detail), 4.0)
        return F.astype(np.float32)

    def _arch(self, X, Y, Z, detail):
        p = self.P
        # The arch must span the channel it bridges: anchor its centre to the
        # channel axis at arch_y, with arch_apex_x only a small asymmetry offset.
        cx = float(channel_axis_at(p["arch_y"], p)) + p["arch_apex_x"]
        # and its clear span can never be narrower than the opening it covers
        span = max(p["arch_span"], 2.2*p["channel_throat_w"])
        t = (X - cx) / (span*0.5)
        at = np.abs(t)
        # asymmetric: left haunch springs earlier than the right
        at = at * (1.0 + p["arch_haunch_bias"]*np.clip(-t, 0, 1)*0.5
                       - p["arch_haunch_bias"]*np.clip(t, 0, 1)*0.22)
        u = np.clip(1.0 - at**2.35, 0.0, 1.0)
        z_under = p["arch_clear_height"] * u**0.60
        # roof: thin crown at the apex, thick at the haunches
        z_top = p["arch_roof_apex"] + (p["arch_roof_haunch"] - p["arch_roof_apex"]) * np.clip(at, 0, 1)**1.4
        dy = np.abs(Y - p["arch_y"]) - p["arch_half_depth"]
        # LATERAL LIMIT. Without it the bridge is an infinite slab across the whole
        # grid at the arch's Y band - it reads as a flat-topped mesa and swamps the
        # silhouette. The bridge runs from pier to pier plus an anchoring overlap.
        lateral = np.abs(X - cx) - (span*0.5 + p["arch_anchor"])
        f = N.smax(N.smax(dy, lateral, 7.0),
                   N.smax(z_under - Z, Z - z_top, 4.0), 3.0)
        # taper the bridge's front and back faces, and rough it up like the rest
        return (f + detail*0.55).astype(np.float32)

    # ------------------------------------------------------------------ build
    def build_clipped(self, waterline=0.0, slab=24):
        """Field with everything below the waterline removed - what a camera sees."""
        pl = self.plan_layers()
        nx, ny, nz = len(self.xs), len(self.ys), len(self.zs)
        F = np.empty((nx, ny, nz), np.float32)
        for z in range(0, nz, slab):
            zi1 = min(z+slab, nz)
            f = self._slab(z, zi1, pl)
            F[:, :, z:zi1] = np.maximum(f, (waterline - self.zs[z:zi1])[None, None, :])
        seal(F)
        return F

    def build(self, slab=24):
        pl = self.plan_layers()
        nx, ny, nz = len(self.xs), len(self.ys), len(self.zs)
        self.log(f"  grid {nx} x {ny} x {nz} = {nx*ny*nz/1e6:.1f} M voxels @ {self.v} m")
        F = np.empty((nx, ny, nz), np.float32)
        t0 = time.time()
        for z in range(0, nz, slab):
            F[:, :, z:min(z+slab, nz)] = self._slab(z, min(z+slab, nz), pl)
        seal(F)
        self.log(f"  field built in {time.time()-t0:.1f}s")
        return F

    def mesh(self, F=None, level=0.0):
        from skimage import measure
        if F is None: F = self.build()
        t0 = time.time()
        verts, faces, normals, _ = measure.marching_cubes(
            F, level=level, spacing=(self.v, self.v, self.v), allow_degenerate=False)
        verts = verts.astype(np.float32)
        verts[:, 0] += self.x0; verts[:, 1] += self.y0; verts[:, 2] += self.z0
        # skimage's marching_cubes already winds faces so the normal points toward
        # DECREASING values, i.e. out of the solid for our F<0 = rock convention.
        # Verified by signed volume: flipping here made it negative (inward).
        self.log(f"  marching cubes: {len(verts)} verts, {len(faces)} tris in {time.time()-t0:.1f}s")
        return verts, faces.astype(np.int32)

    # ------------------------------------------------------------ vertex masks
    def to_design(self, verts):
        """World vertices -> design space, for evaluating the analytic masks."""
        v = verts.copy()
        v[:, 0] /= self.ps; v[:, 1] /= self.ps; v[:, 2] /= self.hs
        return v

    def vertex_masks(self, verts):
        """R = geological / alt-rock blend, G = moss & vegetation, B = wetness,
           A = sand / sediment accumulation.  Evaluated analytically per vertex."""
        p, s = self.P, self.seed
        v = self.to_design(verts)
        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        jit = N.fbm2(x, y, 0.021, 3, seed=s+41)
        bw = p["strata_warp_amp"] * N.fbm2(x, y, p["strata_warp_freq"], 3, seed=s+52)
        ba = np.clip(0.30 + 1.15*(0.5 + 0.5*N.fbm2(x, y, 0.017, 3, seed=s+53)), 0.0, 1.45)
        st = strata(x, y, z, p, s, jit, warp2d=bw, amp2d=ba)
        # R: which limestone bed (banding) + large scale colour variation
        R = np.clip(0.5 + st/(2*p["strata_amp"]+1e-6)*0.5
                    + 0.30*N.fbm2(x, y, 0.010, 3, seed=s+71), 0, 1)
        # B: wetness - strongest at the waterline, fades up; plus permanent shade in the cave
        wet = np.exp(-np.clip(z - 0.4, 0, None)/3.2) * N.smoothstep(-14.0, -1.0, z)
        wet = np.maximum(wet, np.exp(-np.clip(z, 0, None)/1.2))
        cave = N.smoothstep(-40.0, -84.0, y) * N.smoothstep(30.0, 8.0, z)
        B = np.clip(wet + 0.35*cave + 0.10*N.fbm2(x, y, 0.08, 2, seed=s+72), 0, 1)
        # A: sediment / sand - low, flat, near the beach and lagoon floor
        bx, by = p["beach_centre"]
        dbeach = np.sqrt((x-bx)**2 + (y-by)**2)
        A = np.clip(N.smoothstep(9.0, 1.0, z) * N.smoothstep(70.0, 24.0, dbeach)
                    + 0.25*N.smoothstep(2.5, -3.0, z), 0, 1)
        return R, None, B, A     # G is filled in by the caller (needs normals)

    def vertex_moss(self, verts, normals):
        """G channel: moss / plant hold. Needs surface normals -> flatness & up-facing."""
        p, s = self.P, self.seed
        v = self.to_design(verts)
        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        up = np.clip(normals[:, 2], -1, 1)
        flat = np.clip((up - 0.10)/0.80, 0, 1)
        high = N.smoothstep(1.5, 12.0, z)                 # nothing in the wash zone
        patch = 0.5 + 0.5*N.fbm3(x, y, z*0.6, 0.045, 4, seed=s+81)
        ledge = np.clip(0.35 + 0.65*flat, 0, 1)
        return np.clip(high * ledge * (0.45 + 0.85*patch) , 0, 1).astype(np.float32)
