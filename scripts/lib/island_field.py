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
    # ...and one piecewise-constant term, so the outline STEPS. Catmull-Rom plus two
    # smooth noises can only ever give a rounded blob; the reference outline is
    # crenulated with square inlets and stacks.
    R = R + P["coast_block_amp"] * N.blocky2(X, Y, P["coast_block_cell"], seed+13, warp=0.35)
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
    # The rear high ground is a craggy limestone spine in the references, not a
    # smooth cone: give it its own ridged relief at a readable scale.
    H = H + (3.5*pk) * N.ridged2(X, Y, 0.062, 4, seed=seed+22)
    H = H + (3.0*pk) * N.ridged2(X, Y, 0.15, 3, seed=seed+23)
    return H.astype(np.float32)


def _ellipse_field(X, Y, cx, cy, rx, ry, rot_deg):
    a = math.radians(rot_deg); ca, sa = math.cos(a), math.sin(a)
    u = (X-cx)*ca + (Y-cy)*sa
    v = -(X-cx)*sa + (Y-cy)*ca
    k = np.sqrt((u/rx)**2 + (v/ry)**2)
    # scale back to metres so the field behaves like a distance
    return ((k - 1.0) * min(rx, ry)).astype(np.float32)


def capsule_plan(X, Y, a, b, r, want_t=False):
    """Signed distance in plan to a thick line segment: a rock spur or buttress.

    `want_t` also returns the 0..1 position along the segment, which the spur
    builder uses to taper height and width from root to tip - a buttress that
    keeps full height all the way out reads as a freestanding tower, not as part
    of the wall it springs from.
    """
    ax, ay = a; bx, by = b
    pax = X - ax; pay = Y - ay
    bax = bx - ax; bay = by - ay
    denom = bax*bax + bay*bay + 1e-9
    t = np.clip((pax*bax + pay*bay)/denom, 0.0, 1.0)
    dx = pax - t*bax; dy = pay - t*bay
    d = (np.sqrt(dx*dx + dy*dy) - r).astype(np.float32)
    return (d, t.astype(np.float32)) if want_t else d


def prism_plan(X, Y, a, b, r, seed, Z=None, faces=7, twist=0.0, want_t=False):
    """Plan SDF of a FACETED rock prism around a segment.

    A capsule presents the same round profile from every direction and from every
    height, which is exactly why a spur built from one reads as a stack of tyres.
    Limestone does not weather to a cylinder - it breaks on joint planes and stands
    as a blocky prism with a handful of flat faces meeting at arrises. Taking the
    max of several half-planes at irregular angles and radii gives that, and a
    slight smax keeps the arrises from going razor sharp.

    Passing Z with a non-zero `twist` rotates the facet set as it rises, so the
    prism presents different flats at different heights instead of extruding one
    section the whole way up.
    """
    ax, ay = a; bx, by = b
    pax = X - ax; pay = Y - ay
    bax = bx - ax; bay = by - ay
    denom = bax*bax + bay*bay + 1e-9
    t = np.clip((pax*bax + pay*bay)/denom, 0.0, 1.0)
    dx = (pax - t*bax).astype(np.float32)
    dy = (pay - t*bay).astype(np.float32)
    rng = np.random.default_rng(seed)
    ang = np.sort(rng.uniform(0.0, 2.0*math.pi, faces)).astype(np.float32)
    rad = (r * (0.80 + 0.38*rng.random(faces))).astype(np.float32)
    d = None
    for th, rr in zip(ang, rad):
        a_ = th if (Z is None or twist == 0.0) else th + twist*Z
        h = (np.cos(a_)*dx + np.sin(a_)*dy - rr).astype(np.float32)
        d = h if d is None else N.smax(d, h, r*0.15)
    return (d, t.astype(np.float32)) if want_t else d


def channel_axis_at(y, P):
    """Lateral position of the channel centre-line at a given Y."""
    y0, y1 = P["channel_y_mouth"], P["channel_y_inner"]
    tt = np.clip((np.asarray(y, np.float32) - y0) / (y1 - y0), 0.0, 1.0)
    xm = float(P.get("channel_mouth_x", P["channel_axis_x"]))
    xi = float(P.get("channel_inner_x", P["channel_axis_x"]))
    return xm + (xi-xm)*tt + P["channel_bend"] * np.sin(tt*math.pi)


def channel_field(X, Y, P):
    """Negative inside the entrance channel corridor. Also returns a 0..1 'in channel' weight."""
    y0, y1 = P["channel_y_mouth"], P["channel_y_inner"]
    t = np.clip((Y - y0) / (y1 - y0), 0.0, 1.0)
    xm = float(P.get("channel_mouth_x", P["channel_axis_x"]))
    xi = float(P.get("channel_inner_x", P["channel_axis_x"]))
    axis = xm + (xi-xm)*t + P["channel_bend"] * np.sin(t*math.pi)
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


