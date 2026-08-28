"""Deterministic, rule-driven foliage scattering on the island surface."""
import bpy, os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import noise as N
import island_field as IF
from params import P


def mesh_arrays(ob):
    me = ob.data
    nv = len(me.vertices); nl = len(me.loops); npoly = len(me.polygons)
    co = np.empty(nv*3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    li = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", li)
    ls = np.empty(npoly, np.int32); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(npoly, np.int32); me.polygons.foreach_get("loop_total", lt)
    tri = li[np.stack([ls, ls+1, ls+2], 1)]           # marching-cubes output is triangles
    att = me.color_attributes.get("MASKS")
    if att is not None:
        c = np.empty(nv*4, np.float32); att.data.foreach_get("color", c)
        cols = c.reshape(nv, 4)
    else:
        cols = np.zeros((nv, 4), np.float32)
    return co, tri, cols


def sample_surface(co, tri, cols, n, seed):
    """Area-weighted barycentric sampling. Returns positions, normals, masks."""
    r = np.random.RandomState(seed)
    v0, v1, v2 = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    cr = np.cross(v1-v0, v2-v0)
    area = 0.5*np.linalg.norm(cr, axis=1)
    tot = area.sum()
    if tot <= 0: return (np.zeros((0, 3)),)*3
    prob = area/tot
    idx = r.choice(len(tri), size=n, p=prob)
    u = r.rand(n); v = r.rand(n)
    m = u+v > 1.0
    u[m] = 1-u[m]; v[m] = 1-v[m]
    w = 1-u-v
    pos = v0[idx]*w[:, None] + v1[idx]*u[:, None] + v2[idx]*v[:, None]
    nrm = cr[idx]
    nrm = nrm/np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    c0, c1, c2 = cols[tri[idx, 0]], cols[tri[idx, 1]], cols[tri[idx, 2]]
    msk = c0*w[:, None] + c1*u[:, None] + c2*v[:, None]
    return pos, nrm, msk


def poisson_thin(pos, radius, seed, cell=None):
    """Grid-bucket thinning: keeps roughly one point per `radius` cell. O(n)."""
    if len(pos) == 0: return np.zeros(0, bool)
    cell = cell or radius
    r = np.random.RandomState(seed)
    order = r.permutation(len(pos))
    key = np.floor(pos[:, :3]/cell).astype(np.int64)
    seen = set()
    keep = np.zeros(len(pos), bool)
    for i in order:
        k = (int(key[i, 0]), int(key[i, 1]), int(key[i, 2]))
        if k in seen: continue
        seen.add(k); keep[i] = True
    return keep


def rules(pos, nrm, msk, seed):
    """Per-point species weights from height, slope, masks and distance to water/beach.

    Returns (species_index, scale, yaw, keep_mask). Species order must match
    the order the source collection is built in.
    """
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    up = np.clip(nrm[:, 2], -1, 1)
    slope = np.degrees(np.arccos(np.clip(up, -1, 1)))          # 0 = flat, 90 = wall
    R, G, B, A = msk[:, 0], msk[:, 1], msk[:, 2], msk[:, 3]

    ps = P.get("plan_scale", 1.0); hs = P.get("height_scale", 1.0)
    bx, by = P["beach_centre"][0]*ps, P["beach_centre"][1]*ps
    d_beach = np.sqrt((x-bx)**2 + (y-by)**2)
    lcx, lcy = P["lagoon_centre"][0]*ps, P["lagoon_centre"][1]*ps
    d_lag = np.sqrt((x-lcx)**2 + (y-lcy)**2)

    # broad exposure/moisture fields so the canopy is patchy, never uniform
    patch = 0.5 + 0.5*N.fbm2(x, y, 0.016, 4, seed=seed+301)
    fine = 0.5 + 0.5*N.fbm2(x, y, 0.075, 3, seed=seed+302)

    flat = np.clip((up-0.25)/0.60, 0, 1)          # 1 on plateau, 0 on a wall
    ledge = np.clip((up-0.02)/0.45, 0, 1)         # 1 on any usable shelf
    high = N.smoothstep(2.5*hs, 12.0*hs, z)       # nothing in the wash zone
    dry = N.smoothstep(1.0*hs, 6.0*hs, z)

    # How far below the local cliff top this point sits. Evaluated from the same
    # height field the geometry uses, so it is exact and costs nothing. Strata
    # ledges create thousands of small up-facing patches ON the cliff face; without
    # this gate the canopy bands down the cliffs instead of sitting on the plateau.
    Htop = IF.top_height(x/ps, y/ps, P, 74219) * hs
    below = Htop - z
    plateau = N.smoothstep(20.0, 4.0, below)      # 1 on the plateau, 0 down a wall

    # REF_06: the rear summit is BARE grey-white rock - the only large
    # un-vegetated upper surface on the island. Keep it clear.
    pkx, pky = P["peak_centre"][0]*ps, P["peak_centre"][1]*ps
    d_peak = np.sqrt((x-pkx)**2 + (y-pky)**2)
    bare_peak = N.smoothstep(P["peak_radius"]*ps*0.95, P["peak_radius"]*ps*0.42, d_peak) \
                * N.smoothstep(60.0*hs, 75.0*hs, z)
    veg_ok = np.clip(1.0 - bare_peak, 0.0, 1.0)

    # --- the interior bank ---------------------------------------------------
    # REF_04 and REF_06 both show forest running right down to the lagoon waterline
    # on every side EXCEPT the rear arc, which is bare overhanging cliff. Without
    # this allowance the plateau gate above leaves the whole inside of the island
    # as a grey terraced quarry - the single largest error in the last pass.
    dv, _ = IF.void_plan(x/ps, y/ps, P, seed)              # metres out of the void
    inner_wall = N.smoothstep(-8.0, 2.0, dv) * N.smoothstep(34.0, 14.0, dv)
    lag_ang = np.degrees(np.arctan2(y/ps - P["lagoon_centre"][1],
                                    x/ps - P["lagoon_centre"][0]))
    dang = np.abs((lag_ang - P["bowl_overhang_dir_deg"] + 180.0) % 360.0 - 180.0)
    hwid = P["bowl_overhang_width_deg"]*0.5
    bare_arc = N.smoothstep(hwid + 20.0, hwid - 20.0, dang)
    # MEASURED FROM T4: the canopy stops DEAD at the cliff lip. Forest reaches the
    # waterline only where the rim is low (the near/south side); the tall bowl wall
    # is bare pale limestone from lip to water. Without a `below` gate this term
    # forested the entire 40 m back wall, which is 93% of the render's cove
    # vegetation against 11% in T1.
    bank = inner_wall * (1.0 - bare_arc) * N.smoothstep(1.2*hs, 5.0*hs, z) \
           * N.smoothstep(16.0, 5.0, below)
    plateau = np.maximum(plateau, bank*ledge)

    # Cliff faces must stay readable as pale layered rock. Strata ledges create
    # countless small up-facing patches; allow only sparse cliff plants there.
    face = N.smoothstep(30.0, 62.0, slope)
    # The floor was 0.06, which is effectively "no plants on the cliff at all". The
    # reference wall is dotted with small green tufts wherever a ledge or a crack
    # will hold soil - they are most of what tells you the rock is weathered and
    # alive rather than freshly quarried. Only the SMALL species get this; big
    # trees are still cut off the face further down.
    # T1 and T4 both show the wall as ~95% bare rock. The floor was 0.12, which
    # over a wall of this area still places thousands of plants; the tufts in the
    # reference are genuinely rare and small.
    cliff_ok = np.clip(1.0 - 0.92*face, 0.03, 1.0)
    cliff_ok = np.maximum(cliff_ok, bank*0.45)
    # ...but the references clearly show greenery cascading over the cliff lip in
    # patches, so the upper band of the face gets its own allowance.
    spill = N.smoothstep(6.0, 1.0, below) * np.clip(patch*2.4 - 1.35, 0, 1)
    cliff_ok = np.clip(cliff_ok + 0.10*spill, 0.03, 1.0)

    w = {}
    # 0 canopy broadleaf: the dominant mass on the plateau
    w["broadleaf_a"] = plateau*flat*high*(0.35+1.20*patch)*(0.55+0.75*fine)
    w["broadleaf_b"] = plateau*flat*high*(0.30+1.05*patch)*(0.50+0.85*(1-fine))
    # 1 smaller tree: fills edges and thinner soil just below the rim
    # A continuous fringe along the rim: in REF_03 the lip is unbroken green.
    w["small_tree"] = N.smoothstep(30.0, 3.0, below)*ledge*high*(0.45+0.65*(1-patch))*1.15
    # 2 palms: ridge and beach accents, never the bulk
    ridge = plateau * N.smoothstep(0.55, 0.95, up) * N.smoothstep(14.0*hs, 30.0*hs, z)
    beachside = N.smoothstep(56.0, 16.0, d_beach)*dry*N.smoothstep(9.0, 1.0, below)
    # Palms were removed from SPECIES: all four photographic references are
    # Mediterranean limestone with pine and holm oak, and a palm seen from directly
    # overhead reads as a bright green starburst.
    # 3 shrubs / ferns: ledges, cracks, cliff shelves
    # The plateau is CLOSED-CANOPY forest: what you see from above is tree crowns,
    # not understory. Weighting shrubs by `plateau` carpeted the top of the island
    # with 2.7 m blobs that read from the air as a field of pale green balls -
    # the most conspicuous single difference from the reference canopy.
    w["shrub"] = ledge*dry*(0.45+0.8*G)*(0.5+0.7*fine)*(0.42+0.10*plateau+0.9*spill)*cliff_ok
    w["fern"] = ledge*dry*(0.30+0.9*G)*N.smoothstep(0.0, 0.6, B*0.5+G*0.8)*(0.38+0.12*plateau)*cliff_ok
    # Crack dwellers. `ledge` is (up - 0.02)/0.45, so on a near-vertical wall it is
    # ~0 and the two lines above put nothing on the face at all. The reference wall
    # is dotted with small tufts all the way down, rooted in the partings between
    # beds rather than on anything you could call a shelf. Give the small species a
    # face-going term of their own, patchy so it never reads as a lawn.
    # The weight has to be large in absolute terms, not just non-zero: the sampler
    # normalises by each species' MAXIMUM weight and then subtracts 0.12 before
    # accepting, so anything under about 9% of the plateau's value is rejected
    # outright. A modest face term therefore places literally nothing.
    crack = face * high * np.clip(patch*3.4 - 2.25, 0, 1) * np.clip(fine*1.7 - 0.62, 0, 1)
    w["shrub"] = np.maximum(w["shrub"], 0.20*crack)
    w["fern"] = np.maximum(w["fern"], 0.13*crack*N.smoothstep(0.0, 0.7, B*0.6+G*0.9+0.35))

    # The rim fringe. In REF_03 the lip of the bowl is an unbroken green line
    # against the sky; the render had bare rock showing through it, because `ledge`
    # falls away exactly where the plateau rolls over into the cliff - which is
    # where these trees actually grow. Same absolute-weight point as the crack term
    # above: it has to clear the sampler's 0.12 acceptance floor to place anything.
    # MEASURED: 55% of the reference frame's top-band rock was under foliage in
    # the render against 4% in T1, and 0% of my skyline was bare rock against
    # 34% of the reference's. The rim fringe has to stop well short of the lip.
    lip = N.smoothstep(2.0, 10.0, below) * N.smoothstep(60.0, 34.0, slope) * high
    w["small_tree"] = np.maximum(w["small_tree"], 0.55*lip*(0.45 + 0.75*patch))
    w["shrub"] = np.maximum(w["shrub"], 0.18*lip*(0.35 + 0.85*patch))

    # The species sampler normalises each weight layer by its own maximum, so merely
    # reducing shrub/fern amplitudes leaves almost the same acceptance pattern. Apply
    # an explicit spatial gate after every maximum: understory is confined to the
    # narrow soil-bearing transition just below the rim, while the tall bowl walls
    # stay bare limestone like T1/T4.
    understory_rim = (1.0 - plateau) * N.smoothstep(14.0, 6.0, below)
    w["shrub"] *= understory_rim
    w["fern"] *= understory_rim

    # 4 vines: steep faces and overhangs only
    # vines hang from the rim and the arch underside, in patches - not everywhere
    steep = N.smoothstep(58.0, 86.0, slope)
    w["vine"] = 0.28*steep*N.smoothstep(9.0, 0.0, below)*(0.20+1.0*G)*np.clip(patch*1.6-0.35, 0, 1)
    # 5 groundcover + moss: flat shelves
    w["groundcover"] = flat*dry*(0.5+0.8*G)*0.16*plateau*cliff_ok
    w["moss"] = 0.22*ledge*(0.2+1.2*G)*N.smoothstep(1.0*hs, 5.0*hs, z)*cliff_ok\
                * np.clip(patch*1.5-0.3, 0, 1)
    # 6 driftwood: the strand line only
    w["driftwood"] = N.smoothstep(24.0, 6.0, d_beach)*N.smoothstep(4.0*hs, 0.4*hs, z)*flat*0.22

    # Full-size trees in the narrow cove-lip transition. The plan-projected canopy
    # cannot reach this band, while the small_tree rule is intentionally excluded
    # from surface scattering. A dedicated broadleaf layer closes that visible gap
    # without repopulating the tall bare limestone walls below it.
    rim_band = (inner_wall
                * N.smoothstep(-1.0, 1.0, below)
                * N.smoothstep(10.0, 5.0, below)
                * N.smoothstep(62.0, 38.0, slope)
                * high)
    w["broadleaf_rim"] = rim_band * (0.55 + 0.75*patch)

    keys = list(w.keys())
    W = np.stack([np.clip(w[k], 0, None) for k in keys], 1)
    W *= veg_ok[:, None]                          # nothing on the bare summit

    # steep bare cliff faces must stay readable -> no large plants there at all,
    # except on the interior bank, which the references show forested despite being
    # every bit as steep as the sea cliffs.
    big = np.array([k.startswith(("broadleaf", "small_tree", "palm")) for k in keys])
    steep_cut = N.smoothstep(30.0, 55.0, slope) * (1.0 - 0.80*bank)
    W[:, big] *= (1.0 - steep_cut)[:, None]
    # keep the arch silhouette clear of large trees, per the references
    ay = P["arch_y"]*ps
    arch_zone = N.smoothstep(34.0, 12.0, np.abs(y-ay)) * N.smoothstep(30.0*hs, 12.0*hs, z)
    W[:, big] *= (1.0 - 0.85*arch_zone)[:, None]

    # Species are INDEPENDENT LAYERS, not a single categorical draw. A shrub and a
    # canopy tree can occupy nearby ground; making them compete for one pick let the
    # (numerous) understory starve the canopy, which is the mass the references need.
    return keys, W, dict(slope=slope, up=up, patch=patch, d_beach=d_beach,
                                below=below, plateau=plateau, bank=bank,
                                R=R, G=G, B=B, A=A)


# ---------------------------------------------------------------- plan scatter
def plan_canopy_points(spacing, seed, jitter=0.42, margin_out=1.5,
                       margin_void=2.5, params=None):
    """Jittered plan grid projected onto the island's top surface.

    Area-weighted sampling of the mesh is dominated by cliff faces (all those
    strata ledges carry enormous surface area), so the plateau ends up with too
    few candidates to build a continuous canopy. Placing canopy trees on a plan
    grid and projecting them onto the height field gives even, controllable
    coverage of exactly the surface the references show as solid green.

    Returns world-space positions, plus the analytic masks at those points.
    """
    p = P if params is None else params
    ps = p.get("plan_scale", 1.0); hs = p.get("height_scale", 1.0)
    rmax = max(p["outer_radii"]) + p["outer_noise_amp"] + p["macro_warp_amp"]
    cx, cy = p["outer_centre"]
    r = np.random.RandomState(seed)
    step = spacing/ps                                   # design units
    gx = np.arange(cx - rmax, cx + rmax + step, step)
    gy = np.arange(cy - rmax, cy + rmax + step, step)
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    X = X + (r.rand(*X.shape)-0.5)*step*2*jitter
    Y = Y + (r.rand(*Y.shape)-0.5)*step*2*jitter
    X = X.ravel(); Y = Y.ravel()

    d_out = IF.outer_plan(X, Y, p, 74219)
    H = IF.top_height(X, Y, p, 74219)
    d_void, _ = IF.void_plan(X, Y, p, 74219)
    # Same sector-signed void expansion the geometry uses, or the plan grid drops
    # trees inside the overhang and refuses them on the bank.
    ang_l = np.degrees(np.arctan2(Y - p["lagoon_centre"][1], X - p["lagoon_centre"][0]))
    dang_l = np.abs((ang_l - p["bowl_overhang_dir_deg"] + 180.0) % 360.0 - 180.0)
    hw_l = p["bowl_overhang_width_deg"]*0.5
    in_arc = N.smoothstep(hw_l + 20.0, hw_l - 20.0, dang_l)
    bowl_k = p["bowl_bank_k"] + (p["bowl_overhang_k"] - p["bowl_bank_k"])*in_arc
    expand = N.pwl(p["bowl_expand"], H) * bowl_k        # the void is widest up here
    warp = p["macro_warp_amp"] * N.fbm2(X, Y, p["macro_warp_freq"], 3, seed=74219+51)
    micro = p["micro_amp"] * N.fbm3(X, Y, H*1.3, p["micro_freq"], 2, seed=74219+62)
    ztop = H + warp*0.25 + micro*0.6                    # the surface the field builds

    # Two different tests were sharing one margin. Raising it to hold the canopy
    # back from the INTERIOR lip also stripped 22% of the grid off the seaward
    # rim, which is the silhouette edge the references are read by.
    keep = (d_out < -margin_out) & ((d_void - expand) > margin_void)
    # the arch roof is walkable rock but must not be forested over the opening
    ay = p["arch_y"]
    # The compact aerial variant needs crowns to reach the two channel lobes.
    # Retain only a narrow safety strip over its opening; the base views keep the
    # wider clearance that protects the architectural arch silhouette.
    depth_pad = 2.0 if params is not None else 8.0
    span_pad = 2.0 if params is not None else 10.0
    keep &= ~((np.abs(Y - ay) < p["arch_half_depth"] + depth_pad) &
              (np.abs(X - IF.channel_axis_at(ay, p)) < p["arch_span"]*0.5 + span_pad))

    x = (X[keep]*ps).astype(np.float32)
    y = (Y[keep]*ps).astype(np.float32)
    z = (ztop[keep]*hs).astype(np.float32)
    return np.stack([x, y, z], 1)


def plan_rules(pos, seed, params=None):
    """Canopy density / species weights at plan-scattered points."""
    p = P if params is None else params
    ps = p.get("plan_scale", 1.0); hs = p.get("height_scale", 1.0)
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    patch = 0.5 + 0.5*N.fbm2(x, y, 0.014, 4, seed=seed+401)
    fine = 0.5 + 0.5*N.fbm2(x, y, 0.060, 3, seed=seed+402)
    pkx, pky = p["peak_centre"][0]*ps, p["peak_centre"][1]*ps
    d_peak = np.sqrt((x-pkx)**2 + (y-pky)**2)
    bare = N.smoothstep(p["peak_radius"]*ps*0.90, p["peak_radius"]*ps*0.35, d_peak) \
           * N.smoothstep(60.0*hs, 75.0*hs, z)
    veg_ok = np.clip(1.0 - bare, 0.0, 1.0)
    bx, by = p["beach_centre"][0]*ps, p["beach_centre"][1]*ps
    d_beach = np.sqrt((x-bx)**2 + (y-by)**2)
    # the canopy thins near the rim and opens up behind the beach
    density = np.clip(0.55 + 0.85*patch, 0, 1.4) * veg_ok
    density *= (1.0 - 0.45*N.smoothstep(48.0, 16.0, d_beach))
    # Palms are ACCENTS. At REF_06's altitude the reference shows almost none on the
    # plateau - a handful along the rim and behind the beach. An earlier pass had
    # this weight saturating the acceptance test, so every grid cell grew one.
    palm_w = veg_ok * (0.04 + 0.20*N.smoothstep(34.0, 54.0, z)
                       + 0.42*N.smoothstep(46.0, 16.0, d_beach)) * (0.30 + 0.9*fine)
    return density, palm_w, veg_ok
