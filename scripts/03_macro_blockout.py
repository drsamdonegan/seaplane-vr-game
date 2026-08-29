#!/usr/bin/env python3
"""Phase 4/5/6/7: build the island solid + seabed as .npz for Blender.

Usage:  python3 scripts/03_macro_blockout.py [blockout|working|final]
"""
import os, sys, time, json
import numpy as np

try:
    import scipy  # noqa: F401 -- preflight before the expensive field build
    import skimage  # noqa: F401 -- marching-cubes backend
except ImportError as error:
    raise SystemExit(
        "Missing geometry dependency. Run "
        "`python -m pip install -r requirements-runtime.txt` before rebuilding: "
        f"{error}"
    ) from error

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from params import P, SEED, t3_variant_params
from island_field import IslandField
import meshio, seabed

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "blender/export")

QUALITY = {"blockout": P["voxel_blockout"], "working": P["voxel_working"], "final": P["voxel_final"]}


def build_island(voxel, params=None):
    f = IslandField(P=P if params is None else params, voxel=voxel, seed=SEED)
    F = f.build()
    verts, faces = f.mesh(F)
    nrm = meshio.vertex_normals(verts, faces)
    R, _, B, A = f.vertex_masks(verts)
    G = f.vertex_moss(verts, nrm)
    cav = f.vertex_cavity(F, verts, nrm)
    zoff = f.vertex_bed_phase(verts)
    sun = f.vertex_sun(F, verts, nrm)
    print(f"  cavity: mean {cav.mean():.3f} min {cav.min():.3f} "
          f"({(cav < 0.55).mean()*100:.1f}% of vertices in recess); "
          f"bed phase {zoff.min():.1f}..{zoff.max():.1f} m; "
          f"sun: {(sun > 0.6).mean()*100:.1f}% lit / {(sun < 0.2).mean()*100:.1f}% shadowed")
    # R = cavity, G = bed-phase offset in metres, B = sun visibility
    cavity = np.stack([cav, zoff, sun, np.ones_like(cav)], 1).astype(np.float32)
    return verts, faces, np.stack([R, G, B, A], 1).astype(np.float32), cavity


def main(quality="blockout"):
    voxel = QUALITY[quality]
    t0 = time.time()
    print(f"[island] quality={quality} voxel={voxel} m")
    v, f, col, cav = build_island(voxel)
    p1 = meshio.save_npz(os.path.join(OUT, f"island_{quality}.npz"), v, f,
                         colors=col, cavity=cav)
    print(f"[island] -> {os.path.relpath(p1, ROOT)}  {len(v)} v / {len(f)} tris")

    print("[seabed] building")
    sv, sf, dims = seabed.build(cell=1.4 if quality != "final" else 1.0)
    sR, sG, sB, sA = seabed.masks(sv)
    p2 = meshio.save_npz(os.path.join(OUT, f"seabed_{quality}.npz"), sv, sf,
                         colors=np.stack([sR, sG, sB, sA], 1), dims=np.array(dims))
    print(f"[seabed] -> {os.path.relpath(p2, ROOT)}  {len(sv)} v / {len(sf)} tris")

    # Isolated REF_06 alternate.  The canonical filenames above remain the only
    # geometry consumed by Unreal export; these explicitly named files are loaded
    # as hidden NOEXPORT objects by bootstrap and swapped only at render time.
    print("[t3-variant] building rear-left lagoon lobe")
    p3 = t3_variant_params()
    tv, tf, tcol, tcav = build_island(voxel, p3)
    tp1 = meshio.save_npz(os.path.join(OUT, f"island_t3_{quality}.npz"), tv, tf,
                          colors=tcol, cavity=tcav)
    print(f"[t3-variant island] -> {os.path.relpath(tp1, ROOT)}  "
          f"{len(tv)} v / {len(tf)} tris")

    tsv, tsf, tdims = seabed.build(P=p3, cell=1.4 if quality != "final" else 1.0)
    tsR, tsG, tsB, tsA = seabed.masks(tsv, P=p3)
    tp2 = meshio.save_npz(os.path.join(OUT, f"seabed_t3_{quality}.npz"), tsv, tsf,
                          colors=np.stack([tsR, tsG, tsB, tsA], 1),
                          dims=np.array(tdims))
    print(f"[t3-variant seabed] -> {os.path.relpath(tp2, ROOT)}  "
          f"{len(tsv)} v / {len(tsf)} tris")

    meta = dict(quality=quality, voxel=voxel, seed=SEED,
                island_verts=int(len(v)), island_tris=int(len(f)),
                seabed_verts=int(len(sv)), seabed_tris=int(len(sf)),
                t3_island_verts=int(len(tv)), t3_island_tris=int(len(tf)),
                t3_seabed_verts=int(len(tsv)), t3_seabed_tris=int(len(tsf)),
                island_bbox=[v.min(0).tolist(), v.max(0).tolist()],
                seconds=round(time.time()-t0, 1))
    with open(os.path.join(OUT, f"meta_{quality}.json"), "w") as fh:
        json.dump(meta, fh, indent=2)
    print(json.dumps(meta, indent=2))
    # Canonical success marker consumed by 39_rebuild.sh.  Emit it only after
    # all four geometry artifacts and their metadata have been written.
    print(f"FIELD_BUILD_DONE {quality} {len(v)} {len(tv)}", flush=True)


