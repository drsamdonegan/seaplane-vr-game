"""What is the cove camera actually looking at?

The cove render shows a smooth tan expanse filling the top of frame -- no bedding, no karst,
trees standing on it with hard shadow discs -- where the reference shows an overhanging
limestone wall. The wall_lit / wall_shade sample boxes have been reading that surface all
along (luma 56.8 before the exposure lift, 87.1 after), so every wall gate has been measuring
whatever this is rather than the wall.

Guessing which surface it is has already cost this project several cycles on other defects,
so this asks the engine directly: rebuild the cove camera exactly as render_shots.py does,
fire a fan of rays through the frame, and report the actor, component and MATERIAL each one
hits, plus the distance. A material name is the whole answer -- limestone means the wall is
there and its shading is broken; sand or plateau means the camera is aimed at the wrong body.
"""
import json
import math
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "diag_cove_rays_result.json")
LEVEL = "/Game/Generated/UnityIsland/Maps/L_UnityIsland"

res = {"errors": [], "hits": []}
try:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
    world = unreal.EditorLevelLibrary.get_editor_world()

    # Same source render_shots.cfg() reads, so the camera here IS the render camera.
    cfg_path = os.path.join(HERE, "..", "..", "exports", "unity", "config_echo.json")
    conf = {}
    if os.path.exists(cfg_path):
        conf = json.load(open(cfg_path))
    cove = conf.get("cove", {})
    rim_h = float(cove.get("rimHeightM", 112.0))
    pool_r = float(cove.get("poolRadiusM", 53.6))
    bearing = float(conf.get("camp", {}).get("beachBearingDeg", 20.0))
    br = math.radians(bearing)
    bx, bz = math.sin(br), math.cos(br)
    res["cove"] = {"rim_h": rim_h, "pool_r": pool_r, "beach_bearing": bearing}

    # Exactly render_shots.py's cove camera, in UE centimetres.
    pos = unreal.Vector(-bx * pool_r * 0.55 * 100.0, -bz * pool_r * 0.55 * 100.0, 3.0 * 100.0)
    tgt = unreal.Vector(bx * pool_r * 1.02 * 100.0, bz * pool_r * 1.02 * 100.0, 2.0 * 100.0)
    res["camera"] = {"pos_m": [pos.x / 100, pos.y / 100, pos.z / 100],
                     "target_m": [tgt.x / 100, tgt.y / 100, tgt.z / 100]}

    fwd = (tgt - pos)
    fwd = fwd / max(1e-6, math.sqrt(fwd.x ** 2 + fwd.y ** 2 + fwd.z ** 2))
    right = unreal.Vector(-fwd.y, fwd.x, 0.0)
    rl = max(1e-6, math.sqrt(right.x ** 2 + right.y ** 2))
    right = unreal.Vector(right.x / rl, right.y / rl, 0.0)

    # FOV 88 horizontal, 16:9 -> ~57 vertical. Fan across the frame in normalised screen units.
    hfov, vfov = math.radians(88.0), math.radians(57.0)
    probes = []
    for name, sx, sy in (("centre", 0.0, 0.0),
                         ("upper-centre", 0.0, 0.30), ("top-centre", 0.0, 0.45),
                         ("upper-left", -0.35, 0.30), ("upper-right", 0.35, 0.30),
                         ("mid-left", -0.35, 0.0), ("mid-right", 0.35, 0.0),
                         ("lower-centre", 0.0, -0.25), ("bottom", 0.0, -0.42)):
        ax, ay = sx * hfov, sy * vfov
        d = unreal.Vector(
            fwd.x * math.cos(ax) + right.x * math.sin(ax),
            fwd.y * math.cos(ax) + right.y * math.sin(ax),
            fwd.z)
        d = unreal.Vector(d.x, d.y, d.z + math.tan(ay) * 1.0)
        n = max(1e-6, math.sqrt(d.x ** 2 + d.y ** 2 + d.z ** 2))
        probes.append((name, sx, sy, unreal.Vector(d.x / n, d.y / n, d.z / n)))

    for name, sx, sy, d in probes:
        end = unreal.Vector(pos.x + d.x * 300000.0, pos.y + d.y * 300000.0, pos.z + d.z * 300000.0)
        hit = unreal.SystemLibrary.line_trace_single(
            world, pos, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
            unreal.DrawDebugTrace.NONE, True)
        rec = {"probe": name, "screen": [sx, sy]}
        ok = False
        try:
            ok = bool(hit[0]) if isinstance(hit, tuple) else bool(hit)
        except Exception:
            ok = False
        hr = hit[1] if isinstance(hit, tuple) and len(hit) > 1 else hit
        if not ok or hr is None:
            rec["hit"] = None
        else:
            try:
                comp = hr.get_editor_property("component")
                loc = hr.get_editor_property("location")
                dist = math.sqrt((loc.x - pos.x) ** 2 + (loc.y - pos.y) ** 2 + (loc.z - pos.z) ** 2)
                rec["distance_m"] = round(dist / 100.0, 1)
                rec["hit_z_m"] = round(loc.z / 100.0, 1)
                if comp is not None:
                    owner = comp.get_owner()
                    rec["actor"] = owner.get_actor_label() if owner else None
                    rec["component"] = comp.get_name()
                    mats = []
                    try:
                        for i in range(comp.get_num_materials()):
                            mi = comp.get_material(i)
                            mats.append(mi.get_name() if mi else None)
                    except Exception as e:
                        mats = ["ERR " + str(e)[:50]]
                    rec["materials"] = mats
                    try:
                        sm = comp.get_editor_property("static_mesh")
                        rec["mesh"] = sm.get_name() if sm else None
                    except Exception:
                        pass
            except Exception as e:
                rec["error"] = str(e)[:150]
        res["hits"].append(rec)

    res["ok"] = True
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1500])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[diag-cove-rays] wrote " + RESULT)
