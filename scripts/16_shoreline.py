"""Shoreline sea stacks and boulders - the white-surf rock fringe in REF_01/REF_06.

blender -b blender/Island_Master.blend --python scripts/16_shoreline.py -- \
    [--save] [--export] [--variant base|t3]
"""
import bpy, os, sys, math, json, argparse
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
import foliage as FO
import island_field as IF
import noise as N
import seabed as SB
from params import P as BASE_P, SEED, t3_variant_params

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--save", action="store_true")
ap.add_argument("--export", action="store_true")
ap.add_argument("--count", type=int, default=45)
ap.add_argument("--variant", choices=("base", "t3"), default="base")
A = ap.parse_args(argv)

# The T3 file uses a different outer plan and channel.  Its vegetation rebuild
# clears 08_VEGETATION_SOURCE (where the shoreline source meshes also live), so
# shoreline must be regenerated afterwards with the same variant parameters.
P = t3_variant_params() if A.variant == "t3" else BASE_P

VARIANTS = 5


def ring_points(n, seed):
    """Points just outside the coastline, at the waterline, where surf breaks."""
    ps, hs = P["plan_scale"], P["height_scale"]
    r = np.random.RandomState(seed)
    th = r.rand(n*4)*2*math.pi
    cx, cy = P["outer_centre"]
    # march outward from the centre to find the coastline along each ray
    rr = np.linspace(40.0, max(P["outer_radii"])*1.5, 240)
    X = cx + np.cos(th)[:, None]*rr[None, :]
    Y = cy + np.sin(th)[:, None]*rr[None, :]
    d = IF.outer_plan(X.ravel(), Y.ravel(), P, SEED).reshape(X.shape)
    idx = np.argmax(d > 0, axis=1)
    ok = (d > 0).any(axis=1)
    th = th[ok]; idx = idx[ok]
    base = rr[idx]
    # scatter in a band straddling the coast, biased seaward
    off = r.normal(4.0, 9.0, len(th))
    rad = base + off
    x = cx + np.cos(th)*rad
    y = cy + np.sin(th)*rad
    # keep only points where the field says "just outside the rock"
    dd = IF.outer_plan(x, y, P, SEED)
    keep = (dd > 0.5) & (dd < 11.0)
    x, y = x[keep], y[keep]
    # and not inside the entrance channel (the passage must stay clear)
    ch, _ = IF.channel_field(x, y, P)
    keep2 = ch > 3.0
    x, y = x[keep2], y[keep2]
    if len(x) > n:
        sel = np.random.RandomState(seed+1).choice(len(x), n, replace=False)
        x, y = x[sel], y[sel]
    bed = SB.height(x, y, P, SEED)
    z = np.clip(bed, -4.5, 1.0)
    return (np.stack([x*ps, y*ps, z*hs], 1).astype(np.float32),
            np.clip(-bed, 0, None).astype(np.float32))


