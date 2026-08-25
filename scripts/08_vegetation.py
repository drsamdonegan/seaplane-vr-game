"""Phase 9: build foliage source assets and scatter them with instancing.

blender -b blender/Island_Master.blend --python scripts/08_vegetation.py -- \
   [--samples 260000] [--save] [--export]
"""
import bpy, bmesh, os, sys, math, json, argparse, time
import numpy as np
from mathutils import Vector, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import foliage as FO
import scatter as SC
from params import P, SEED

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--samples", type=int, default=500000)
ap.add_argument("--save", action="store_true")
ap.add_argument("--export", action="store_true")
A = ap.parse_args(argv)

HS = P.get("height_scale", 1.0)

# name -> (generator, kwargs, thinning radius in metres, scale range)
SPECIES = [
    # Crown size is measured against REF_06: the island is 222 m across and reads
    # about 800 px there, so a reference crown of 30-45 px is 8-12 m wide. Trees
    # any larger merge into the "broccoli" mass that an earlier pass produced and
    # swallow the cliff line the references depend on.
    ("broadleaf_a",  FO.broadleaf,   dict(height=9.5,  clumps=16), 4.5,  (0.78, 1.18)),
    ("broadleaf_b",  FO.broadleaf,   dict(height=7.5,  clumps=14), 4.0,  (0.75, 1.16)),
    ("small_tree",   FO.small_tree,  dict(height=5.5),             3.2,  (0.70, 1.25)),
    ("shrub",        FO.shrub,       dict(height=2.1),             1.4,  (0.35, 0.85)),
    ("fern",         FO.fern,        dict(height=1.4),             1.2,  (0.35, 0.90)),
    ("vine",         FO.vine,        dict(length=5.5),             6.0,  (0.60, 1.70)),
    ("groundcover",  FO.groundcover, dict(size=1.2),               2.8,  (0.60, 1.70)),
    ("moss",         FO.moss_clump,  dict(size=0.8),               3.0,  (0.60, 1.80)),
    ("driftwood",    FO.driftwood,   dict(length=2.8),             4.5,  (0.70, 1.40)),
]
# how many variants of each, so nothing repeats visibly
VARIANTS = {"broadleaf_a": 6, "broadleaf_b": 6, "small_tree": 3,
            "shrub": 3, "fern": 3, "vine": 3,
            "groundcover": 2, "moss": 2, "driftwood": 2}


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
# No palms. All four photographic references are Mediterranean limestone with
# pine and holm oak; a palm seen from directly overhead reads as a bright green
# starburst, and two dozen of them were the most conspicuous non-reference
# object in the lagoon aerial.
PALMS = {}


def scatter_canopy():
    """Dense, continuous canopy on the plateau, plus palms as silhouette accents."""
    out = {}
    rng = np.random.RandomState(SEED + 4242)
    for key, (spacing, share) in CANOPY.items():
        pts = SC.plan_canopy_points(spacing, SEED + abs(hash(key)) % 5000)
        if not len(pts): continue
        density, palm_w, veg_ok = SC.plan_rules(pts, SEED)
        acc = rng.rand(len(pts)) < np.clip(density*share*2.6, 0, 1)
        p = pts[acc]
        if not len(p): continue
        s = 0.62 + 0.95*rng.rand(len(p))**1.2
        out[key] = dict(pos=p, scale=s, yaw=rng.rand(len(p))*2*math.pi,
                        tilt=rng.rand(len(p))*0.10, tilt_dir=rng.rand(len(p))*2*math.pi)
        print(f"  {key:14s} {len(p):6d} instances (plan grid {spacing} m)", flush=True)
    for key, (spacing, share) in PALMS.items():
        pts = SC.plan_canopy_points(spacing, SEED + 900 + abs(hash(key)) % 5000)
        if not len(pts): continue
        density, palm_w, veg_ok = SC.plan_rules(pts, SEED)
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
        sel = (rng.rand(len(wn)) < np.clip(wn*1.35 - 0.12, 0.0, 1.0))
        if not sel.any(): continue
        p = pos[sel]; n = nrm[sel]
        keep = SC.poisson_thin(p, rad[key], SEED + si*13)
        p = p[keep]; n = n[keep]
        if len(p) == 0: continue
        lo, hi = srange[key]
        s = lo + (hi-lo)*rng.rand(len(p))
        yaw = rng.rand(len(p))*2*math.pi
        # trees stand up; vines/moss/groundcover follow the surface
        if key in ("vine", "moss", "groundcover"):
            tilt = np.arccos(np.clip(n[:, 2], -1, 1))*0.85
        else:
            tilt = np.arccos(np.clip(n[:, 2], -1, 1))*0.22
        tilt_dir = np.arctan2(n[:, 1], n[:, 0])
        out[key] = dict(pos=p, scale=s, yaw=yaw, tilt=tilt, tilt_dir=tilt_dir)
        print(f"  {key:14s} {len(p):6d} instances", flush=True)
    return out


def make_instance_systems(placements, sources):
    BC.clear_collection("09_VEGETATION_INSTANCES")
    dst = BC.coll("09_VEGETATION_INSTANCES")
    total = 0
    for key, d in placements.items():
        variants = sources[key]
        # one point-cloud object per species; variants chosen per point
        n = len(d["pos"])
        me = bpy.data.meshes.new(f"GN_VegPoints_{key}")
        me.vertices.add(n)
        me.vertices.foreach_set("co", np.ascontiguousarray(d["pos"], np.float32).ravel())
        me.update()
        for attr, vals, typ in (("v_scale", d["scale"], 'FLOAT'),
                                ("v_yaw", d["yaw"], 'FLOAT'),
                                ("v_tilt", d["tilt"], 'FLOAT'),
                                ("v_tiltdir", d["tilt_dir"], 'FLOAT')):
            a = me.attributes.new(attr, typ, 'POINT')
            a.data.foreach_set("value", np.ascontiguousarray(vals, np.float32).ravel())
        vi = np.random.RandomState(SEED + hash(key) % 9973).randint(0, len(variants), n)
        a = me.attributes.new("v_variant", 'INT', 'POINT')
        a.data.foreach_set("value", np.ascontiguousarray(vi, np.int32).ravel())
        ob = bpy.data.objects.new(f"GN_Veg_{key}", me)
        dst.objects.link(ob)

        ng = build_instancer_nodegroup(f"GN_Instance_{key}", variants)
        mod = ob.modifiers.new(f"GN_{key}", 'NODES')
        mod.node_group = ng
        total += n
    print(f"  {total} total instances across {len(placements)} species", flush=True)
    return total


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
        manifest[key] = dict(count=len(d["pos"]), csv=f"exports/foliage/{key}.csv")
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
    pl.update(scatter_canopy())
    print("[veg] instancing", flush=True)
    total = make_instance_systems(pl, sources)
    if A.export: export_transforms(pl)
    if A.save: BC.save_blend(os.path.join(ROOT, "blender/Island_Master.blend"))
    print(f"VEGETATION_DONE {total} instances in {time.time()-t0:.1f}s", flush=True)
