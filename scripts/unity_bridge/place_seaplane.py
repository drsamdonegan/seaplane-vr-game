"""
Moor the flying boat off the sand.

MEASURE BEFORE PLACING
    The seaplane arrived as 22 separate static meshes, one per glTF primitive. There are two
    possibilities and they need opposite handling:

      shared origin  -- each part's vertices are already in aircraft space, so spawning all 22
                        at ONE transform reassembles the plane.
      local origins  -- each part is centred on itself, so spawning them together piles 22
                        components at the same point and produces a metal shrub.

    Which one it is, is a fact about the file, and guessing it costs a render cycle. So this
    reads the bounds of every part first and decides from the spread of their centres: parts
    that share an origin have centres scattered across the whole aircraft, while self-centred
    parts all have centres near zero. Both the decision and the evidence go in the result.

SITTING ON THE WATER
    The hull is dropped so the waterline sits at sea level rather than at the mesh origin: a
    flying boat resting exactly on z=0 floats like a decoy, too high by half its hull. The
    offset is taken from the assembled bounds, not from a guess.
"""
import unreal, os, sys, json, math, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from bridge_axes import unity_to_ue          # the ONE axis mapping; never re-derive it here

EXPORT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "exports", "unity")
RESULT = os.path.join(HERE, "seaplane_result.json")


def _cfg():
    p = os.path.join(EXPORT, "config_echo.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    return {}


CFG = _cfg()
HERO = "/Game/Generated/UnityIsland/Seaplane"   # written by import_seaplane.py
MAT = "/Game/Generated/UnityIsland/Materials"
LEVEL = "/Game/Generated/UnityIsland/Maps/L_UnityIsland"

res = {"errors": [], "parts": [], "decision": None}
mel = unreal.MaterialEditingLibrary
eas = unreal.EditorAssetLibrary


def parts():
    """
    Find the aircraft parts, and SAY what was found if they are not there.

    `EditorAssetLibrary.list_assets` returned an empty list for a directory holding 22 .uasset
    files on disk. The directory is not stale or misnamed -- the asset registry simply had not
    scanned it, because nothing in the level referenced it. The failure looked exactly like a
    wrong path, and a wrong path is what it would have been "fixed" as.
    So: scan the path first, then ask the registry directly, and record the raw listing either
    way. A discovery step that reports zero without reporting what it looked at is a step that
    costs a full render cycle to debug.
    """
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        ar.scan_paths_synchronous([HERO], True)
    except Exception as e:
        res["errors"].append("registry scan: %s" % str(e)[:140])

    names = []
    try:
        names = [str(p) for p in eas.list_assets(HERO, recursive=True)]
    except Exception as e:
        res["errors"].append("list_assets: %s" % str(e)[:140])

    if not names:
        try:
            ar = unreal.AssetRegistryHelpers.get_asset_registry()
            for d in ar.get_assets_by_path(HERO, recursive=True):
                names.append(str(d.get_editor_property("package_name")))
        except Exception as e:
            res["errors"].append("registry query: %s" % str(e)[:140])

    res["listing_count"] = len(names)
    res["listing_sample"] = names[:5]

    # FILTER BY TYPE, NOT BY NAME.
    #
    # The name filter is what caused the original miss: 22 assets called
    # SEAPLANE_part_N_primitive0_normal matched a "SEAPLANE_PART" prefix perfectly and were
    # every one of them a normal-map TEXTURE. isinstance is the only honest test of what a
    # thing is, and it costs a load either way.
    out = []
    for p in names:
        a = eas.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            out.append((p.split("/")[-1].split(".")[0], a))
    return sorted(out, key=lambda t: t[0])


def build_red():
    """A single red hull material. The reference aircraft is one saturated crimson."""
    path = MAT + "/M_Seaplane_Red"
    m = eas.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Seaplane_Red", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)

    def n(cls, x, y):
        return mel.create_material_expression(m, cls, x, y)

    # Painted metal: a strong red, fairly smooth, zero metallic. Paint is a dielectric layer
    # over metal, and metallic=1 would tint the specular highlight red as well, which reads as
    # coloured foil rather than as a painted hull.
    col = n(unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(0.412, 0.043, 0.035, 1.0))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)

    r = n(unreal.MaterialExpressionConstant, -400, 160)
    r.set_editor_property("r", 0.32)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)

    s = n(unreal.MaterialExpressionConstant, -400, 240)
    s.set_editor_property("r", 0.55)
    mel.connect_material_property(s, "", unreal.MaterialProperty.MP_SPECULAR)

    mel.recompile_material(m)
    eas.save_asset(path)
    res["material"] = path
    return m


