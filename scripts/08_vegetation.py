"""Phase 9: build foliage source assets and scatter them with instancing.

blender -b blender/Island_Master.blend --python scripts/08_vegetation.py -- \
   [--samples 260000] [--save] [--export]
"""
import bpy, bmesh, os, sys, math, json, argparse, time, zlib, glob
import numpy as np
from mathutils import Vector, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import foliage as FO
import scatter as SC
import island_field as IF
import noise as N
from params import (P, SEED, T3_LAGOON_LEFT_LOBE, T3_GEOMETRY_Z_SCALE,
                    t3_variant_params)

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--samples", type=int, default=500000)
ap.add_argument("--save", action="store_true")
ap.add_argument("--export", action="store_true")
ap.add_argument("--variant", choices=("base", "t3"), default="base")
ap.add_argument("--runtime", action="store_true",
                help="base world only: omit T3-safe and T4 camera-only point clouds")
A = ap.parse_args(argv)

HS = P.get("height_scale", 1.0)

# name -> (generator, kwargs, thinning radius in metres, scale range)
SPECIES = [
    # Crown size is measured against REF_06: the island is 222 m across and reads
    # about 800 px there, so a reference crown of 30-45 px is 8-12 m wide. Trees
    # any larger merge into the "broccoli" mass that an earlier pass produced and
    # swallow the cliff line the references depend on.
    ("broadleaf_a",  FO.broadleaf,   dict(height=9.5, clumps=16, trunk_frac=0.26),
     4.5,  (0.78, 1.18)),
    ("broadleaf_b",  FO.broadleaf,   dict(height=7.5, clumps=14, trunk_frac=0.26),
     4.0,  (0.75, 1.16)),
    ("small_tree",   FO.small_tree,  dict(height=5.5),             3.2,  (0.70, 1.25)),
    ("shrub",        FO.shrub,       dict(height=2.1),             1.4,  (0.35, 0.85)),
    ("fern",         FO.fern,        dict(height=1.4),             1.2,  (0.35, 0.90)),
    ("vine",         FO.vine,        dict(length=5.5),             6.0,  (0.60, 1.70)),
    ("groundcover",  FO.groundcover, dict(size=1.2),               2.8,  (0.60, 1.70)),
    ("moss",         FO.moss_clump,  dict(size=0.8),               3.0,  (0.60, 1.80)),
    ("driftwood",    FO.driftwood,   dict(length=2.8),             4.5,  (0.70, 1.40)),
    # Surface-scattered rim trees bridge the analytic plateau canopy to the cove
    # lip. Keep this species out of CANOPY: it must follow the real inner-wall
    # surface instead of being projected onto the top-height field.
    ("broadleaf_rim", FO.broadleaf,
     dict(height=9.0, clumps=16, trunk_frac=0.28),                  3.25, (0.78, 1.18)),
]
# how many variants of each, so nothing repeats visibly
VARIANTS = {"broadleaf_a": 6, "broadleaf_b": 6, "small_tree": 3,
            "shrub": 3, "fern": 3, "vine": 3,
            "groundcover": 2, "moss": 2, "driftwood": 2,
            "broadleaf_rim": 6}


def build_sources():
    BC.clear_collection("08_VEGETATION_SOURCE")
    src = BC.coll("08_VEGETATION_SOURCE")
    names = ("MAT_Leaf_Broadleaf", "MAT_Leaf_Broadleaf_Mid", "MAT_Leaf_Broadleaf_Dark",
             "MAT_Leaf_Palm", "MAT_Bark")
    mats = {n: bpy.data.materials.get(n) for n in names}
    for k, val in mats.items():
        if val is None: mats[k] = BC.clay_material(k, (0.15, 0.30, 0.10))
    # three canopy tones spread across the variants: a single flat green reads as
    # one plastic mass, the references have clear light/mid/dark clumping
    TONES = ["MAT_Leaf_Broadleaf", "MAT_Leaf_Broadleaf_Mid", "MAT_Leaf_Broadleaf_Dark"]
    made = {}
    for si, (name, gen, kw, rad, srange) in enumerate(SPECIES):
        objs = []
        for vi in range(VARIANTS[name]):
            if "palm" in name:
                slots = (mats["MAT_Leaf_Palm"], mats["MAT_Bark"])
            else:
                # slot 0 = this variant's tone, slot 2 = one step darker, picked
                # per clump inside the generator
                # slot 0 = this variant's tone, 1 = bark, 2 = one step darker,
                # 3 = two steps darker. The volumetric crown picks per clump by
                # depth inside the crown, which is where its own shadow comes from.
                lt = TONES[vi % len(TONES)]
                dk = TONES[min(len(TONES)-1, (vi % len(TONES)) + 1)]
                dk2 = TONES[min(len(TONES)-1, (vi % len(TONES)) + 2)]
                slots = (mats[lt], mats["MAT_Bark"], mats[dk], mats[dk2])
            ob = gen(f"SM_Veg_{name}_{vi:02d}", seed=SEED + si*911 + vi*37,
                     mats=slots, **kw)
            src.objects.link(ob)
            # Sources must stay in the RENDER depsgraph or Object Info yields empty
            # instances. Park them far below the seabed instead of hiding them;
            # Object Info uses ORIGINAL space, so the parking offset is ignored.
            ob.location = (0.0, 0.0, -3000.0)
            ob.hide_render = False
            ob.hide_viewport = True
            objs.append(ob)
        made[name] = objs
        print(f"  source {name}: {len(objs)} variants, "
              f"{sum(len(o.data.polygons) for o in objs)} tris total", flush=True)
    return made, src