def lagoon_plan(X, Y, P, seed):
    """The water body in plan: main lagoon smoothly merged with the rear alcove."""
    lc = P["lagoon_centre"]; lr = P["lagoon_radii"]
    lag = _ellipse_field(X, Y, lc[0], lc[1], lr[0], lr[1], P["lagoon_rot_deg"])
    lag = lag + P["lagoon_noise_amp"] * N.fbm2(X, Y, 0.028, 4, seed=seed+31)
    ac = P["alcove_centre"]; ar = P["alcove_radii"]
    alc = _ellipse_field(X, Y, ac[0], ac[1], ar[0], ar[1], P["alcove_rot_deg"])
    alc = alc + P["lagoon_noise_amp"]*0.7 * N.fbm2(X, Y, 0.036, 4, seed=seed+33)
    out = N.smin(lag, alc, P["alcove_blend"])

    # Optional camera-specific extension.  The shared island omits this key, so
    # T1/T2/T4 retain their solved lagoon.  A caller that supplies the lobe gets a
    # deterministic smooth union that is consumed identically by the island void
    # and seabed height/mask fields.
    lobe = P.get("lagoon_left_lobe")
    if lobe:
        lobes = lobe.get("lobes", (lobe,))
        for li, part in enumerate(lobes):
            cx, cy = part["c"]; rx, ry = part["r"]
            lf = _ellipse_field(X, Y, cx, cy, rx, ry, part.get("rot", 0.0))
            amp = float(part.get("noise_amp", 0.0))
            if amp:
                lf = lf + amp * N.fbm2(
                    X, Y, float(part.get("noise_freq", 0.032)), 4,
                    seed=seed+35+li*2)
            out = N.smin(
                out, lf, float(part.get("blend", lobe.get("blend", P["alcove_blend"]))))
    return out.astype(np.float32)


def beach_gate(X, Y, P):
    """Rear-right crescent shared by beach geometry and every dry-sand mask."""
    bx, by = P["beach_centre"]
    rx = float(P["beach_reach"])
    # Most views use a circular local gate.  The broad aerial lagoon needs a
    # longer gate along Y so sand follows the inner wall as a crescent instead of
    # collapsing into one round patch at the ellipse's right-most point.
    ry = float(P.get("beach_reach_y", rx))
    dbeach = np.sqrt(((X-bx)/max(rx, 1e-3))**2
                     + ((Y-by)/max(ry, 1e-3))**2)
    return N.smoothstep(1.0, 0.30, dbeach)


def void_plan(X, Y, P, seed):
    lag = lagoon_plan(X, Y, P, seed)
    ch, w = channel_field(X, Y, P)
    ch = ch + 2.6 * N.fbm2(X, Y, 0.05, 3, seed=seed+32)
    return N.smin(lag, ch, 9.0).astype(np.float32), w


# ----------------------------------------------------------------- 3D detail
def _bed_hash(b, seed, mul):
    """Stable per-bed random value in 0..1 from the bed index."""
    return 0.5 + 0.5*N.value3(b*mul, np.float32(0.0), np.float32(0.0), seed)


def bed_resistance(b, P, seed):
    """How far bed `b` stands proud of the mean face. 0 = soft recess, ~1.4 = massive.

    Two scales: a per-bed value, plus a slow index hash that promotes roughly one
    bed in four to a MASTER bed. Sea cliffs read as a few strong bands with finer
    beds between them, not as evenly weighted stripes.
    """
    r = _bed_hash(b, seed + 501, 3.7)
    # Pick ONE master bed per group. Hashing floor(b * every) directly - which is
    # what this did - hands the same boost to every bed in the group, so instead of
    # a ledge every seven beds you get a seven-bed block standing proud and the
    # wall bulges smoothly rather than stepping. Select a single index inside the
    # group and give only that bed the relief.
    n = 1.0 / max(P["strata_master_every"], 1e-6)          # beds per group
    grp = np.floor(b / n)
    sel = np.floor(_bed_hash(grp, seed + 504, 7.1) * n)    # which bed carries it
    hit = (np.abs((b - grp*n) - sel) < 0.5).astype(np.float32)
    stg = np.clip((_bed_hash(grp, seed + 502, 5.3) - 0.30)/0.70, 0.0, 1.0)**1.15
    master = hit * stg
    # Ordinary beds sit nearly flush with each other and only the master courses
    # stand proud. Spreading the relief evenly across every bed is what produced a
    # uniform "wood grain" face; real bedding is mostly flat rock punctuated by a
    # few resistant ledges.
    return (0.60 + 0.30*r + P["strata_master_gain"]*master).astype(np.float32)