def main():
    BC.ensure_collections()
    BC.clear_collection("07_ROCK_DEBRIS")
    BC.clear_collection("07_SHORELINE_SOURCE")
    dst = BC.coll("07_ROCK_DEBRIS")
    # Keep shoreline prototypes independent of vegetation prototypes.  The T3
    # vegetation pass deliberately clears 08_VEGETATION_SOURCE and previously
    # left GN_ShoreRocks with deleted Object Info targets.
    src = BC.coll("07_SHORELINE_SOURCE")
    rock = (bpy.data.materials.get("MAT_Rock_Shore")
            or bpy.data.materials.get("MAT_Limestone_Layered")
            or BC.clay_material("MAT_Rock_Debris"))
    # The old code advertised five variants but passed an empty list to the
    # instancer. That produced valid placement points with no renderable source
    # geometry. Runtime packaging treats that mismatch as a hard failure.
    variants = []
    for vi in range(VARIANTS):
        if vi % 2:
            source_ob = FO.boulder(
                f"SM_ShoreRock_{vi:02d}", seed=SEED + 1700 + vi * 31,
                size=2.8 + 0.35 * vi, mats=(rock,))
        else:
            source_ob = FO.sea_stack(
                f"SM_ShoreRock_{vi:02d}", seed=SEED + 1700 + vi * 31,
                height=4.2 + 0.55 * vi, mats=(rock,))
        src.objects.link(source_ob)
        source_ob.location = (0.0, 0.0, -3000.0)
        source_ob.hide_render = False
        source_ob.hide_viewport = True
        variants.append(source_ob)
    pos, depth = ring_points(A.count, SEED + 77)
    n = len(pos)
    rng = np.random.RandomState(SEED + 78)
    # bigger stacks in deeper water, pebbles on the shelf
    # These are shoreline rocks and small stacks, not headlands: the references show
    # them as a broken fringe a few metres high, not a boulder wall around the island.
    scale = np.clip(0.24 + depth*0.10, 0.22, 0.85) * (0.60 + 0.75*rng.rand(n))
    me = bpy.data.meshes.new("GN_ShorePoints")
    me.vertices.add(n)
    me.vertices.foreach_set("co", np.ascontiguousarray(pos, np.float32).ravel())
    me.update()
    for nm, vals, typ in (("v_scale", scale, 'FLOAT'),
                          ("v_yaw", rng.rand(n)*2*math.pi, 'FLOAT'),
                          ("v_tilt", rng.rand(n)*0.28, 'FLOAT'),
                          ("v_tiltdir", rng.rand(n)*2*math.pi, 'FLOAT')):
        a = me.attributes.new(nm, typ, 'POINT')
        a.data.foreach_set("value", np.ascontiguousarray(vals, np.float32).ravel())
    a = me.attributes.new("v_variant", 'INT', 'POINT')
    a.data.foreach_set("value", np.ascontiguousarray(rng.randint(0, VARIANTS, n), np.int32).ravel())
    ob = bpy.data.objects.new("GN_ShoreRocks", me)
    dst.objects.link(ob)

    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "veg", os.path.join(ROOT, "scripts/08_vegetation.py"))
    veg = importlib.util.module_from_spec(spec)
    sys.argv = [spec.origin]
    spec.loader.exec_module(veg)
    ng = veg.build_instancer_nodegroup("GN_Instance_shorerock", variants)
    mod = ob.modifiers.new("GN_shorerock", 'NODES')
    mod.node_group = ng
    print(f"  shoreline rocks: {n} instances, {VARIANTS} variants", flush=True)

    if A.export:
        out = os.path.join(ROOT, "exports/foliage")
        os.makedirs(out, exist_ok=True)
        rows = ["x,y,z,yaw_deg,tilt_deg,tilt_dir_deg,scale"]
        yaw = np.empty(n, np.float32); me.attributes["v_yaw"].data.foreach_get("value", yaw)
        for i in range(n):
            rows.append(f"{pos[i,0]:.3f},{pos[i,1]:.3f},{pos[i,2]:.3f},"
                        f"{math.degrees(yaw[i]):.2f},0.00,0.00,{scale[i]:.4f}")
        open(os.path.join(out, "shore_rocks.csv"), "w").write("\n".join(rows))
        manifest_path = os.path.join(out, "manifest.json")
        manifest = {}
        if os.path.isfile(manifest_path):
            with open(manifest_path) as fh:
                manifest = json.load(fh)
        manifest["shore_rocks"] = dict(
            count=n,
            csv="exports/foliage/shore_rocks.csv",
            source_prefix="SM_ShoreRock_",
            placement_kind="shoreline",
            coordinate_space="world_metres",
        )
        with open(manifest_path, "w") as fh:
            json.dump(manifest, fh, indent=2, sort_keys=True)
    if A.save:
        target = "Island_T3.blend" if A.variant == "t3" else "Island_Master.blend"
        BC.save_blend(os.path.join(ROOT, "blender", target))
    print("SHORELINE_DONE", n, flush=True)


if __name__ == "__main__":
    main()