# Canopy species are placed on a plan grid over the plateau; understory and cliff
# species are sampled on the mesh surface where slope and masks actually matter.
CANOPY = {
    # name: (plan spacing m, share of the canopy)
    # Spaced so crowns touch rather than interpenetrate. At 2.4-2.9 m a 5 m crown
    # overlaps its neighbours twice over, and the canopy renders as one continuous
    # green mass; the reference's 25th percentile sits 18 levels darker than that
    # because you can see the shadowed gaps BETWEEN its trees.
    # MEASURED: at 3.4/3.0/2.9 m the build placed 7,387 canopy trees on a 2.7 ha
    # plateau - a median nearest-neighbour distance of 0.88 m between trees whose
    # crowns are 7-8 m across. Every crown overlapped its neighbours eight deep, so
    # the canopy fused into one connected green mass with no individual trees in it
    # and no gaps for shadow. The reference aerial has separable crowns with rock
    # and shadow visible between them.
    "broadleaf_a": (5.5, 0.55),
    "broadleaf_b": (5.0, 0.52),
    "small_tree":  (4.5, 0.34),
}
T3_CROWN_SCALE = 1.02
T3_CROWN_KEYS = frozenset(CANOPY) | {"broadleaf_rim"}
# No palms. All four photographic references are Mediterranean limestone with
# pine and holm oak; a palm seen from directly overhead reads as a bright green
# starburst, and two dozen of them were the most conspicuous non-reference
# object in the lagoon aerial.
PALMS = {}


def stable_species_seed(key, modulus):
    """Process-independent integer seed for deterministic species placement."""
    return zlib.crc32(key.encode("utf-8")) % modulus


def t3_void_keep_mask(positions):
    """Keep placements that remain on rock in the REF_06 lagoon variant.

    Placements are generated against the canonical island.  The T3 alternate now
    moves and enlarges the main ellipse as well as adding a connector, so evaluate
    its complete analytic lagoon field instead of checking the connector alone.
    """
    pos = np.asarray(positions)
    if not len(pos):
        return np.zeros(0, dtype=bool)
    t3 = t3_variant_params()
    ps = float(t3.get("plan_scale", 1.0))
    hs = float(t3.get("height_scale", 1.0))
    x = pos[:, 0]/ps; y = pos[:, 1]/ps; z = pos[:, 2]/hs
    d_void, wch = IF.void_plan(x, y, t3, SEED)
    lcx, lcy = t3["lagoon_centre"]
    ang = np.degrees(np.arctan2(y-lcy, x-lcx))
    dang = np.abs((ang-t3["bowl_overhang_dir_deg"]+180.0) % 360.0 - 180.0)
    hw = 0.5*t3["bowl_overhang_width_deg"]
    in_arc = N.smoothstep(hw+20.0, hw-20.0, dang)
    bowl_k = (t3["bowl_bank_k"]
              + (t3["bowl_overhang_k"]-t3["bowl_bank_k"])*in_arc)
    expand = N.pwl(t3["bowl_expand"], z)*bowl_k
    k_ch = 1.0 - (1.0-t3["channel_expand_k"])*wch
    clearance = float(T3_LAGOON_LEFT_LOBE.get("veg_clearance", 8.0))
    # T3 also contracts four front-right coast sectors.  Base plan-canopy points
    # were generated against the canonical outline, so require their roots to be
    # inside the T3 coast as well as outside its height-expanded void.
    coast_ok = IF.outer_plan(x, y, t3, SEED) < -1.5
    return coast_ok & ((d_void-expand*k_ch) > clearance)


