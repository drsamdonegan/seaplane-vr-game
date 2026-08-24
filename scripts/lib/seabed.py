"""Beach, lagoon floor, entrance-channel floor, shallow shelf and deep seabed.

One continuous heightfield mesh, so there is never a seam or a hole between
the beach and the water.  Trimmed to the island's plan footprint on export.
"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import noise as N
from params import P as _P, SEED
import island_field as IF


def height(X, Y, P, seed):
    lc = P["lagoon_centre"]; lr = P["lagoon_radii"]
    bx, by = P["beach_centre"]

    # --- outer seabed: shallow turquoise shelf -> deep ocean ------------------
    r = np.sqrt((X - P["outer_centre"][0])**2 + (Y - P["outer_centre"][1])**2)
    z = P["shelf_z"] + (P["deep_z"] - P["shelf_z"]) * N.smoothstep(
        P["shelf_radius"], P["deep_radius"], r)
    # Rise toward the island's shoreline, but never break the surface: the outer
    # seabed must stay submerged or it renders as an emergent apron around the island.
    # Measured from the COASTLINE, not from a circle - a circular apron puts the
    # shallows tens of metres offshore on the island's narrow axes and right against
    # the rock on its wide ones, which reads as a pale halo instead of a surf line.
    d_coast = IF.outer_plan(X, Y, P, seed)          # negative inside the coastline
    rise = N.smoothstep(P["surf_reach"], 0.0, d_coast)
    z = z + (P["surf_shore_z"] - P["shelf_z"]) * rise

    # --- lagoon floor: deepens toward the rear-left --------------------------
    # Same combined lagoon+alcove field the island is cut with, so the floor and
    # the rock rim can never disagree about where the water is.
    lagf = IF.lagoon_plan(X, Y, P, seed) - 4.0
    inlag = N.smoothstep(2.0, -6.0, lagf)      # steep rim, not a wide pale shelf
    tx, ty = P["lagoon_floor_tilt"]
    tilt = ((X - lc[0])*tx + (Y - lc[1])*ty) / max(lr)
    zl = P["lagoon_floor_z"] * np.clip(0.45 + 0.55*N.smoothstep(-1.0, 1.0, tilt), 0, 1)
    z = z*(1-inlag) + zl*inlag

    # --- entrance channel floor ---------------------------------------------
    ch, _ = IF.channel_field(X, Y, P)
    inch = N.smoothstep(6.0, -14.0, ch)
    z = z*(1-inch) + P["channel_floor_z"]*inch

    # --- crescent beach on the rear-right inner shore ------------------------
    # Measured INWARD from the lagoon rim, so the beach is a band hugging the
    # shore rather than a dome filling the basin.
    u = np.clip(-lagf, 0.0, None) / max(P["beach_width"], 1e-3)
    # A radial gate around beach_centre instead of an angular sector: the shoreline
    # now includes the alcove, and an angle measured from the lagoon centre sweeps
    # across it unevenly.
    dbc = np.sqrt((X - bx)**2 + (Y - by)**2)
    arc = N.smoothstep(P["beach_reach"], P["beach_reach"]*0.30, dbc)
    # gate on the rim itself as well as on the inward distance, otherwise the
    # sand keeps its full height everywhere OUTSIDE the lagoon (u stays 0 there)
    # and floods the whole rear of the island.
    near_rim = N.smoothstep(5.0, -1.0, lagf)
    cres = arc * near_rim * N.smoothstep(1.25, 0.12, u)
    # A real beach: dry sand from the cliff foot out to ~0.6 of the band, a damp
    # slope to the waterline at ~1.0, then shelving into the shallows.
    zb = P["beach_back_z"]*(1.0 - N.smoothstep(0.60, 1.05, u)) \
         - 8.5*N.smoothstep(1.02, 2.15, u)
    z = z*(1-cres) + zb*cres

    # --- natural variation ---------------------------------------------------
    # Reef relief on the shallow shelf. The references show the water around the
    # island mottled with dark coral heads and pale sand, never a smooth pale ring;
    # baking the relief into the seabed puts that variation into the water's depth
    # grade for free.
    z = z + 0.9*N.fbm2(X, Y, 0.030, 4, seed=seed+91) * N.smoothstep(-1.0, -9.0, z)
    z = z + 3.2*N.fbm2(X, Y, 0.055, 4, seed=seed+96) * N.smoothstep(-3.0, -15.0, z)
    z = z - 2.0*np.clip(N.ridged2(X, Y, 0.10, 3, seed=seed+97), 0, 1)**2 \
          * N.smoothstep(-4.0, -16.0, z)
    z = z + 0.30*N.fbm2(X, Y, 0.115, 3, seed=seed+92)
    z = z + 0.16*N.fbm2(X, Y, 0.42, 2, seed=seed+93) * N.smoothstep(-6.0, 1.0, z)
    return z.astype(np.float32)


def build(P=None, seed=SEED, cell=1.4, half=250.0):
    P = dict(_P if P is None else P)
    ps = float(P.get("plan_scale", 1.0)); hs = float(P.get("height_scale", 1.0))
    cy = P["outer_centre"][1]*ps
    xs = np.arange(-half, half+cell, cell, np.float32)
    ys = np.arange(cy-half, cy+half+cell, cell, np.float32)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z = height(X/ps, Y/ps, P, seed) * hs
    nx, ny = len(xs), len(ys)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(np.float32)
    i = np.arange(nx-1)[:, None]*ny + np.arange(ny-1)[None, :]
    a = i.ravel(); b = a+1; c = a+ny; d = c+1
    faces = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)]).astype(np.int32)
    return verts, faces, (nx, ny)


def masks(verts, P=None, seed=SEED):
    """R=coarse/reef, G=algae, B=wetness/depth, A=sand."""
    P = dict(_P if P is None else P)
    ps = float(P.get("plan_scale", 1.0)); hs = float(P.get("height_scale", 1.0))
    x, y, z = verts[:, 0]/ps, verts[:, 1]/ps, verts[:, 2]/hs
    bx, by = P["beach_centre"]
    dbeach = np.sqrt((x-bx)**2 + (y-by)**2)
    # Clean sand belongs to the beach and its immediate shallows. Applying it to
    # every shallow vertex turned the whole lagoon rim into a pale ring that the
    # references do not have - they meet forest and rock directly at the waterline.
    A = np.clip(N.smoothstep(-6.0, 0.5, z)*N.smoothstep(74.0, 34.0, dbeach)*0.60
                + N.smoothstep(52.0, 16.0, dbeach)*N.smoothstep(-6.0, 2.0, z)*0.80, 0, 1)
    B = np.clip(N.smoothstep(2.6, -1.2, z), 0, 1)          # 1 = submerged
    R = np.clip(0.5 + 0.5*N.fbm2(x, y, 0.035, 4, seed=seed+94), 0, 1)
    G = np.clip(N.smoothstep(-2.0, -11.0, z)*(0.35+0.65*np.clip(
        0.5+0.5*N.fbm2(x, y, 0.09, 3, seed=seed+95), 0, 1)), 0, 1)
    return R.astype(np.float32), G.astype(np.float32), B.astype(np.float32), A.astype(np.float32)