def build_t3_only(quality="final"):
    """Refresh only the disk-backed REF_06 variant after lobe iteration."""
    voxel = QUALITY[quality]
    t0 = time.time()
    p3 = t3_variant_params()
    print(f"[t3-variant-only] quality={quality} voxel={voxel} m")
    tv, tf, tcol, tcav = build_island(voxel, p3)
    tp1 = meshio.save_npz(os.path.join(OUT, f"island_t3_{quality}.npz"), tv, tf,
                          colors=tcol, cavity=tcav)
    print(f"[t3-variant island] -> {os.path.relpath(tp1, ROOT)}  "
          f"{len(tv)} v / {len(tf)} tris")
    tsv, tsf, tdims = seabed.build(P=p3, cell=1.4 if quality != "final" else 1.0)
    tsR, tsG, tsB, tsA = seabed.masks(tsv, P=p3)
    tp2 = meshio.save_npz(os.path.join(OUT, f"seabed_t3_{quality}.npz"), tsv, tsf,
                          colors=np.stack([tsR, tsG, tsB, tsA], 1),
                          dims=np.array(tdims))
    print(f"[t3-variant seabed] -> {os.path.relpath(tp2, ROOT)}  "
          f"{len(tsv)} v / {len(tsf)} tris")
    print(f"T3_VARIANT_BUILD_DONE {time.time()-t0:.1f}s")


def build_t3_seabed_only(quality="final"):
    """Refresh the fast T3 seabed/depth artifact without remeshing the cliffs."""
    p3 = t3_variant_params()
    cell = 1.4 if quality != "final" else 1.0
    tsv, tsf, tdims = seabed.build(P=p3, cell=cell)
    tsR, tsG, tsB, tsA = seabed.masks(tsv, P=p3)
    tp2 = meshio.save_npz(os.path.join(OUT, f"seabed_t3_{quality}.npz"), tsv, tsf,
                          colors=np.stack([tsR, tsG, tsB, tsA], 1),
                          dims=np.array(tdims))
    print(f"[t3-variant seabed] -> {os.path.relpath(tp2, ROOT)}  "
          f"{len(tsv)} v / {len(tsf)} tris")
    print("T3_SEABED_BUILD_DONE")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "blockout"
    if arg.startswith("t3-seabed-"):
        build_t3_seabed_only(arg[len("t3-seabed-"):])
    elif arg == "t3-seabed":
        build_t3_seabed_only("final")
    elif arg.startswith("t3-"):
        build_t3_only(arg[3:])
    else:
        main(arg)