def scatter_canopy(variant="base"):
    """Dense, continuous canopy on the plateau, plus palms as silhouette accents."""
    out = {}
    rng = np.random.RandomState(SEED + 4242)
    canopy_p = t3_variant_params() if variant == "t3" else P
    for key, (spacing, share) in CANOPY.items():
        plan_spacing = spacing * (0.78 if variant == "t3" else 1.0)
        pts = SC.plan_canopy_points(
            plan_spacing, SEED + stable_species_seed(key, 5000),
            margin_out=8.0 if variant == "t3" else 1.5,
            params=canopy_p)
        if not len(pts): continue
        density, palm_w, veg_ok = SC.plan_rules(pts, SEED, params=canopy_p)
        acc = rng.rand(len(pts)) < np.clip(density*share*2.6, 0, 1)
        p = pts[acc]
        if not len(p): continue
        s = 0.62 + 0.95*rng.rand(len(p))**1.2
        out[key] = dict(pos=p, scale=s, yaw=rng.rand(len(p))*2*math.pi,
                        tilt=rng.rand(len(p))*0.10, tilt_dir=rng.rand(len(p))*2*math.pi)
        print(f"  {key:14s} {len(p):6d} instances (plan grid {plan_spacing:.2f} m)", flush=True)
    for key, (spacing, share) in PALMS.items():
        pts = SC.plan_canopy_points(
            spacing, SEED + 900 + stable_species_seed(key, 5000), params=canopy_p)
        if not len(pts): continue
        density, palm_w, veg_ok = SC.plan_rules(pts, SEED, params=canopy_p)
        acc = rng.rand(len(pts)) < np.clip(palm_w*share*1.5, 0, 1)
        p = pts[acc]
        if not len(p): continue
        s = 0.70 + 0.85*rng.rand(len(p))**1.3
        out[key] = dict(pos=p, scale=s, yaw=rng.rand(len(p))*2*math.pi,
                        tilt=0.05 + rng.rand(len(p))*0.16, tilt_dir=rng.rand(len(p))*2*math.pi)
        print(f"  {key:14s} {len(p):6d} instances (plan grid {spacing} m)", flush=True)
    return out


def scatter(sources):
    isl = bpy.data.objects.get("SM_Island_Macro")
    sea = bpy.data.objects.get("SM_Island_Seabed")
    if isl is None: raise RuntimeError("SM_Island_Macro missing")
    co, tri, cols = SC.mesh_arrays(isl)
    pos, nrm, msk = SC.sample_surface(co, tri, cols, A.samples, SEED)
    keys, W, dbg = SC.rules(pos, nrm, msk, SEED)
    print(f"  sampled {len(pos)} surface points", flush=True)

    rad = {name: r for (name, _, _, r, _) in SPECIES}
    srange = {name: s for (name, _, _, _, s) in SPECIES}
    out = {}
    rng = np.random.RandomState(SEED + 99)
    surface_only = set(keys) - set(CANOPY) - set(PALMS)
    for si, key in enumerate(keys):
        if key not in surface_only: continue
        wk = W[:, si]
        mx = float(wk.max())
        if mx <= 1e-6: continue
        wn = wk/mx
        # accept in proportion to the rule weight, then thin to the species spacing
        is_rim = key == "broadleaf_rim"
        pick_rng = (np.random.RandomState(SEED + stable_species_seed(key, 20000))
                    if is_rim else rng)
        sel = (pick_rng.rand(len(wn)) < np.clip(wn*1.35 - 0.12, 0.0, 1.0))
        if not sel.any(): continue
        p = pos[sel]; n = nrm[sel]
        # The cove rim is a narrow near-vertical ribbon. Thin that species in plan
        # so candidates on stacked strata cannot occupy the same XY column.
        thin_p = p.copy()
        if is_rim:
            thin_p[:, 2] = 0.0
        thin_seed = (SEED + stable_species_seed(key, 9973)
                     if is_rim else SEED + si*13)
        keep = SC.poisson_thin(thin_p, rad[key], thin_seed)
        p = p[keep]; n = n[keep]
        if len(p) == 0: continue
        lo, hi = srange[key]
        attr_rng = (np.random.RandomState(
            SEED + stable_species_seed(key + "|attrs", 20000)) if is_rim else rng)
        s = lo + (hi-lo)*attr_rng.rand(len(p))
        yaw = attr_rng.rand(len(p))*2*math.pi
        # trees stand up; vines/moss/groundcover follow the surface
        if key in ("vine", "moss", "groundcover"):
            tilt = np.arccos(np.clip(n[:, 2], -1, 1))*0.85
        else:
            tilt = np.arccos(np.clip(n[:, 2], -1, 1))*0.22
        tilt_dir = np.arctan2(n[:, 1], n[:, 0])
        out[key] = dict(pos=p, scale=s, yaw=yaw, tilt=tilt, tilt_dir=tilt_dir)
        print(f"  {key:14s} {len(p):6d} instances", flush=True)
    return out