try:
    # LOAD THE LEVEL FIRST. This is not defensive tidiness; skipping it destroyed the world.
    #
    # This script spawns actors and then saves. Without an explicit load it spawns into whatever
    # map the editor happened to open with -- an empty default one -- and `save_map` then writes
    # that empty world OVER L_UnityIsland. The island, the water, the sun, the sky and 14,204
    # foliage instances were replaced by 68 planks, and every check still passed, because the
    # script verified only the actors it had just added. Both renders came back pure black.
    #
    # A step that writes the level must first be certain WHICH level it is writing.
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
    ps = parts()
    res["part_count"] = len(ps)
    if not ps:
        raise RuntimeError("no SEAPLANE_part_* static meshes under " + HERO)

    centres, mins, maxs = [], [], []
    for name, sm in ps:
        b = sm.get_bounding_box()
        c = (b.min + b.max) * 0.5
        centres.append(c)
        mins.append(b.min)
        maxs.append(b.max)
        res["parts"].append({"name": name,
                             "centre": [round(c.x, 1), round(c.y, 1), round(c.z, 1)],
                             "size_cm": round(float((b.max - b.min).length()), 1)})

    # The discriminator: how far the part centres sit from the origin, against how big a part
    # typically is. Shared-origin parts are scattered across the whole aircraft; self-centred
    # parts all sit near zero.
    spread = max(max(abs(c.x) for c in centres),
                 max(abs(c.y) for c in centres),
                 max(abs(c.z) for c in centres))
    typical = sorted(float((maxs[i] - mins[i]).length()) for i in range(len(ps)))[len(ps) // 2]
    shared = spread > typical * 0.75
    res["spread_cm"] = round(float(spread), 1)
    res["typical_part_cm"] = round(typical, 1)
    res["decision"] = "shared_origin" if shared else "local_origins"

    if not shared:
        # An honest failure rather than a metal shrub. Reassembling self-centred parts needs
        # the source node transforms, which these .uassets do not carry -- they would have to
        # come back out of the glb.
        res["ok"] = False
        res["errors"].append(
            "parts are self-centred (spread %.0f cm vs typical part %.0f cm); reassembly needs "
            "the glTF node transforms, which this asset does not carry" % (spread, typical))
        raise SystemExit

    lo = unreal.Vector(min(v.x for v in mins), min(v.y for v in mins), min(v.z for v in mins))
    hi = unreal.Vector(max(v.x for v in maxs), max(v.y for v in maxs), max(v.z for v in maxs))
    size = hi - lo
    res["assembled_size_m"] = [round(size.x / 100, 2), round(size.y / 100, 2), round(size.z / 100, 2)]

    # Scaled to a real flying-boat span of about 12 m rather than trusting the export units.
    span_cm = max(size.x, size.y)
    scale = (12.0 * 100.0) / span_cm if span_cm > 1.0 else 1.0
    res["scale"] = round(scale, 4)

    # Moored off the sand inside the cove.
    #
    # Every number here comes from IslandConfig via config_echo.json, not from taste. The
    # config already carries seaplaneMooringDistanceM, seaplaneYawDeg, seaplaneDraughtM and
    # beachBearingDeg -- a hard-coded position would be exactly the "no literals in builders"
    # violation this project forbids, and would also silently stop tracking the beach if the
    # cove were ever resized.
    cove = CFG.get("cove", {})
    camp = CFG.get("camp", {})
    pool_r = float(cove.get("poolRadiusM", 53.6))
    bearing = math.radians(float(camp.get("beachBearingDeg", 20.0)))
    moor_in = float(camp.get("seaplaneMooringDistanceM", 13.0))
    draught = float(camp.get("seaplaneDraughtM", 0.55))
    yaw = float(camp.get("seaplaneYawDeg", 168.0))

    # Unity bearings: x = sin(bearing), z = cos(bearing); mooring sits `moor_in` metres in
    # from the waterline, toward the middle of the pool.
    r = pool_r - moor_in
    ux, uz = math.sin(bearing) * r, math.cos(bearing) * r
    ex, ey, ez = unity_to_ue(ux, 0.0, uz)
    res["mooring_unity_m"] = [round(ux, 2), round(uz, 2)]

    # Sit it in the water rather than on it: the hull bottom goes `draught` metres under.
    hull_bottom = lo.z * scale
    loc = unreal.Vector(ex, ey, -hull_bottom - draught * 100.0)
    rot = unreal.Rotator(0.0, 0.0, yaw)

    # Remove a previous moor before adding another, or every run adds a second aeroplane.
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label().startswith("Seaplane"):
            unreal.EditorLevelLibrary.destroy_actor(a)

    # ONE StaticMeshActor PER PART, all at the same transform.
    #
    # Not one Actor carrying 22 StaticMeshComponents, which is the obvious shape and does not
    # work: UE 5.8 exposes no add_component_by_class to Python, so a component constructed and
    # attached from a script is not a real registered component of the actor -- `place_foliage`
    # hit this already and its comment is why this was caught before a render rather than after.
    #
    # Because every part's vertices are already in aircraft space, applying the SAME transform
    # to each part assembles and orients the whole aeroplane. The parts move together because
    # they share a transform, not because they share a parent.
    red = build_red()
    attached = 0
    for name, sm in ps:
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
        a.set_actor_label("Seaplane_%s" % name)
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc is None:
            res["errors"].append("no StaticMeshComponent on spawned actor for " + name)
            continue
        smc.set_editor_property("static_mesh", sm)
        # NATIVE MATERIALS, not the flat red (breadth-first L-50, asset 9). The Interchange
        # import brought the aircraft's own 22 material instances and 66 textures in alongside
        # the meshes, and the flat-red override was throwing them away -- the single biggest
        # placeholder left in the cove frame. Override only where a slot is genuinely empty.
        native = sm.get_material(0) if sm.get_num_sections(0) > 0 else None
        if native is None:
            smc.set_material(0, red)
        res.setdefault("part_materials", {})[name] = native.get_name() if native else "FALLBACK_red"
        try:
            smc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        except Exception:
            pass
        attached += 1

    res["attached"] = attached
    res["location"] = [loc.x, loc.y, round(loc.z, 1)]

    # Save the way this project has PROVEN saves work here.
    #
    # A single save_current_level() is not enough and does not report that it was not enough:
    # this script's first run built 55 planks and 10 piles, then reloaded the level and found
    # ZERO of them, with no error anywhere. build_level.py already carries the working shape --
    # three save calls and a reload against a FIXED level path -- and copying it exactly is the
    # point, rather than inventing a fourth variant that fails in a fourth way.
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world = unreal.EditorLevelLibrary.get_editor_world()
    saved = {}
    for how, fn in (
        ("save_current_level", lambda: els.save_current_level()),
        ("save_map", lambda: unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)),
        ("save_dirty_packages",
         lambda: unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)),
    ):
        try:
            fn()
            saved[how] = "ok"
        except Exception as e:
            saved[how] = "FAILED: %s" % str(e)[:140]
    res["saved"] = saved

    els.load_level(LEVEL)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    labels = [a.get_actor_label() for a in actors]
    found = [a for a in actors if a.get_actor_label().startswith("Seaplane")]
    res["persisted"] = len(found)
    # Count the ones that actually carry a mesh: an actor that persisted with an empty mesh
    # slot draws nothing and would otherwise be counted as a success.
    withmesh = 0
    for a in found:
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c is not None and c.get_editor_property("static_mesh") is not None:
            withmesh += 1
    res["persisted_with_mesh"] = withmesh

    # Verify the WORLD survived, not just the thing this script added.
    #
    # place_camp reported ok=True while holding the only 68 actors left in the level: it counted
    # its own planks and never asked whether the island was still there. A step that can destroy
    # the scene must prove the scene still exists.
    survivors = [n for n in ("SM_Cliffs", "SM_Plateau", "SM_Seabed", "SM_Water", "Sun", "SkyDome")
                 if n in labels]
    res["world_intact"] = survivors
    if len(survivors) < 6:
        res["errors"].append(
            "level is missing %s after this step - the world was overwritten"
            % [n for n in ("SM_Cliffs", "SM_Plateau", "SM_Seabed", "SM_Water", "Sun", "SkyDome")
               if n not in labels])
    res["ok"] = (attached == len(ps) and withmesh == len(ps)
                 and len(survivors) == 6)
except SystemExit:
    pass
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1200])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[seaplane] wrote " + RESULT)