def strata(X, Y, Z, P, seed, jitter2d, warp2d=None, amp2d=None, frac2d=None, out=None):
    """Layered limestone bedding, returned as a horizontal offset in metres.

    Sea-cliff bedding reads as a stack of BLOCKS, not a ripple. Each bed holds its
    own protrusion across most of its thickness and steps to the next over a short
    shoulder; the step is what throws the dark contact line that makes the banding
    legible from a kilometre away. Four things keep it from looking machined:

      * per-bed RESISTANCE, with master beds every few courses (bed_resistance);
      * per-bed SHOULDER WIDTH, so contacts are not evenly spaced;
      * each bed leans OUT toward its top, so the contact undercuts and catches
        shadow instead of reading as a painted stripe;
      * bed height is warped in plan and bedding strength modulated by 2D fields,
        so a bed rises and falls as it runs around the island rather than forming
        a perfect contour ring. Vertical fractures cut across the whole stack.
    """
    tx, ty = P["strata_tilt"]
    per = P["strata_period"]
    zz = Z + tx*X + ty*Y + P["strata_jitter"]*jitter2d*per
    if warp2d is not None:
        zz = zz + warp2d                                   # beds undulate in plan
    # Beds JOG where a major joint crosses them. Without this every contact runs
    # unbroken around the whole bowl as a smooth arc, which is the single thing
    # that most gives away a procedural cliff - real bedding is offset panel to
    # panel. The shader gets the same term through vertex_bed_phase, so the colour
    # bands step in exactly the same places the geometry does.
    zz = zz + P["bed_jog"]*per*N.blocky2(X, Y, P["bed_jog_cell"], seed + 58, warp=0.40)
    # ...and each panel dips its own way, so courses meet the joint at an angle
    # instead of running parallel across the whole wall like contour lines.
    zz = zz + N.panel_tilt(X, Y, P["bed_tilt_cell"], seed + 62, P["bed_tilt_amp"])
    ph = zz / per
    # Real bedding is not a constant thickness. A smooth non-linear remap of the
    # phase compresses some courses and stretches others; with two incommensurate
    # periods the pattern never visibly repeats. The shader applies the SAME remap
    # (see 07_materials._bed_phase_remap) so colour and geometry stay registered.
    ph = (ph + P["bed_wobble_a"]*np.sin(ph*(2*math.pi/P["bed_wobble_k1"]))
             + P["bed_wobble_b"]*np.sin(ph*(2*math.pi/P["bed_wobble_k2"]) + 1.1))
    bed = np.floor(ph)
    frac = (ph - bed).astype(np.float32)

    r0 = bed_resistance(bed, P, seed)
    r1 = bed_resistance(bed + 1.0, P, seed)
    # Shoulder width, in beds. This is a RESOLUTION decision, not an art one: a step
    # narrower than about two voxels is not sampled, it is aliased, and marching
    # cubes turns it into a smooth wobble whose phase drifts with the grid. That is
    # what made the wall read as melted wax. Keep the shoulder at or above two
    # voxels and let the shader's laminae and normal map carry everything finer.
    sw = P["strata_shoulder_lo"] + P["strata_shoulder_hi"]*_bed_hash(bed, seed + 503, 11.9)
    t = N.smoothstep(1.0 - sw, 1.0, frac)
    prof = r0*(1.0 - t) + r1*t
    # lean each bed out toward its top -> undercut contact
    prof = prof + P["strata_lean"]*r0*(frac - 0.5)*(1.0 - t)
    # A thin recessed parting on the contact. ONE per contact: cutting a groove at
    # both the top and the bottom of every bed recesses each bed at both ends and
    # leaves it standing proud in the middle, which is what turned the face into a
    # stack of rounded pillows instead of flat-faced ledges.
    pw = P["strata_parting_w"]
    prof = prof - P["strata_parting"]*np.exp(-(frac/pw)**2)
    # Break each bed's EDGE into blocks. Up to here every bed protrudes by exactly
    # the same amount all the way round the cliff, so its outline is a smooth curve
    # and the face reads as draped cloth. Real bedding fails in slabs: the edge
    # steps in and out every few metres where blocks have dropped out. Offsetting
    # the cell lookup by the bed index gives every bed its own independent pattern
    # of breakage rather than one column of chips running up the wall.
    prof = prof + P["bed_chip"]*N.blocky2(X + 137.0*bed + 9.0*jitter2d,
                                          Y - 91.0*bed - 7.0*jitter2d,
                                          P["bed_chip_cell"], seed + 61)

    if out is not None:
        # The colour mask wants the raw profile and the contact lines, not the
        # displacement: the displacement has been scaled by strata_amp and by the
        # bedding-strength field, so its range moves whenever the geometry is tuned
        # and any fixed colour ramp built on it drifts out of alignment.
        out["prof"] = prof.astype(np.float32)
        out["contact"] = np.exp(-(np.minimum(frac, 1.0 - frac)/0.075)**2).astype(np.float32)

    off = P["strata_amp"] * (prof - 0.68) * 2.0

    # Fine laminae. Real limestone is bedded at two scales at once: massive units a
    # few metres thick, each ruled by thin partings. Without the second octave the
    # face reads as a stack of pillows, which is what a single 4.6 m period gives.
    n2 = float(P["strata_fine_div"])
    ph2 = ph*n2
    b2 = np.floor(ph2)
    f2 = (ph2 - b2).astype(np.float32)
    r2a = _bed_hash(b2, seed + 611, 2.9)
    r2b = _bed_hash(b2 + 1.0, seed + 611, 2.9)
    t2 = N.smoothstep(0.80, 1.0, f2)
    prof2 = r2a*(1.0 - t2) + r2b*t2
    off = off + P["strata_fine_amp"] * (prof2 - 0.5) * 2.0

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
        bwarp = (p["strata_warp_amp"] * N.fbm2(X, Y, p["strata_warp_freq"], 3, seed=s+52)
                 + p["strata_warp_amp2"] * N.fbm2(X, Y, p["strata_warp_freq2"], 3, seed=s+57))
        # where bedding is strong vs where the rock is massive and smooth
        bamp = np.clip(0.30 + 1.15*(0.5 + 0.5*N.fbm2(X, Y, 0.017, 3, seed=s+53)), 0.0, 1.45)
        # ...and it changes abruptly at the same joints, so one panel of the wall
        # is strongly ledged and the panel beside it is nearly massive.
        bamp = np.clip(bamp * (1.0 + 0.45*N.blocky2(X, Y, p["bed_jog_cell"]*1.7,
                                                    s + 59, warp=0.35)), 0.0, 1.7)
        # vertical fractures: narrow grooves, sparse, cutting across the beds.
        # NOTE the Z-warped version lives in _slab: there is no Z in scope here, and
        # a plan field broadcast up the wall makes every joint a dead-straight prism
        # from cliff-top to waterline.
        fr = N.ridged2(X, Y, p["fracture_freq"], 3, seed=s+54)
        frac = -p["fracture_amp"] * np.clip((fr - 0.42)/0.58, 0.0, 1.0)**1.8
        fr2 = N.ridged2(X, Y, p["fracture_freq"]*2.7, 2, seed=s+55)
        frac = frac - p["fracture_amp"]*0.45 * np.clip((fr2 - 0.55)/0.45, 0.0, 1.0)**1.5
        # Which way the interior wall leans. The references disagree about the bowl
        # only because they look at different sides of it: REF_03 and the top-left of
        # REF_04 show the rear arc overhanging, while REF_04's forest edge and REF_06
        # show the rest of the rim as a steep bank running down to the water. One
        # angular blend gives both, and nothing has to be faked per camera.
        lcx, lcy = p["lagoon_centre"]
        ang = np.degrees(np.arctan2(Y - lcy, X - lcx))
        dang = np.abs((ang - p["bowl_overhang_dir_deg"] + 180.0) % 360.0 - 180.0)
        hw = p["bowl_overhang_width_deg"]*0.5
        in_arc = N.smoothstep(hw + 20.0, hw - 20.0, dang)
        bowl_k = p["bowl_bank_k"] + (p["bowl_overhang_k"] - p["bowl_bank_k"])*in_arc
        # Vertical runnels down the interior wall. Bedding alone turns the bowl into
        # a stack of contour benches; the references read as fluted, near-vertical
        # rock, so the inside gets its own erosion field.
        vf = N.ridged2(X, Y, p["void_flute_freq"], 3, seed=s+56)
        vflute = -p["void_flute_amp"] * np.clip((vf - 0.30)/0.70, 0.0, 1.0)**1.5
        self._plan = dict(X=X, Y=Y, d_out=d_out, H=H, d_void=d_void, wch=wch,
                          jit=jit, warp=warp, bwarp=bwarp, bamp=bamp, frac=frac,
                          bowl_k=bowl_k.astype(np.float32),
                          in_arc=in_arc.astype(np.float32),
                          vflute=vflute.astype(np.float32))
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
        bowl_k = pl["bowl_k"][..., None]; vflute = pl["vflute"][..., None]

        # fluting is strongest on the cliff face and fades toward the plateau, so the
        # skyline stays clean instead of turning into a row of spikes
        flute_fade = N.smoothstep(0.0, 14.0, (H - Z))
        # Bedding WITHOUT the vertical fractures. The sea face wants both; the
        # interior wall wants bedding almost alone, or the fractures cut it into
        # vertical columns and the horizontal ruling the references are built from
        # disappears.
        # Re-cut the vertical joints here, warped in Z, and use them instead of the
        # plan-layer copy. Broadcast from plan they are perfect prisms running the
        # full height of the wall; a real joint wanders as it climbs.
        jwa = 2.2*N.fbm3(X, Y, Z*0.55, 0.035, 2, seed=s+63)
        jwb = 2.2*N.fbm3(X, Y, Z*0.55, 0.035, 2, seed=s+64)
        frz = N.ridged2(X + jwa, Y + jwb, p["fracture_freq"], 3, seed=s+54)
        frac3 = -p["fracture_amp"] * np.clip((frz - 0.42)/0.58, 0.0, 1.0)**1.8
        frz2 = N.ridged2(X + jwa*0.6, Y + jwb*0.6, p["fracture_freq"]*2.7, 2, seed=s+55)
        frac3 = frac3 - p["fracture_amp"]*0.45 * np.clip((frz2 - 0.55)/0.45, 0.0, 1.0)**1.5
        st_bed = strata(X, Y, Z, p, s, jit, warp2d=bwarp, amp2d=bamp)
        st = st_bed*p["outer_strata_k"] + frac3*flute_fade
        meso = p["meso_amp"] * N.fbm3(X, Y, Z*1.8, p["meso_freq"], 4, seed=s+61)
        micro = p["micro_amp"] * N.fbm3(X, Y, Z*1.3, p["micro_freq"], 2, seed=s+62)
        # Block-scale relief. The only term between the 2 m bedding and the 0.22 m
        # micro roughness was nothing at all, so the face rendered as a smooth fluted
        # cylinder where the references are stacked blocks that each step in or out
        # and cast their own shadow. Blocks wider than tall, warped so the seams are
        # not on a world-axis grid, and 0.8 m is 1.8 voxels so it survives marching
        # cubes. Added only to `detail` - micro_amp is consumed at four sites and a
        # discontinuous field in the others would terrace the plateau.
        blocks = p["block_amp"] * N.blocky3(X, Y, Z, p["block_cell_xy"],
                                            p["block_cell_z"], s + 71, warp=0.35)
        detail = st + meso + micro + blocks + warp*0.35

        # --- outer solid: inside coastline AND below the cliff top --------------
        f_out = d_out + detail
        # wave-cut notch just above the waterline
        notch = p["undercut_depth"] * np.exp(-((Z - p["undercut_z"])/2.4)**2)
        f_out = f_out + notch
        f_top = Z - (H + warp*0.25 + micro*0.6)
        body = N.smax(f_out, f_top, p["rim_round"])
        body = N.smax(body, np.float32(p["sea_floor_z"]) - Z, 2.0)

        # --- interior void ------------------------------------------------------
        # Signed by the plan sector: negative where the wall overhangs, positive
        # where it opens out into a vegetated bank. See params.bowl_expand.
        expand = N.pwl(p["bowl_expand"], Z) * bowl_k
        k_ch = 1.0 - (1.0 - p["channel_expand_k"]) * wch
        # Interior rock is fluted rather than benched: weak bedding, strong runnels.
        void_detail = (st_bed*p["void_strata_k"] + meso*0.55 + micro
                       + vflute*N.smoothstep(-2.0, 6.0, Z))
        f_void = d_void - expand*k_ch + void_detail*0.85
        F = N.smax(body, -f_void, 3.2)

        # --- rock bridge (the arch) unioned back over the channel ---------------
        # The shared hero views need the bridge, but the isolated whole-island
        # reference reads as a continuous sea-cut cleft from the outer coast into
        # the lagoon. Let that camera variant omit the bridge instead of hiding
        # the passage beneath an opaque roof.
        if not p.get("disable_arch", False):
            F = N.smin(F, self._arch(X, Y, Z, detail), 4.0)

        # --- buttresses projecting into the cove --------------------------------
        # REF_03 is framed by two dark masses of rock much nearer the camera than
        # the sunlit wall behind them. A smooth elliptical basin cannot produce
        # that: the near walls are always the same distance as the far ones. These
        # spurs are what the reference is actually looking between, and REF_04
        # shows the same rock projecting into the cove at its upper left.
        for si, sp in enumerate(p.get("spurs", ())):
            sseed = s + 900 + 37*si
            ds, ts = prism_plan(X, Y, sp["a"], sp["b"], sp["r"], sseed, Z=Z,
                                faces=int(p["spur_faces"]),
                                twist=float(p["spur_twist"]), want_t=True)
            hh = sp["h"]*(1.0 - ts) + sp.get("h_tip", sp["h"]*0.55)*ts
            # A rounded dome top makes the spur a thumb. Break the crest with the
            # same ridged field the cliffs use so it ends in a jagged arete.
            top = hh + micro*1.4 + warp*0.20 + p["spur_crest_amp"]*(vflute/max(p["void_flute_amp"], 1e-6))
            # The spurs are part of the same rock mass as the wall behind them, so
            # they carry the same bedding and the same vertical solution flutes.
            # Without this they read as a different material dropped into the shot.
            sdet = (detail*0.75 + st_bed*p["spur_strata_k"]
                    + vflute*p["spur_flute_k"]*N.smoothstep(-2.0, 8.0, Z))
            fs = N.smax(ds + sdet, Z - top, 2.0)
            fs = N.smax(fs, np.float32(p["sea_floor_z"]) - Z, 2.0)
            F = N.smin(F, fs, 3.0)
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
        bw = (p["strata_warp_amp"] * N.fbm2(x, y, p["strata_warp_freq"], 3, seed=s+52)
              + p["strata_warp_amp2"] * N.fbm2(x, y, p["strata_warp_freq2"], 3, seed=s+57))
        ba = np.clip(0.30 + 1.15*(0.5 + 0.5*N.fbm2(x, y, 0.017, 3, seed=s+53)), 0.0, 1.45)
        # amp2d deliberately omitted: the bedding-strength field belongs to the
        # GEOMETRY, but if it also modulates the colour mask then a weakly-bedded
        # face loses its banding twice over.
        info = {}
        strata(x, y, z, p, s, jit, warp2d=bw, out=info)
        # R is the bed's own resistance, mapped over its known range, DARKENED to a
        # thin hard line on every bed contact. Those partings are what make a
        # limestone sea cliff legible - they survive full sunlight, where relief
        # alone washes out - and they are the feature the reference wall is built
        # from.
        R = np.clip((info["prof"] - 0.30)/0.95
                    + 0.07*N.fbm2(x, y, 0.010, 3, seed=s+71), 0, 1)
        R = np.clip(R*(1.0 - 0.92*info["contact"]), 0, 1)
        # B: wetness - strongest at the waterline, fades up; plus permanent shade in the cave
        wet = np.exp(-np.clip(z - 0.4, 0, None)/3.2) * N.smoothstep(-14.0, -1.0, z)
        wet = np.maximum(wet, np.exp(-np.clip(z, 0, None)/1.2))
        # Only the actual passage is permanently damp. The old reversed Y ramp
        # reached 1 on the entire seaward facade, falsely painting the exterior
        # towers as cave-wet dark rock.
        cave_start = (p["channel_y_mouth"] + 4.0 if p.get("disable_arch", False)
                      else p["arch_y"] - 2.0)
        cave_in = N.smoothstep(cave_start, cave_start + 10.0, y)
        cave_out = N.smoothstep(p["channel_y_inner"] + 4.0,
                                p["channel_y_inner"] - 10.0, y)
        cave = cave_in * cave_out * N.smoothstep(30.0, 8.0, z)
        # The cove buttresses stand in permanent shade at the water's edge: damp,
        # mossy, dark grey-green. In REF_03 they read almost black against the
        # sunlit wall behind, and no sun angle produces that on clean limestone -
        # they are a different, wetter rock, so they are masked as one.
        sw = self.spur_weight(verts)
        B = np.clip(wet + 0.35*cave + 0.10*N.fbm2(x, y, 0.08, 2, seed=s+72)
                    + 1.00*sw, 0, 1)
        # A: sediment / sand - low, flat, near the beach and lagoon floor
        bx, by = p["beach_centre"]
        dbeach = np.sqrt((x-bx)**2 + (y-by)**2)
        sand_gate = beach_gate(x, y, p)
        A = np.clip(N.smoothstep(9.0, 1.0, z) * sand_gate
                    + 0.25*N.smoothstep(2.5, -3.0, z), 0, 1)
        # No sand on the buttresses - they are wet mossy rock standing in the water,
        # and letting the sediment mask onto them washed them back to pale limestone.
        # The lagoon FLOOR is sand, not wet rock. Measured on REF_04 the reference's
        # water reads RGB 54/121/129 - bright turquoise - because you are looking
        # through a few metres of clear water at a pale sand bottom. Rendering that
        # floor as dark wet limestone gave 10/81/100, a navy pool, and no amount of
        # tinting the water fixes a dark bottom.
        lagf = lagoon_plan(x, y, p, s)
        inlag = N.smoothstep(6.0, -12.0, lagf)
        sub = N.smoothstep(1.0, -4.0, z)
        A = np.clip(np.maximum(A, 0.95*inlag*sub), 0, 1)
        # ...and a strand ABOVE the waterline all round the lagoon's inner shore.
        # The reference's beach is a crescent wrapping the pool, not the single
        # radial wedge one beach_centre produces; sand covers 6.0% of its frame
        # against the render's 3.3%.
        strand = (N.smoothstep(9.0, -14.0, lagf)
                  * N.smoothstep(3.4, -0.4, z) * sand_gate)
        A = np.clip(np.maximum(A, 0.90*strand), 0, 1)
        A = A * (1.0 - 0.95*sw)
        # ...and sand does not read as wet rock, so pull the wetness back where the
        # sediment has taken over.
        B = np.clip(B*(1.0 - 0.75*inlag*sub), 0, 1)
        return R, None, B, A     # G is filled in by the caller (needs normals)

    def vertex_cavity(self, F, verts, normals, radii=(1.0, 2.2, 4.0, 7.0)):
        """Analytic ambient occlusion, sampled straight out of the field.

        A Cycles AO node gives the same result but costs ~25x the render time on
        this geometry, and the answer never changes - the island is static. Walking
        a few metres along each vertex normal and reading the signed distance tells
        us directly how open that direction is: in clear air F(v + n*r) ~ r, inside
        a recess it is much smaller. That is exactly the term that makes ledges,
        flutes and bed contacts read as carved rather than painted.

        1 = fully open, 0 = deep in a crevice.
        """
        from scipy.ndimage import map_coordinates
        acc = np.zeros(len(verts), np.float32); wsum = 0.0
        for r in radii:
            p = verts + normals*float(r)
            idx = np.stack([(p[:, 0]-self.x0)/self.v,
                            (p[:, 1]-self.y0)/self.v,
                            (p[:, 2]-self.z0)/self.v])
            val = map_coordinates(F, idx, order=1, mode='nearest')
            w = 1.0/float(r)
            acc += w*np.clip(val/(0.85*float(r)), 0.0, 1.0)
            wsum += w
        return np.clip(acc/wsum, 0.0, 1.0).astype(np.float32)

    def vertex_sun(self, F, verts, normals, elev=None, azim=None,
                   steps=(1.2, 2.4, 4.0, 6.5, 10.0, 15.0, 22.0, 32.0, 46.0, 64.0)):
        """Soft sun visibility, marched through the field. 1 = open sky, 0 = shadowed.

        Cycles already casts these shadows, so this is not for lighting - it is the
        handle for the PAINTED pass. The reference is bimodal: about half its rock is
        dark framing cliff and the other half a flat ivory plateau, with very little
        between. A physically-lit concave bowl can never do that, because it fills
        the gap with its own gradient. Knowing per-vertex which side of the divide a
        surface is on lets the shader push the two apart deliberately.

        The min-of-(distance / t) form is the standard soft-shadow trick: a ray that
        passes close to the terrain without hitting it returns a partial value, so
        the edge carries a penumbra instead of stair-stepping between vertices.
        """
        from scipy.ndimage import map_coordinates
        p = self.P
        elev = p["sun_elev"] if elev is None else elev
        azim = p["sun_azim"] if azim is None else azim
        rx = math.radians(90.0 - float(elev)); rz = math.radians(float(azim))
        # Blender aims a sun along -Z and rotates by Euler XYZ (rx, 0, rz), so the
        # light TRAVELS along (-sin rz sin rx, cos rz sin rx, -cos rx). The direction
        # TO the sun is its negation.
        d = np.array([math.sin(rz)*math.sin(rx),
                      -math.cos(rz)*math.sin(rx),
                      math.cos(rx)], np.float32)
        d /= np.linalg.norm(d)
        # step off the surface first, or every vertex shadows itself
        o = verts + normals*0.7 + d[None, :]*0.7
        vis = np.ones(len(verts), np.float32)
        for t in steps:
            q = o + d[None, :]*float(t)
            idx = np.stack([(q[:, 0]-self.x0)/self.v,
                            (q[:, 1]-self.y0)/self.v,
                            (q[:, 2]-self.z0)/self.v])
            val = map_coordinates(F, idx, order=1, mode='nearest')
            vis = np.minimum(vis, np.clip(val/(0.26*float(t)), 0.0, 1.0))
        # a face turned away from the sun is dark however open the sky above it is
        lam = np.clip(normals @ d, 0.0, 1.0)
        base = np.clip(vis*(0.15 + 0.85*N.smoothstep(0.0, 0.35, lam)), 0, 1)

        # A facade-local painted key restores the bright vertical planes that T2
        # and T3 show on the sea-facing towers. It is directional rather than a
        # flat floor, so joints remain deep and the cove/T4 bowl are untouched.
        v = self.to_design(verts)
        d2 = np.array([-0.35, -0.50, 0.79], np.float32)
        d2 /= np.linalg.norm(d2)
        front = (N.smoothstep(-50.0, -75.0, v[:, 1])
                 * N.smoothstep(0.0, 8.0, v[:, 2]))
        front_key = front * N.smoothstep(
            0.15, 0.48, np.clip(normals @ d2, 0.0, 1.0))
        return np.maximum(base, front_key).astype(np.float32)

    def vertex_bed_phase(self, verts):
        """Vertical offset (metres) that shifts the bedding at each vertex.

        Everything that moves a bed up or down - the regional dip, the plan-scale
        jitter and the bed warp - is low frequency, so it interpolates cleanly
        between vertices. Handing the shader THIS instead of a finished band lets it
        rebuild frac((z + offset)/period) per pixel: the contact lines come out one
        pixel wide and still land exactly on the ledge the geometry built. Baking the
        band itself into vertex colours cannot work - at a 0.6 m voxel a 0.2 m
        parting falls between samples and simply disappears.
        """
        p, s = self.P, self.seed
        v = self.to_design(verts)
        x, y = v[:, 0], v[:, 1]
        tx, ty = p["strata_tilt"]
        jit = N.fbm2(x, y, 0.021, 3, seed=s+41)
        bw = (p["strata_warp_amp"] * N.fbm2(x, y, p["strata_warp_freq"], 3, seed=s+52)
              + p["strata_warp_amp2"] * N.fbm2(x, y, p["strata_warp_freq2"], 3, seed=s+57))
        jog = (p["bed_jog"]*p["strata_period"]*N.blocky2(x, y, p["bed_jog_cell"],
                                                         s + 58, warp=0.40)
               + N.panel_tilt(x, y, p["bed_tilt_cell"], s + 62, p["bed_tilt_amp"]))
        return (tx*x + ty*y + p["strata_jitter"]*jit*p["strata_period"]
                + bw + jog).astype(np.float32)

    def spur_weight(self, verts):
        """1 on the cove buttresses, 0 elsewhere (design-space plan distance)."""
        p = self.P
        v = self.to_design(verts)
        w = np.zeros(len(verts), np.float32)
        for sp in p.get("spurs", ()):
            d = capsule_plan(v[:, 0], v[:, 1], sp["a"], sp["b"], sp["r"])
            # generous falloff: the displaced surface of a spur sits several metres
            # outside its plan capsule, and a tight mask left that skin unmarked
            w = np.maximum(w, N.smoothstep(13.0, 1.0, d))
        return np.clip(w, 0.0, 1.0).astype(np.float32)

    def vertex_moss(self, verts, normals):
        """G channel: moss / plant hold. Needs surface normals -> flatness & up-facing."""
        p, s = self.P, self.seed
        v = self.to_design(verts)
        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        up = np.clip(normals[:, 2], -1, 1)
        flat = np.clip((up - 0.10)/0.80, 0, 1)
        high = N.smoothstep(1.5, 12.0, z)                 # nothing in the wash zone
        patch = 0.5 + 0.5*N.fbm3(x, y, z*0.6, 0.045, 4, seed=s+81)
        # A vertical face gets flat ~= 0, and the old floor of 0.35 handed it a
        # third of full moss anyway - measured, the moss factor ran at a median of
        # 0.63 across the entire cliff, which is what gave the limestone its olive
        # cast and swallowed the bedding. Moss needs somewhere to sit: squaring the
        # flatness term keeps it on ledges and out of the wall.
        ledge = np.clip(0.02 + 0.98*flat*flat, 0, 1)
        g = np.clip(high * ledge * (0.35 + 0.95*patch), 0, 1)
        sw = self.spur_weight(verts)
        g = np.maximum(g, 0.30*sw*(0.30 + 0.70*patch)*N.smoothstep(24.0, 44.0, z))
        return np.clip(g, 0, 1).astype(np.float32)