def make_instance_systems(placements, sources, variant="base", runtime=False):
    BC.clear_collection("09_VEGETATION_INSTANCES")
    dst = BC.coll("09_VEGETATION_INSTANCES")
    total = 0
    total_t3 = 0
    for key, d in placements.items():
        variants = sources[key]
        # one point-cloud object per species; variants chosen per point
        n = len(d["pos"])
        vi = np.random.RandomState(SEED + stable_species_seed(key, 9973)).randint(0, len(variants), n)
        ng = build_instancer_nodegroup(f"GN_Instance_{key}", variants)

        def add_points(name, mesh_name, take, hidden, scale_mult=1.0):
            count = int(np.count_nonzero(take))
            me = bpy.data.meshes.new(mesh_name)
            me.vertices.add(count)
            coords = np.asarray(d["pos"][take], np.float32).copy()
            if variant == "t3":
                coords[:, 2] *= T3_GEOMETRY_Z_SCALE
            me.vertices.foreach_set(
                "co", np.ascontiguousarray(coords, np.float32).ravel())
            me.update()
            scale_vals = np.asarray(d["scale"], np.float32) * float(scale_mult)
            for attr, vals, typ in (("v_scale", scale_vals, 'FLOAT'),
                                    ("v_yaw", d["yaw"], 'FLOAT'),
                                    ("v_tilt", d["tilt"], 'FLOAT'),
                                    ("v_tiltdir", d["tilt_dir"], 'FLOAT')):
                av = me.attributes.new(attr, typ, 'POINT')
                av.data.foreach_set(
                    "value", np.ascontiguousarray(vals[take], np.float32).ravel())
            av = me.attributes.new("v_variant", 'INT', 'POINT')
            av.data.foreach_set(
                "value", np.ascontiguousarray(vi[take], np.int32).ravel())
            ob = bpy.data.objects.new(name, me)
            dst.objects.link(ob)
            ob.hide_render = hidden
            mod = ob.modifiers.new(f"GN_{key}", 'NODES')
            mod.node_group = ng
            return count

        # Plan-grid canopy needs the full height-dependent upper-bowl test.
        # Surface-scattered species in a T3 build already sit on the actual mesh
        # and legitimately include inner-wall/rim vegetation.
        t3_keep = (t3_void_keep_mask(d["pos"])
                   if key in CANOPY else np.ones(n, dtype=bool))
        # REF_06 keeps its vertical limestone faces visually dominant.  The base
        # scatter density puts thousands of tiny moss/groundcover clumps on those
        # faces; at aerial distance they collapse into uniform green stippling.
        # Retain deterministic ledge pockets, but expose most of the pale rock.
        if key in ("groundcover", "moss"):
            keep_fraction = 0.42 if key == "groundcover" else 0.30
            thin_rng = np.random.RandomState(
                SEED + stable_species_seed(key + "|t3_ledge_thin", 20000))
            t3_keep &= thin_rng.rand(n) < keep_fraction
        if variant == "t3":
            total += add_points(
                f"GN_Veg_{key}", f"GN_VegPoints_{key}", t3_keep, False,
                T3_CROWN_SCALE if key in T3_CROWN_KEYS else 1.0)
        else:
            all_points = np.ones(n, dtype=bool)
            add_points(f"GN_Veg_{key}", f"GN_VegPoints_{key}", all_points, False)
            if not runtime:
                total_t3 += add_points(
                    f"NOEXPORT_GN_Veg_T3_{key}", f"NOEXPORT_GN_VegPoints_T3_{key}",
                    t3_keep, True,
                    T3_CROWN_SCALE if key in T3_CROWN_KEYS else 1.0)
            total += n
    print(f"  {total} total instances across {len(placements)} species", flush=True)
    if variant != "t3" and not runtime:
        print(f"  {total_t3} T3-safe instances (camera-only NOEXPORT copy)", flush=True)
    return total


def make_t4_foreground(sources):
    """Camera-only canopy that closes the REF_04 foreground channel.

    The shared island must keep its navigable sea entrance for T1/T2/T3 and for
    export.  REF_04 is framed from above dense near-rim crowns, however, so this
    small NOEXPORT instancer supplies only the foreground occlusion visible in
    that source photograph.  Its curved north edge leaves the lagoon round while
    the wider wings join the real forest already present at both frame corners.
    """
    rng = np.random.RandomState(SEED + 407)
    pos = []
    for x in np.arange(-50.0, 50.1, 4.2):
        # Extend the T4-only crown field across both lower corners and bring its
        # north edge forward, closing the remaining bare-rock foreground without
        # changing the shared navigable entrance or the other reference cameras.
        y_top = -3.0 + 0.045*(abs(x)**1.55) + rng.uniform(-0.9, 0.9)
        for y in np.arange(-22.0, y_top + 0.1, 4.0):
            pos.append((x + rng.uniform(-1.2, 1.2),
                        y + rng.uniform(-0.9, 0.9),
                        14.0 + rng.uniform(-1.5, 2.0)))
    pos = np.asarray(pos, np.float32)
    n = len(pos)
    scale = 0.92 + 0.46*rng.rand(n)
    yaw = rng.rand(n)*2*math.pi
    tilt = rng.rand(n)*0.08
    tilt_dir = rng.rand(n)*2*math.pi
    vi = rng.randint(0, len(sources["broadleaf_a"]), n)

    # T4-only ledge crowns measured from the remaining quadrant error.  The left
    # set projects wholly into the foliage-deficient upper-left; the three right
    # crowns cover exposed lower-right rock without entering the already-dense
    # upper-right or occluding the pool.  Indices 2/5 are the dark-tone variants.
    left = [(x, y, z) for y, z in ((28.0, 22.0), (36.0, 20.0), (44.0, 18.0))
            for x in (-30.0, -24.0, -18.0, -12.0, -6.0, 0.0)]
    lower_right = [(28.0, -4.0, 34.0),
                   (36.0, -4.0, 34.0),
                   (34.0,  7.0, 35.0)]
    extra = np.asarray(left + lower_right, np.float32)
    ne = len(extra)
    pos = np.concatenate((pos, extra), axis=0)
    scale = np.concatenate((scale,
        rng.uniform(0.95, 1.12, len(left)),
        rng.uniform(0.78, 0.88, len(lower_right))))
    yaw = np.concatenate((yaw, rng.rand(ne)*2*math.pi))
    tilt = np.concatenate((tilt, rng.rand(ne)*0.06))
    tilt_dir = np.concatenate((tilt_dir, rng.rand(ne)*2*math.pi))
    left_variants = np.asarray([0, 1, 3, 4], np.int32)
    dark_variants = np.asarray([2, 5], np.int32)
    vi = np.concatenate((vi,
        left_variants[rng.randint(0, len(left_variants), len(left))],
        dark_variants[rng.randint(0, len(dark_variants), len(lower_right))]))
    n = len(pos)

    name = "NOEXPORT_GN_Veg_T4Foreground"
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", pos.ravel())
    me.update()
    for attr, vals, typ in (("v_scale", scale, 'FLOAT'),
                            ("v_yaw", yaw, 'FLOAT'),
                            ("v_tilt", tilt, 'FLOAT'),
                            ("v_tiltdir", tilt_dir, 'FLOAT')):
        av = me.attributes.new(attr, typ, 'POINT')
        av.data.foreach_set("value", np.asarray(vals, np.float32).ravel())
    av = me.attributes.new("v_variant", 'INT', 'POINT')
    av.data.foreach_set("value", np.asarray(vi, np.int32).ravel())
    ob = bpy.data.objects.new(name, me)
    BC.coll("09_VEGETATION_INSTANCES").objects.link(ob)
    ob.hide_render = True
    mod = ob.modifiers.new("GN_T4Foreground", 'NODES')
    mod.node_group = bpy.data.node_groups["GN_Instance_broadleaf_a"]
    print(f"  {n} T4 foreground instances (camera-only NOEXPORT; "
          f"{ne} ledge corrections)", flush=True)
    return n


def make_t3_tail_canopy(sources):
    """Cover the two REF_06 rear controls with the target's continuous crown."""
    p3 = t3_variant_params()
    # Spread a lower, denser carpet over the full rear extension.  The old 8..82,
    # 104..169 patch ended halfway down the physical tail and its large trees read
    # as two isolated pyramids in the aerial silhouette.
    xs = np.arange(-60.0, 240.0, 4.0, dtype=np.float32)
    ys = np.arange(90.0, 330.0, 4.0, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    keep = ((IF.outer_plan(X, Y, p3, SEED) < -5.0)
            & (IF.lagoon_plan(X, Y, p3, SEED) > 9.0))
    x = X[keep]; y = Y[keep]
    rng = np.random.RandomState(SEED + 608)
    # Break the visible plantation grid and close the bare gaps between crowns.
    # Re-test the jittered points against both coast and lagoon margins so the
    # denser carpet cannot spill over the cliff or float above the new basin.
    x = x + rng.uniform(-2.0, 2.0, len(x)).astype(np.float32)
    y = y + rng.uniform(-2.0, 2.0, len(y)).astype(np.float32)
    keep = ((IF.outer_plan(x, y, p3, SEED) < -5.0)
            & (IF.lagoon_plan(x, y, p3, SEED) > 9.0))
    x = x[keep]; y = y[keep]
    z = IF.top_height(x, y, p3, SEED)
    ps = float(p3.get("plan_scale", 1.0)); hs = float(p3.get("height_scale", 1.0))
    pos = np.stack([x*ps, y*ps, z*hs - 0.8], 1).astype(np.float32)
    pos = pos[t3_void_keep_mask(pos)]
    n = len(pos)
    name = "GN_Veg_T3Tail"
    me = bpy.data.meshes.new(name)
    me.vertices.add(n); me.vertices.foreach_set("co", pos.ravel()); me.update()
    for attr, vals, typ in (("v_scale", T3_CROWN_SCALE*(0.55 + 0.38*rng.rand(n)), 'FLOAT'),
                            ("v_yaw", rng.rand(n)*2*math.pi, 'FLOAT'),
                            ("v_tilt", rng.rand(n)*0.06, 'FLOAT'),
                            ("v_tiltdir", rng.rand(n)*2*math.pi, 'FLOAT')):
        av = me.attributes.new(attr, typ, 'POINT')
        av.data.foreach_set("value", np.asarray(vals, np.float32).ravel())
    av = me.attributes.new("v_variant", 'INT', 'POINT')
    av.data.foreach_set("value", rng.randint(0, len(sources["broadleaf_a"]), n).astype(np.int32))
    ob = bpy.data.objects.new(name, me)
    BC.coll("09_VEGETATION_INSTANCES").objects.link(ob)
    mod = ob.modifiers.new("GN_T3Tail", 'NODES')
    mod.node_group = bpy.data.node_groups["GN_Instance_broadleaf_a"]
    print(f"  {n} T3 rear-crown instances", flush=True)
    return n


def make_t3_channel_canopy(sources):
    """Close the pale runway-like gap above the T3 entrance arch.

    The shared cameras keep a generous crown-free box around the arch facade.
    In the whole-island reference the same roof is forested almost to the dark
    channel opening, so add a compact T3-only grid on rock that is analytically
    outside the water void.
    """
    p3 = t3_variant_params()
    if p3.get("disable_arch", False):
        # With the bridge removed this is an open cleft. Populate only two narrow
        # rim bands on each side: they conceal the unnaturally bare clearance strip
        # while preserving an uninterrupted water aperture down the centre.
        rng = np.random.RandomState(SEED + 731)
        rows=[]
        for side in (-1.0, 1.0):
            for oi,off in enumerate((14.0, 19.0, 24.0)):
                yy=np.arange(-174.0+oi*1.2, 10.0, 3.8,dtype=np.float32)
                yy=yy+rng.uniform(-1.8,1.8,len(yy))
                xx=IF.channel_axis_at(yy,p3)+side*off+rng.uniform(-1.7,1.7,len(yy))
                keep=((IF.outer_plan(xx,yy,p3,SEED)<-4.0)
                      & (IF.lagoon_plan(xx,yy,p3,SEED)>5.0))
                zz=IF.top_height(xx[keep],yy[keep],p3,SEED)
                rows.append(np.stack([xx[keep],yy[keep],zz],1))
        pos=np.concatenate(rows,axis=0).astype(np.float32)
        ps=float(p3.get("plan_scale",1.0));hs=float(p3.get("height_scale",1.0))
        pos[:,0]*=ps;pos[:,1]*=ps;pos[:,2]=(pos[:,2]*hs-0.5)*T3_GEOMETRY_Z_SCALE
        n=len(pos);name="NOEXPORT_T3_ChannelRimCanopy"
        old=bpy.data.objects.get(name)
        if old is not None:
            me_old=old.data;bpy.data.objects.remove(old,do_unlink=True)
            if me_old.users==0:bpy.data.meshes.remove(me_old)
        me=bpy.data.meshes.new(name);me.vertices.add(n)
        me.vertices.foreach_set("co",pos.ravel());me.update()
        for attr,vals,typ in (("v_scale",T3_CROWN_SCALE*(0.86+0.34*rng.rand(n)),'FLOAT'),
                              ("v_yaw",rng.rand(n)*2*math.pi,'FLOAT'),
                              ("v_tilt",rng.rand(n)*0.04,'FLOAT'),
                              ("v_tiltdir",rng.rand(n)*2*math.pi,'FLOAT')):
            av=me.attributes.new(attr,typ,'POINT')
            av.data.foreach_set("value",np.asarray(vals,np.float32).ravel())
        av=me.attributes.new("v_variant",'INT','POINT')
        av.data.foreach_set("value",rng.randint(0,len(sources["broadleaf_a"]),n).astype(np.int32))
        ob=bpy.data.objects.new(name,me);BC.coll("09_VEGETATION_INSTANCES").objects.link(ob)
        mod=ob.modifiers.new("GN_T3ChannelRim",'NODES')
        mod.node_group=bpy.data.node_groups["GN_Instance_broadleaf_a"]
        print(f"  {n} T3 channel-rim instances (open sea cleft)")
        return n
    rng = np.random.RandomState(SEED + 731)
    xs = np.arange(-55.0, 55.1, 3.7, dtype=np.float32)
    ys = np.arange(-115.0, -24.9, 3.7, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    x = X.ravel() + rng.uniform(-1.1, 1.1, X.size)
    y = Y.ravel() + rng.uniform(-1.1, 1.1, Y.size)
    d_void, wch = IF.void_plan(x, y, p3, SEED)
    z = IF.top_height(x, y, p3, SEED)
    lcx, lcy = p3["lagoon_centre"]
    ang = np.degrees(np.arctan2(y-lcy, x-lcx))
    dang = np.abs((ang-p3["bowl_overhang_dir_deg"]+180.0) % 360.0 - 180.0)
    hw = 0.5*p3["bowl_overhang_width_deg"]
    in_arc = N.smoothstep(hw+20.0, hw-20.0, dang)
    bowl_k = p3["bowl_bank_k"] + (p3["bowl_overhang_k"]-p3["bowl_bank_k"])*in_arc
    expand = N.pwl(p3["bowl_expand"], z)*bowl_k
    k_ch = 1.0 - (1.0-p3["channel_expand_k"])*wch
    keep = ((IF.outer_plan(x, y, p3, SEED) < -4.0)
            & ((d_void-expand*k_ch) > 0.8))
    x=x[keep]; y=y[keep]; z=z[keep]
    ps=float(p3.get("plan_scale",1.0)); hs=float(p3.get("height_scale",1.0))
    pos=np.stack([x*ps,y*ps,z*hs-0.5],1).astype(np.float32)
    # The arch roof itself sits below the analytic plateau surface.  Add two
    # staggered side rows at its physical crown height so foliage closes over the
    # pale roof while the central water/dark-opening strip remains readable.
    manual=[]
    cam=bpy.data.objects.get("CAM_REF_07_ISLAND_TOPDOWN")
    if cam is not None:
        frame=cam.data.view_frame(scene=bpy.context.scene)
        # Image-space rows trace the visible pale roof exactly.  Intersect each
        # camera ray with the scaled roof plane, then store unscaled Z because all
        # T3 vegetation roots are transformed together below.
        screen_points=[(u,v) for v in (0.64,0.66,0.68,0.70,0.72,0.74,0.76,0.78)
                       for u in (0.49,0.51,0.53,0.55,0.57,0.59,0.61,0.63)]
        roof_z=40.0
        z_world=roof_z*T3_GEOMETRY_Z_SCALE
        rot=cam.rotation_euler.to_matrix()
        for u,v in screen_points:
            lx=frame[3].x+(frame[0].x-frame[3].x)*u
            ly=frame[0].y+(frame[1].y-frame[0].y)*v
            ray=rot@Vector((lx,ly,frame[0].z))
            tt=(z_world-cam.location.z)/ray.z
            hit=cam.location+ray*tt
            manual.append((hit.x+rng.uniform(-0.6,0.6),
                           hit.y+rng.uniform(-0.6,0.6),roof_z))
    manual_n=len(manual)
    pos=np.concatenate((pos,np.asarray(manual,np.float32)),axis=0)
    pos[:,2] *= T3_GEOMETRY_Z_SCALE
    n=len(pos); name="GN_Veg_T3ChannelRoof"
    me=bpy.data.meshes.new(name); me.vertices.add(n)
    me.vertices.foreach_set("co",pos.ravel()); me.update()
    scales=T3_CROWN_SCALE*(0.72+0.28*rng.rand(n))
    if manual_n:
        scales[-manual_n:]=1.35
    for attr,vals,typ in (("v_scale",scales,'FLOAT'),
                          ("v_yaw",rng.rand(n)*2*math.pi,'FLOAT'),
                          ("v_tilt",rng.rand(n)*0.05,'FLOAT'),
                          ("v_tiltdir",rng.rand(n)*2*math.pi,'FLOAT')):
        av=me.attributes.new(attr,typ,'POINT')
        av.data.foreach_set("value",np.asarray(vals,np.float32).ravel())
    av=me.attributes.new("v_variant",'INT','POINT')
    av.data.foreach_set("value",rng.randint(0,len(sources["broadleaf_a"]),n).astype(np.int32))
    ob=bpy.data.objects.new(name,me); BC.coll("09_VEGETATION_INSTANCES").objects.link(ob)
    mod=ob.modifiers.new("GN_T3ChannelRoof",'NODES')
    mod.node_group=bpy.data.node_groups["GN_Instance_broadleaf_a"]
    print(f"  {n} T3 channel-roof instances")
    return n


def build_instancer_nodegroup(name, variants):
    """One instancer per species.

    Variant meshes are referenced by Object Info nodes inside the group rather than
    through a Collection modifier input: in Blender 5.2 assigning a collection to a
    geometry-nodes Collection socket sends RNA pointer resolution into unbounded
    recursion on depsgraph evaluation, which hangs the save.
    """
    # Always rebuild. build_sources() recreates the source objects on every run, so a
    # cached group would still hold pointers to the deleted ones - they silently
    # become None and every instance renders empty.
    old = bpy.data.node_groups.get(name)
    if old:
        bpy.data.node_groups.remove(old)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ifc = ng.interface
    ifc.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ifc.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nt = ng.nodes
    gi = nt.new("NodeGroupInput"); gi.location = (-800, 0)
    go = nt.new("NodeGroupOutput"); go.location = (700, 0)
    join = nt.new("GeometryNodeJoinGeometry"); join.location = (-320, -320)
    for vi, v in enumerate(variants):
        oi = nt.new("GeometryNodeObjectInfo"); oi.location = (-560, -260 - vi*130)
        oi.transform_space = 'ORIGINAL'
        oi.inputs["Object"].default_value = v
        oi.inputs["As Instance"].default_value = True
        ng.links.new(oi.outputs["Geometry"], join.inputs["Geometry"])
    iop = nt.new("GeometryNodeInstanceOnPoints"); iop.location = (200, 0)
    # attributes
    def named(kind, aname, x, y):
        n = nt.new("GeometryNodeInputNamedAttribute"); n.location = (x, y)
        n.data_type = kind; n.inputs["Name"].default_value = aname
        return n
    a_scale = named('FLOAT', "v_scale", -560, 240)
    a_yaw = named('FLOAT', "v_yaw", -560, 140)
    a_tilt = named('FLOAT', "v_tilt", -560, 60)
    a_tdir = named('FLOAT', "v_tiltdir", -560, -20)
    a_var = named('INT', "v_variant", -560, -120)
    # rotation = tilt about an axis in plan, then yaw about Z
    axis = nt.new("ShaderNodeCombineXYZ"); axis.location = (-300, 60)
    sinn = nt.new("ShaderNodeMath"); sinn.location = (-460, -60); sinn.operation = 'SINE'
    cosn = nt.new("ShaderNodeMath"); cosn.location = (-460, -140); cosn.operation = 'COSINE'
    ng.links.new(a_tdir.outputs["Attribute"], sinn.inputs[0])
    ng.links.new(a_tdir.outputs["Attribute"], cosn.inputs[0])
    ng.links.new(sinn.outputs[0], axis.inputs["X"])
    neg = nt.new("ShaderNodeMath"); neg.location = (-300, -140); neg.operation = 'MULTIPLY'
    neg.inputs[1].default_value = -1.0
    ng.links.new(cosn.outputs[0], neg.inputs[0])
    ng.links.new(neg.outputs[0], axis.inputs["Y"])
    aa = nt.new("FunctionNodeAxisAngleToRotation"); aa.location = (-120, 60)
    ng.links.new(axis.outputs["Vector"], aa.inputs["Axis"])
    ng.links.new(a_tilt.outputs["Attribute"], aa.inputs["Angle"])
    yawv = nt.new("ShaderNodeCombineXYZ"); yawv.location = (-300, 200)
    ng.links.new(a_yaw.outputs["Attribute"], yawv.inputs["Z"])
    ye = nt.new("FunctionNodeEulerToRotation"); ye.location = (-120, 200)
    ng.links.new(yawv.outputs["Vector"], ye.inputs["Euler"])
    rmul = nt.new("FunctionNodeRotateRotation"); rmul.location = (30, 130)
    ng.links.new(aa.outputs[0], rmul.inputs[0])
    ng.links.new(ye.outputs[0], rmul.inputs[1])
    ng.links.new(gi.outputs["Geometry"], iop.inputs["Points"])
    ng.links.new(join.outputs["Geometry"], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    ng.links.new(a_var.outputs["Attribute"], iop.inputs["Instance Index"])
    ng.links.new(rmul.outputs[0], iop.inputs["Rotation"])
    ng.links.new(a_scale.outputs["Attribute"], iop.inputs["Scale"])
    # Deliberately NOT realized: Cycles instances these cheaply, and realizing
    # ~27k plants would expand to millions of triangles in the .blend.
    ng.links.new(iop.outputs["Instances"], go.inputs["Geometry"])
    return ng


def export_transforms(placements):
    out = os.path.join(ROOT, "exports/foliage")
    os.makedirs(out, exist_ok=True)
    # This directory used to accumulate species removed from the approved base
    # world (notably the legacy palms). A runtime build must be a snapshot, not a
    # merge with whatever a previous camera-tuning pass happened to leave behind.
    for stale in glob.glob(os.path.join(out, "*.csv")):
        os.remove(stale)
    manifest = {}
    for key, d in placements.items():
        rows = ["x,y,z,yaw_deg,tilt_deg,tilt_dir_deg,scale"]
        for i in range(len(d["pos"])):
            p = d["pos"][i]
            rows.append(f"{p[0]:.3f},{p[1]:.3f},{p[2]:.3f},"
                        f"{math.degrees(d['yaw'][i]):.2f},{math.degrees(d['tilt'][i]):.2f},"
                        f"{math.degrees(d['tilt_dir'][i]):.2f},{d['scale'][i]:.4f}")
        p = os.path.join(out, f"{key}.csv")
        open(p, "w").write("\n".join(rows))
        manifest[key] = dict(
            count=len(d["pos"]),
            csv=f"exports/foliage/{key}.csv",
            source_prefix=f"SM_Veg_{key}_",
            placement_kind="foliage",
            coordinate_space="world_metres",
        )
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w"), indent=2)
    print("  exported foliage transforms ->", os.path.relpath(out, ROOT), flush=True)
    return manifest


if __name__ == "__main__":
    t0 = time.time()
    print("[veg] building source assets", flush=True)
    sources, _ = build_sources()
    print("[veg] scattering", flush=True)
    pl = scatter(sources)
    print("[veg] canopy (plan grid)", flush=True)
    pl.update(scatter_canopy(A.variant))
    print("[veg] instancing", flush=True)
    total = make_instance_systems(pl, sources, A.variant, A.runtime)
    if A.variant == "t3":
        total += make_t3_channel_canopy(sources)
    elif not A.runtime:
        total += make_t4_foreground(sources)
    if A.export: export_transforms(pl)
    if A.save:
        target = "Island_T3.blend" if A.variant == "t3" else "Island_Master.blend"
        BC.save_blend(os.path.join(ROOT, "blender", target))
    print(f"VEGETATION_DONE {total} instances in {time.time()-t0:.1f}s", flush=True)
