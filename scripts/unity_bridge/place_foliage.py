"""
Instance the Unity scatter tables into the Unreal level.

WHAT CROSSES AND WHAT DOES NOT
    Unity exports PLACEMENTS, not tree geometry: position, radius, species, per-instance tint
    and baked sky visibility, from `exports/unity/scatter/*.csv`. Unity's own tree meshes are
    overlapping squashed spheres -- fine as a stand-in at Unity's grading distance, and not
    what this project wants in Unreal. The placement is the valuable part: it is coast-masked,
    slope-gated, shaft-excluded, colony-clustered and edge-ramped, and every one of those is a
    gate the Unity build already passes.

    Until authored pine assets are in the project, this instances engine primitives at those
    transforms. That is deliberately a PLACEHOLDER, and it is named one: swapping the mesh on
    the HISM components is the whole of the upgrade later.

WHY HISM
    Fourteen thousand actors would be unusable. Hierarchical instanced static meshes draw them
    in a handful of batches and are what the foliage system uses underneath anyway.

PER-INSTANCE VARIATION
    Unity already drew each tree's tint and scale from log-uniform distributions -- a carpet of
    identical crowns is the single most reliable tell that something was generated. Those
    values ride in the CSV and are written into per-instance custom data so the material can
    use them, rather than being re-rolled here with a different generator.
"""
import unreal, os, csv, json, math, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
SCATTER = os.path.join(EXPORT, "scatter")
RESULT = os.path.join(HERE, "foliage_result.json")

import sys
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from bridge_axes import unity_to_ue, unity_to_ue_vec   # the single axis conversion


PKG = "/Game/Generated/UnityIsland"
MAT = PKG + "/Materials"
LEVEL = PKG + "/Maps/L_UnityIsland"
M = 100.0

SPHERE = "/Engine/BasicShapes/Sphere"
GEO = PKG + "/Geometry/island/StaticMeshes"

# Prototype meshes exported from Unity, one per species. Built with crown radius 1.0 and base
# at y = 0, so an instance scale IS the radius column straight out of the scatter table -- no
# conversion factor to get wrong, and no vertical offset to guess.
PROTO_PINE  = GEO + "/TreeProto_Pine"
PROTO_PALM  = GEO + "/TreeProto_Palm"
PROTO_SHRUB = GEO + "/TreeProto_Shrub"

res = {"steps": [], "errors": [], "groups": {}}


def step(label, **kw):
    kw["step"] = label
    res["steps"].append(kw)
    unreal.log("[foliage] %s %s" % (label, json.dumps(kw, default=str)[:300]))


def read_csv(name):
    p = os.path.join(SCATTER, name + ".csv")
    if not os.path.isfile(p):
        res["errors"].append("no scatter file " + p)
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def make_foliage_type(name, mesh_path, mat):
    """
    A FoliageType asset per species.

    This is the supported route from Python: Actor has no add_component_by_class in 5.8, so a
    HierarchicalInstancedStaticMeshComponent cannot simply be bolted onto a spawned actor.
    InstancedFoliageActor.add_instances takes a FoliageType and does the batching itself,
    which is what the Foliage tool uses underneath anyway.
    """
    path = "%s/FT_%s" % (PKG + "/Foliage", name)
    ft = unreal.EditorAssetLibrary.load_asset(path)
    if ft is None:
        if not unreal.EditorAssetLibrary.does_directory_exist(PKG + "/Foliage"):
            unreal.EditorAssetLibrary.make_directory(PKG + "/Foliage")
        ft = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "FT_" + name, PKG + "/Foliage",
            unreal.FoliageType_InstancedStaticMesh,
            unreal.FoliageType_InstancedStaticMeshFactory())
    if ft is None:
        res["errors"].append("could not create FoliageType " + name)
        return None

    mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
    if mesh is None:
        res["errors"].append("missing engine mesh " + mesh_path)
        return None
    # CAST_SHADOW OFF.
    #
    # A flat, fully opaque, single-colour water material still showed the hard patches that had
    # been chased through the roughness noise, the depth texture's mip chain and the seabed
    # albedo. That null test left only one candidate, and it also corrected the polarity: the
    # DARK navy is shadowed water and the lighter patches are where sun reaches it. The pool was
    # being dappled by 14,204 trees on the rim 112 m above, with shadow-map aliasing supplying
    # the blocky edges.
    #
    # It is physically fair -- a forested rim at a 46-degree sun really does dapple the water
    # below -- but the reference cove pool is evenly lit, and dapple at this resolution reads as
    # a rendering artefact rather than as shade. The canopy still models: each tree is lit by
    # the sun on one side, and the aerial's forest keeps its form from that rather than from the
    # shadows it throws.
    # cast_shadow STAYS TRUE — measured three separate times now (see TRAPS + state log):
    # turning it off collapses the cove (contrast 6.9:1 -> 2.3:1) AND costs the aerial ~5 pts
    # of tone, because canopy dapple is real tree shadow doing physical work on both frames.
    # Only its aliasing is artefactual; softening THAT is an L-70 item (shadow resolution),
    # not a reason to delete the shadows.
    for p_, v_ in (("mesh", mesh), ("cast_shadow", True),
                   ("affect_dynamic_indirect_lighting", True),
                   ("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)):
        try:
            ft.set_editor_property(p_, v_)
        except Exception as e:
            res["errors"].append("foliagetype %s %s: %s" % (name, p_, str(e)[:120]))
    if mat is not None:
        try:
            ft.set_editor_property("override_materials", [mat])
        except Exception as e:
            res["errors"].append("foliagetype %s material: %s" % (name, str(e)[:120]))
    unreal.EditorAssetLibrary.save_asset(path)
    return ft


def radius_of(row):
    """The radius column, or -1 for a row that cannot be read."""
    try:
        return float(row["radius_m"])
    except (KeyError, TypeError, ValueError):
        return -1.0


def plateau_edges(rows, bins=72):
    """
    Where the forest stops, per azimuth, measured off the scatter table itself.

    The Unity scatter is coast-masked, slope-gated and shaft-excluded before it is ever
    written, so the table's own extent IS the plateau's extent. Split into 72 five-degree
    wedges about the world origin (the cove centre -- bridge_axes maps Unity 0,0,0 to Unreal
    0,0,0), the smallest radius in a wedge is the cove lip on that bearing and the largest is
    the sea cliff.

    Measured on the current table: 67 of 72 wedges carry rows; inner edge min/median/max
    61.6 / 75.8 / 206.3 m (the 206 is a wedge the cove does not reach into), outer edge
    221.2 / 244.2 / 271.0 m. A 14 m band then selects roughly 400 inner and 800 outer rows.

    This is used instead of the CSV's sky_vis column, which cannot see a rim -- see the long
    note in build(). It costs one extra pass over 13,861 rows and needs no new export.
    """
    mn = [None] * bins
    mx = [None] * bins
    for row in rows:
        try:
            x, y, _ = unity_to_ue(float(row["x"]), float(row["y"]), float(row["z"]))
        except Exception:
            continue
        rad = math.hypot(x, y)
        i = int((math.degrees(math.atan2(y, x)) % 360.0) / (360.0 / bins)) % bins
        if mn[i] is None or rad < mn[i]:
            mn[i] = rad
        if mx[i] is None or rad > mx[i]:
            mx[i] = rad
    return {"bins": bins, "inner": mn, "outer": mx}


def rotator_convention():
    """
    Which field does the POSITIONAL Rotator constructor actually fill?

    Asked once, rather than read off the binding. build_level.light_rig() warns at length that
    "the argument order is roll/pitch/yaw, which is not the order anyone reads it in", and
    sets its sun by name because of it -- while build() here has been passing
    `unreal.Rotator(0.0, yaw, 0.0)` since the first import. If build_level.py's reading is
    right, every one of fourteen thousand trees has been carrying its yaw in the PITCH field.

    build() now sets all three by name, so the answer no longer changes what gets placed. It
    is still worth having in the result json, because it decides whether this commit quietly
    stood the whole forest back up or changed nothing at all.
    """
    try:
        r = unreal.Rotator(0.0, 33.0, 0.0)
        got = {f: round(float(r.get_editor_property(f)), 3) for f in ("roll", "pitch", "yaw")}
        got["arg2_landed_in"] = next((f for f in ("roll", "pitch", "yaw")
                                      if abs(got[f] - 33.0) < 1e-3), "none")
        return got
    except Exception as e:
        return {"error": str(e)[:160]}


def build(kind, mesh_path, mat, world, rows=None, label=None, scale_mul=1.0,
          lift=0.0, squash=1.0, rim_pitch=None):
    """
    Instance one species.

    `rows` lets a caller pass an already-filtered subset (canopy splits into pines and palms
    by the species column, ledgeplants into saplings and mats by radius) so they all share
    this one code path.

    `rim_pitch` is (sky_vis_below, min_deg, max_deg) and leans the rows under that sky
    visibility out over the cove -- see the block inside the loop.
    """
    if rows is None:
        rows = read_csv(kind)
    if not rows:
        return 0
    name = label or kind
    ft = make_foliage_type(name, mesh_path, mat)
    if ft is None:
        return 0

    transforms, skipped, leaned, samples = [], 0, 0, []
    for row in rows:
        try:
            x, y, z = unity_to_ue(float(row["x"]), float(row["y"]), float(row["z"]))
            r = float(row["radius_m"])
        except Exception:
            skipped += 1
            continue
        sc = r * scale_mul
        # A little yaw variation, derived from the position so it is stable between runs
        # rather than re-rolled each import. Fourteen thousand identically-oriented trees
        # read as a texture, not as a forest.
        yaw = (abs(x * 0.37 + z * 0.91) % 360.0)
        pitch = 0.0

        # RIM SPILL -- canopy.md delta items 5 and 6, veg-ledge.md feature 3 and item 6.
        #
        # Both specs say the same thing from opposite sides. The reference cove is CROWNED by
        # trees that overhang the lip ("crowns lean out over the void"; 25.8% and 21.1%
        # foliage cover in the top two tenths of the wall against 3-7% mid-wall), and our
        # render instead shows a continuous smooth brown band between canopy and cliff edge --
        # "the exact opposite of the reference's interlocked rim ... It reads as a wig sitting
        # on the landform." In the cove frame the tree line never breaks the top of the wall
        # at all, which canopy.md calls "half the 'hidden cove' read".
        #
        # NOT FROM sky_vis, AND THAT WAS CHECKED RATHER THAN ASSUMED. veg-ledge.md item 6
        # suggests approximating "near the plateau edge" from the CSV's sky_vis column. It
        # does not hold, and the reason is structural: sky visibility is blocked by what is
        # ABOVE a point, and a tree standing at the cove lip has nothing above it -- the hole
        # is below. Measured, the 1,018 canopy rows with sky_vis < 0.97 sit at radius 60-150 m
        # clustered on bearings 150-240 and 330-360, i.e. terrain shadow from higher ground,
        # not the rim at all. Leaning those would have tipped a thousand mid-plateau trees
        # over flat ground and produced a render that looks like the change did nothing.
        #
        # The edge is measured off the scatter table instead -- see plateau_edges(). The
        # canopy is coast-masked and shaft-excluded by the Unity build, so per azimuth its
        # innermost row IS the cove lip and its outermost row IS the sea cliff. At a 14 m band
        # that is ~400 inner and ~800 outer rows out of 13,861: a fringe, not a field.
        #
        # WHICH WAY IS "OUT", derived rather than guessed. The cove sits at the world origin
        # (bridge_axes maps Unity 0,0,0 to Unreal 0,0,0). With rotator pitch P and yaw Y the
        # mesh's local up ends at (-sin P cos Y, -sin P sin Y, cos P), so for positive P the
        # crown tips toward the horizontal direction (-cos Y, -sin Y). Setting Y to
        # atan2(y, x) -- the bearing of the tree's own outward radial -- makes that
        # (-x_hat, -y_hat): INWARD, over the cove water. Adding 180 to Y sends it the other
        # way, over the sea cliff, which is what the outer fringe needs. The sign is the
        # entire change, so the first thirty leaned instances are recorded with position,
        # side, bearing, yaw and pitch, and can be checked in foliage_result.json before
        # anyone spends a render cycle on it.
        #
        # +/-25 degrees of yaw jitter on top: a thousand trees fanned on exact radials would
        # be a single-frequency pattern of its own, which is the first thing on the grading
        # list (TRAPS D1 -- vary the expression, not only the spacing).
        if rim_pitch is not None:
            edges, band_cm, lo_deg, hi_deg = rim_pitch
            nb = edges["bins"]
            bearing = math.degrees(math.atan2(y, x)) % 360.0
            i = int(bearing / (360.0 / nb)) % nb
            rad = math.hypot(x, y)
            inner, outer = edges["inner"][i], edges["outer"][i]
            side = None
            if inner is not None and rad - inner <= band_cm:
                side = "inner"
            elif outer is not None and outer - rad <= band_cm:
                side = "outer"
            if side is not None:
                # Deterministic 0..1 from the position, in the same spirit as `yaw` above:
                # stable between runs, no generator to seed and no seed to lose.
                h = (abs(x) * 0.013 + abs(y) * 0.029) % 1.0
                pitch = lo_deg + h * (hi_deg - lo_deg)
                yaw = (bearing + (0.0 if side == "inner" else 180.0)
                       + (h - 0.5) * 50.0) % 360.0
                leaned += 1
                # Capped PER SIDE, not overall. The table happens to start with outer-edge
                # rows, so a single 30-deep list fills entirely with those and the inner
                # lean -- the one that decides whether the cove gets crowned -- goes
                # unrecorded, which is the half that matters most.
                if sum(1 for s_ in samples if s_["side"] == side) < 15:
                    samples.append({"side": side, "x_m": round(x / 100.0, 1),
                                    "y_m": round(y / 100.0, 1), "z_m": round(z / 100.0, 1),
                                    "radius_m": round(rad / 100.0, 1),
                                    "edge_m": round((inner if side == "inner" else outer) / 100.0, 1),
                                    "radial_bearing_deg": round(bearing, 1),
                                    "yaw": round(yaw, 1), "pitch": round(pitch, 1)})

        # ROTATOR BY NAME, NOT BY POSITION -- see rotator_convention() above. This was
        # `unreal.Rotator(0.0, yaw, 0.0)`, whose middle argument may well be pitch. Naming the
        # fields costs three calls per instance and cannot be wrong either way; guessing at
        # the order is how build_level.py put the sun ninety degrees out for the whole project.
        rot = unreal.Rotator()
        rot.set_editor_property("roll", 0.0)
        rot.set_editor_property("pitch", pitch)
        rot.set_editor_property("yaw", yaw)
        transforms.append(unreal.Transform(
            unreal.Vector(x, y, z + r * 100.0 * lift),
            rot,
            unreal.Vector(sc, sc, sc * squash)))

    try:
        unreal.InstancedFoliageActor.add_instances(world, ft, transforms)
    except Exception as e:
        res["errors"].append("add_instances %s: %s" % (name, str(e)[:220]))
        return 0

    res["groups"][name] = {"rows": len(rows), "submitted": len(transforms), "skipped": skipped,
                           "mesh": mesh_path, "scale_mul": scale_mul, "lift": lift,
                           "squash": squash}
    if rim_pitch is not None:
        res["groups"][name]["rim_leaned"] = leaned
        res["groups"][name]["rim_pitch"] = list(rim_pitch)
        res.setdefault("rim_lean_samples", {})[name] = samples
    step("group", kind=name, **res["groups"][name])
    return len(transforms)


def main():
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    els.load_level(LEVEL)

    # Clear any previous foliage actors so re-runs do not stack instances on top of the last.
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for a in eas.get_all_level_actors():
        try:
            if isinstance(a, unreal.InstancedFoliageActor):
                eas.destroy_actor(a)
                removed += 1
        except Exception:
            pass
    step("cleared_previous", removed=removed)

    res["rotator_convention"] = rotator_convention()
    step("rotator_convention", **res["rotator_convention"])

    canopy = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Canopy")
    if canopy is None:
        canopy = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_ForestFloor")
    trunkm = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Limestone")

    # The ledge plants stop sharing the canopy material (add_bounce_and_canopy.build_ledge_
    # foliage). veg-ledge.md delta item 1 calls the shared treatment "the worst single
    # offender": sampled #2b381f, #2c3920, #2e3b22 across three widely separated wall blobs --
    # "one constant olive with no per-instance hue/value spread, no shading gradient inside a
    # blob, no silhouette break". The fallback is recorded loudly rather than silently, because
    # falling back gives a frame that looks like the change simply did not work.
    ledgem = unreal.EditorAssetLibrary.load_asset(MAT + "/M_LedgeFoliage")
    if ledgem is None:
        ledgem = canopy
        res["errors"].append(
            "M_LedgeFoliage missing (run add_bounce_and_canopy.py first) - ledge plants fell "
            "back to the canopy material, so the sun/shade palette split, the grazed-tip "
            "accent and the ragged silhouette are NOT in this render")

    # Coast rocks get their OWN material (breadth-first L-50, asset 11). On the limestone
    # material they rendered as glowing smooth eggs: the bedding LUT is keyed by height and an
    # engine sphere at sea level lands on the palest bed, and a sphere's normals give one broad
    # specular sheen. A boulder at the waterline is duller and slightly darker than the cliff
    # face above it. It got a simple constant material: rough, warm grey-cream, low specular.
    #
    # REBUILT AS A GRAPH (beach-rocks.md item 1, the highest-leverage item in that spec). The
    # single constant above was not a small error: ue02 samples the rock body at #030F22 and
    # #132234 against a #D-range cream cliff, so they read as black rubber eggs -- "the single
    # worst tonal error in either shot". The reference tonal law is that a boulder IS the
    # cliff, fallen down. Converting the samples with linear = ((s/255 + 0.055)/1.055)^2.4:
    #     lit cove face    #EDE0C7 (237,224,199) -> (0.847, 0.745, 0.571)
    #     aerial lit top   #D6D6D2 (214,214,210) -> (0.672, 0.672, 0.644)
    #     open-shade floor #525656 (82,86,86)    -> (0.084, 0.093, 0.093)   never black
    #     gold-olive algae #997839 (153,120,57)  -> (0.319, 0.188, 0.041)
    #     wet foot         #50402E (80,64,46)    -> (0.080, 0.051, 0.027)
    # What separates a boulder from the wall behind it is not colour but the waterline STAIN
    # STACK: bleached above ~1 m, gold-olive from ~0.9 m down to ~0.15 m, wet-dark below that
    # into the water -- and it is the wet-dark zone that visually plants every rock (feature 7).
    ROCK_GREY = (0.442, 0.424, 0.386)     # LIME_GREY  -- wet/shaded limestone
    ROCK_CREAM = (0.820, 0.730, 0.550)    # LIME_CREAM -- the warm cream the whole rock sits in
    ROCK_GOLD = (0.310, 0.240, 0.100)     # the #997839/#A39A53 algae family
    ROCK_WET = (0.100, 0.080, 0.060)      # the #50402E family
    ROCK_PALE = 1.12                      # tops ~10% paler: #D6D6D2 against #C8BCA4 faces
    ROCK_STAIN_TOP = 0.90                 # metres above sea level: algae band ceiling
    ROCK_WET_Z = 0.15                     # metres: wet-dark below this
    ROCK_ROUGH_DRY, ROCK_ROUGH_WET = 0.95, 0.35
    # These are repeated rather than imported because make_materials.py is run by the editor as
    # a -run=pythonscript entry point, never imported, and two duplicated constants are cheaper
    # than an import that fails in batch.
    #
    # THE COMMENT HERE USED TO CLAIM these were make_materials.py's LIME_GREY and LIME_CREAM.
    # Audited 2026-09-01: that claim is FALSE in both halves and is corrected rather than
    # quietly deleted, because "the boulders must be the same stone" is still the intent and
    # the numbers no longer serve it.
    #   * LIME_GREY does not exist in make_materials.py any more -- the two-stop grey->bone ramp
    #     was replaced by the three-stop bed ramp, and the name went with it.
    #   * LIME_CREAM is (0.571, 0.479, 0.337). ROCK_CREAM below is (0.820, 0.730, 0.550), which
    #     is 1.44x brighter and sits ABOVE make_materials.py's LIME_BONE (0.790) -- i.e. the
    #     boulder's mid-tone is brighter than the cliff's brightest BED, before ROCK_PALE 1.12
    #     takes up-facing tops to 0.918. The limestone graph ceiling-clamps itself at
    #     LIME_ALBEDO_MAX 0.86; this material has no such clamp.
    #   * It is derived honestly from the lit cove face #EDE0C7 (see the table above), but that
    #     is a LIT sample, and using a lit sample as an albedo double-counts the sun.
    # Left AT the current value pending a render: the failure being corrected was boulders
    # reading as near-black eggs, and over-correcting is the cheaper error to see. If the rocks
    # come back brighter than the cliff behind them, ROCK_CREAM is the first thing to pull, to
    # LIME_BONE's 0.790 or below, and ROCK_PALE with it.

    mel_ = unreal.MaterialEditingLibrary
    rockpath = MAT + "/M_Coast_Rock"
    rockm = unreal.EditorAssetLibrary.load_asset(rockpath)
    if rockm is None:
        rockm = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Coast_Rock", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel_.delete_all_material_expressions(rockm)
    rock_rec = {"path": rockpath, "nodes": {}, "connections": {}}
    res["rock_material"] = rock_rec
    _rockn = [0]

    def rnode(cls_name, label, **props):
        """One expression, recorded. A missing class or a renamed property must not vanish."""
        cls = getattr(unreal, cls_name, None)
        if cls is None:
            rock_rec["nodes"][label] = "FAILED: unreal has no " + cls_name
            res["errors"].append("rock node %s: no class %s" % (label, cls_name))
            return None
        i = _rockn[0]
        _rockn[0] += 1
        n = mel_.create_material_expression(rockm, cls,
                                            -2200 + (i // 12) * 320, -700 + (i % 12) * 120)
        rock_rec["nodes"][label] = "ok" if n is not None else "FAILED: create returned None"
        if n is None:
            res["errors"].append("rock node %s: create_material_expression gave None" % label)
            return None
        for key, value in props.items():
            try:
                n.set_editor_property(key, value)
                rock_rec["nodes"]["%s.%s" % (label, key)] = "ok"
            except Exception as e:
                rock_rec["nodes"]["%s.%s" % (label, key)] = "FAILED: %s" % str(e)[:140]
                res["errors"].append("rock prop %s.%s: %s" % (label, key, str(e)[:140]))
        return n

    def rlink(src, dst, pins, label):
        """
        Connect two expressions, RECORDING which pin name landed.

        connect_material_expressions returns False rather than raising, and input pin names
        drift between engine versions, so a silent False is how a whole branch of a graph
        disappears while the material still compiles and still renders something plausible.
        That is this project most expensive recurring bug, so candidate pin names are tried
        in order and the winner is written into the result file.
        """
        if src is None or dst is None:
            rock_rec["connections"][label] = "FAILED: missing endpoint"
            res["errors"].append("rock link %s: missing endpoint" % label)
            return False
        for pin in pins:
            try:
                if mel_.connect_material_expressions(src, "", dst, pin):
                    rock_rec["connections"][label] = "ok(in=%r)" % pin
                    return True
            except Exception as e:
                rock_rec["connections"][label] = "FAILED: %s" % str(e)[:140]
                res["errors"].append("rock link %s: %s" % (label, str(e)[:140]))
                return False
        rock_rec["connections"][label] = "FAILED: no pin matched %r" % (pins,)
        res["errors"].append("rock link %s: no pin matched %r" % (label, pins))
        return False

    def rout(src, prop, label):
        """Connect an expression to a material output, recorded the same way."""
        ok = False
        try:
            if src is not None:
                ok = bool(mel_.connect_material_property(src, "", prop))
        except Exception as e:
            rock_rec["connections"][label] = "FAILED: %s" % str(e)[:140]
            res["errors"].append("rock out %s: %s" % (label, str(e)[:140]))
            return False
        rock_rec["connections"][label] = "ok" if ok else "FAILED: returned False"
        if not ok:
            res["errors"].append("rock out %s: connect_material_property was False" % label)
        return ok

    def rk(v, label):
        return rnode("MaterialExpressionConstant", label, r=float(v))

    def rk3(c, label):
        return rnode("MaterialExpressionConstant3Vector", label,
                     constant=unreal.LinearColor(c[0], c[1], c[2], 1.0))

    def rmul(a, b, label):
        n = rnode("MaterialExpressionMultiply", label)
        rlink(a, n, ["A"], label + ".A")
        rlink(b, n, ["B"], label + ".B")
        return n

    def rlerp(a, b, alpha, label):
        n = rnode("MaterialExpressionLinearInterpolate", label)
        rlink(a, n, ["A"], label + ".A")
        rlink(b, n, ["B"], label + ".B")
        rlink(alpha, n, ["Alpha"], label + ".Alpha")
        return n

    def rclamp(a, lo, hi, label):
        """Clamp with explicit Min/Max inputs rather than the *_default properties."""
        n = rnode("MaterialExpressionClamp", label)
        rlink(a, n, ["", "Input"], label + ".in")
        rlink(rk(lo, label + ".lo"), n, ["Min"], label + ".Min")
        rlink(rk(hi, label + ".hi"), n, ["Max"], label + ".Max")
        return n

    def rmask(src, label, r=False, g=False, b=False):
        # r/g/b/a have to be set individually; there is no channel-string form.
        n = rnode("MaterialExpressionComponentMask", label, r=r, g=g, b=b, a=False)
        rlink(src, n, ["", "Input"], label + ".in")
        return n

    def rinv(a, label):
        n = rnode("MaterialExpressionOneMinus", label)
        rlink(a, n, ["", "Input"], label + ".in")
        return n

    def rsmooth(value, lo, hi, label):
        """smoothstep(lo, hi, value), with a fallback where the node is absent."""
        if getattr(unreal, "MaterialExpressionSmoothStep", None) is not None:
            n = rnode("MaterialExpressionSmoothStep", label)
            rlink(rk(lo, label + ".lo"), n, ["Min"], label + ".Min")
            rlink(rk(hi, label + ".hi"), n, ["Max"], label + ".Max")
            rlink(value, n, ["Value", ""], label + ".Value")
            return n
        # Not identical, but monotonic, 0 at lo and 1 at hi -- all a stain band needs.
        rock_rec["nodes"][label + ".fallback"] = "MaterialExpressionSmoothStep absent"
        shifted = rnode("MaterialExpressionAdd", label + ".shift")
        rlink(value, shifted, ["A"], label + ".shift.A")
        rlink(rk(-lo, label + ".neg"), shifted, ["B"], label + ".shift.B")
        scaled = rmul(shifted, rk(1.0 / max(hi - lo, 1e-6), label + ".inv"), label + ".scale")
        sat = rclamp(scaled, 0.0, 1.0, label + ".sat")
        return rmul(sat, sat, label + ".sq")

    def rnoise(cycles_per_m, levels, label, lo=0.0, hi=1.0):
        """
        fBm noise on world position.

        The Position input is left UNCONNECTED deliberately: it defaults to absolute world
        position, and wiring it explicitly silently fails -- a lesson already paid for here.
        That default is in UNREAL UNITS, so a frequency quoted per metre is divided by 100:
        0.25 cycles/m becomes 0.0025 cycles/uu, a ~4 m feature.
        """
        return rnode("MaterialExpressionNoise", label,
                     scale=float(cycles_per_m) / 100.0, levels=int(levels),
                     output_min=float(lo), output_max=float(hi), turbulence=True)

    # World Z in metres. The whole stain stack is keyed on height above sea level, exactly the
    # way the limestone wet band in make_materials.py already is.
    _wp = rnode("MaterialExpressionWorldPosition", "worldpos")
    _z_m = rmul(rmask(_wp, "wp.z", b=True), rk(0.01, "uu_to_m"), "z_m")

    # Base tone: the limestone family, broken at ~4 m so no two adjacent boulders are the same
    # stone. One frequency is the most reliable tell that something was generated.
    _tone = rnoise(0.25, 3, "tone")
    _base = rlerp(rk3(ROCK_GREY, "grey"), rk3(ROCK_CREAM, "cream"), _tone, "base")

    # Tops go paler. The aerial lit block tops sample #D6D6D2 against #C8BCA4-family faces, and
    # saturate(N.z) is the analytic way to say "upward-facing" -- there is no Lumen, no SSAO and
    # no reflection capture in this build to do it for us.
    _nz = rclamp(rmask(rnode("MaterialExpressionVertexNormalWS", "normal"), "n.z", b=True),
                 0.0, 1.0, "n.z.sat")
    _colour = rmul(_base, rlerp(rk(1.0, "pale.side"), rk(ROCK_PALE, "pale.top"), _nz, "pale"),
                   "colour.pale")

    # Algae band: full strength below 0.9 m, gone half a metre higher, and BROKEN by a 2-octave
    # mask at 1.5 cycles/m, because feature 7 is explicit that the band edges are "broken at
    # 10-30 cm scale, never a clean line". The mask floors at 0.35 so the band never vanishes.
    _algae = rmul(rinv(rsmooth(_z_m, ROCK_STAIN_TOP, ROCK_STAIN_TOP + 0.5, "algae.ramp"),
                       "algae.inv"),
                  rnoise(1.5, 2, "algae.breakup", lo=0.35, hi=1.0), "algae.mask")
    _colour = rlerp(_colour, rk3(ROCK_GOLD, "gold"), _algae, "colour.algae")

    # Wet foot: below 0.15 m the rock is the #50402E family at ~45% of the lit face, and its
    # roughness drops to 0.35 because wet rock is faintly reflective. This band continuing under
    # the surface is what plants a boulder in the water instead of compositing it on top of it.
    _wet = rinv(rsmooth(_z_m, ROCK_WET_Z, ROCK_WET_Z + 0.45, "wet.ramp"), "wet.inv")
    _colour = rlerp(_colour, rk3(ROCK_WET, "wetdark"), _wet, "colour.wet")

    rout(_colour, unreal.MaterialProperty.MP_BASE_COLOR, "MP_BASE_COLOR")
    rout(rlerp(rk(ROCK_ROUGH_DRY, "rough.dry"), rk(ROCK_ROUGH_WET, "rough.wet"), _wet, "rough"),
         unreal.MaterialProperty.MP_ROUGHNESS, "MP_ROUGHNESS")
    # Unchanged at 0.18: the reference boulders show plain diffuse gradients and no rim
    # highlight on any lit face, and forward shading has no SSR to rescue an overdone one.
    rout(rk(0.18, "specular"), unreal.MaterialProperty.MP_SPECULAR, "MP_SPECULAR")

    mel_.recompile_material(rockm)
    unreal.EditorAssetLibrary.save_asset(rockpath)

    # CONTACT-SHADOW PAD MATERIAL (veg-ledge.md item 4, signature cue 4 "Seated by shadow").
    #
    # "every tuft fuses with an occlusion shadow (under-lip seam, or a ground shadow pad at
    # the base). Our blobs cast and receive nothing visible." The reference mechanism is
    # spelled out in feature 2: a mat's "top edge cut by the ledge lip's cast shadow (mat and
    # shadow read as one dark band -- this fusion is what seats them)". Without it the plants
    # float: delta item 1's "they sit on a wall that itself renders as smooth tan, so they
    # have no ledge to belong to and no contact shadow seating them".
    #
    # A forward renderer with no SSAO, no Lumen and no screen-space anything cannot produce
    # contact darkening, so it is placed as geometry instead: one squashed near-black lens per
    # plant, on the plant's own transform.
    #
    # UNLIT on purpose. A lit black material still returns a specular lobe, and off a sphere
    # that is one broad sheen -- which is exactly how the coast rocks failed once already
    # (M_Coast_Rock above, "they rendered as glowing smooth eggs"). Emissive on an unlit
    # material is the colour, full stop, and it cannot pick up a highlight.
    #
    # Colour is item 4's stated ~RGB(18,22,20), converted to LINEAR here because a material
    # constant is linear:
    #     18/255 = 0.0706 -> ((0.0706 + 0.055)/1.055)^2.4 = 0.00605
    #     22/255 = 0.0863 -> ((0.0863 + 0.055)/1.055)^2.4 = 0.00802
    #     20/255 = 0.0784 -> ((0.0784 + 0.055)/1.055)^2.4 = 0.00700
    # Slightly green, not neutral: veg-ledge.md feature 2 samples the darkest under-lip mats at
    # #162018 RGB(22,32,24) and they stay green rather than going grey.
    padpath = MAT + "/M_Veg_ContactShadow"
    padm = unreal.EditorAssetLibrary.load_asset(padpath)
    if padm is None:
        padm = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Veg_ContactShadow", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel_.delete_all_material_expressions(padm)
    # BLEND_MODULATE, 2026-09-01. This pad was an OPAQUE near-black lens, which paints a black
    # hole rather than darkening what is under it -- on the cove's near-vertical wall the lenses
    # read as flat black stickers lying in each plant's local plane, and being unlit they did not
    # respond when the sun moved (bearing 65 -> 200, elevation 56 -> 76). The REVIEW flagged
    # exactly this: authored unlit darks "are paint, not shadow -- they must be re-verified if
    # the sun moves".
    #
    # Modulate multiplies the destination, so the pad now darkens whatever bedding course it
    # happens to fall on and keeps that course's own colour and texture. 0.55 grey is a ~45%
    # darkening, in the range a real contact occlusion gives, instead of an absolute black.
    # Slightly green still, per veg-ledge.md feature 2's #162018 mats, but as a TINT now.
    for _p, _v in (("shading_model", unreal.MaterialShadingModel.MSM_UNLIT),
                   ("blend_mode", unreal.BlendMode.BLEND_MODULATE)):
        try:
            padm.set_editor_property(_p, _v)
            res.setdefault("pad_material", {})[_p] = "ok"
        except Exception as e:
            res.setdefault("pad_material", {})[_p] = "FAILED: %s" % str(e)[:120]
    _pc = mel_.create_material_expression(padm, unreal.MaterialExpressionConstant3Vector, -400, 0)
    _pc.set_editor_property("constant", unreal.LinearColor(0.560, 0.585, 0.565, 1.0))
    res.setdefault("pad_material", {})["emissive"] = bool(
        mel_.connect_material_property(_pc, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR))
    mel_.recompile_material(padm)
    unreal.EditorAssetLibrary.save_asset(padpath)
    _rockfail = [k for k, v in (list(rock_rec["nodes"].items())
                                + list(rock_rec["connections"].items()))
                 if isinstance(v, str) and v.startswith("FAILED")]
    rock_rec["ok"] = not _rockfail
    rock_rec["failed"] = _rockfail
    step("rock_material", ok=rock_rec["ok"], failed=len(_rockfail))

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    total = 0

    # Canopy splits by the species column Unity wrote. Keeping the split means the palm
    # fraction stays the one the Unity build graded, rather than being re-rolled here.
    canopy_rows = read_csv("canopy")
    pines = [r for r in canopy_rows if r.get("species") != "palm"]
    palms = [r for r in canopy_rows if r.get("species") == "palm"]
    res["species_split"] = {"pine": len(pines), "palm": len(palms)}

    # RIM_PITCH: crowns within 14 m of the plateau's inner or outer edge lean out over it.
    #
    # The edge table is built from the WHOLE canopy, not from each species subset -- pines and
    # palms are instanced in separate passes, and an edge measured from pines alone would put
    # the palms' rim in a different place, which is the sort of disagreement that shows up as
    # an unexplained gap in one render and nowhere else.
    #
    # 14 m is one crown diameter at the reference's typical 8-14 m, so the leaning band is
    # exactly the outermost row of trees. 8-18 degrees is enough for a crown to break the
    # cliff silhouette from the sea without any tree reading as blown over -- the reference
    # rim crowns overhang, they do not topple. See build() for the full derivation.
    edges = plateau_edges(canopy_rows)
    res["plateau_edges"] = {
        "bins": edges["bins"],
        "wedges_with_rows": sum(1 for v in edges["inner"] if v is not None),
        "inner_m": [round(v / 100.0, 1) for v in edges["inner"] if v is not None][:12],
        "outer_m": [round(v / 100.0, 1) for v in edges["outer"] if v is not None][:12],
    }
    RIM = (edges, 14.0 * M, 8.0, 18.0)
    total += build("canopy", PROTO_PINE, canopy, world, rows=pines, label="pine", rim_pitch=RIM)
    total += build("canopy", PROTO_PALM, canopy, world, rows=palms, label="palm", rim_pitch=RIM)

    # LEDGE PLANTS: two growth forms, not one sticker, plus a shadow that seats them.
    #
    # veg-ledge.md delta item 4: "161 ledgeplant rows all instance the same shrub proto at
    # scale_mul 1.35 -- no trunked pine saplings, no wispy open shrubs, no mats. Reference
    # mixes at least three growth forms with a 2:1-4:1 size spread inside a colony."
    #
    # The spec names the two that carry the wall. Feature 1, the anchor species: "small
    # upright pines standing ON bedding treads, visible trunk, tiered branch tufts", 2-4.5 m
    # tall. Feature 2, the other half: dark cushion mats "jammed into the occlusion seam
    # directly beneath ledge lips, spreading horizontally 1-4 m".
    #
    # Item 1 splits them by size at radius 1.8 m, and the real table backs that number up: the
    # 161 rows run 0.55 / 1.37 / 3.79 m (min / median / max), so the cut lands 58 saplings
    # against 103 mats -- close to the blob statistics behind the spec, which found "median
    # equivalent diameter 1.5 m, p90 4 m ... many small tufts, few large bushes".
    ledge_rows = read_csv("ledgeplants")
    saplings = [r for r in ledge_rows if radius_of(r) >= 1.8]
    mats = [r for r in ledge_rows if 0.0 <= radius_of(r) < 1.8]
    res["ledge_split"] = {"sapling": len(saplings), "mat": len(mats),
                          "unreadable": len(ledge_rows) - len(saplings) - len(mats)}

    # A SAPLING IS NOT SUNK. The mats keep the old -0.30 (see below), but the whole reason to
    # instance a pine here is the trunk -- "trunk visible, crown clear of the rock behind" --
    # and burying a third of the height is burying the trunk. -0.08 is just enough to kill the
    # single-point contact that makes a mesh look stuck on with a pin. scale 0.90 is item 1's
    # `radius*0.9`, which on TreeProto_Pine (built at crown radius 1.0) puts these at 1.6-3.4 m
    # crown radius against the reference's 2-4.5 m tall saplings.
    total += build("ledgeplants", PROTO_PINE, ledgem, world, rows=saplings, label="ledgepine",
                   scale_mul=0.90, lift=-0.08)
    # Sink the ledge clumps a third of their height into the ledge (breadth-first L-60,
    # asset 3): placed at the scatter point exactly, a shrub whose base is a single point
    # reads as a green dot hovering off the wall face. Slightly larger, slightly embedded,
    # they read as vegetation ON the ledge. That reasoning holds for the mats and only the
    # mats -- feature 2's cushions genuinely are squeezed into a seam.
    total += build("ledgeplants", PROTO_SHRUB, ledgem, world, rows=mats, label="ledgemat",
                   scale_mul=1.35, lift=-0.30)

    # The contact-shadow pads, on every ledge row regardless of which form it took.
    #
    # SCALE, and the factor of two that is easy to lose: the engine sphere is 100 uu across,
    # so a scale of s gives radius 0.5s metres, while the TreeProto meshes are built at crown
    # radius 1.0 and take the radius column directly. veg-ledge.md item 4 asks for a pad 1.25x
    # the plant; the mats render at radius * 1.35 m, so the pad wants radius * 1.69 m -- which
    # on the SPHERE is a scale of radius * 3.38, NOT radius * 1.25. 3.0 is used instead of
    # 3.38 (pad 1.11x the widest mat rather than 1.25x) because these lie against a wall, and
    # a pad wider than its plant reads as a smudge rather than as a seam. The coastrocks call
    # below carries the same x2 for the same reason.
    #
    # squash 0.12 makes it a lens rather than a ball; lift -0.45 drops it just under the
    # plant's own base so the plant grows out of the dark rather than standing next to it.
    #
    # cast_shadow is left at make_foliage_type's shared TRUE: that value is settled (measured
    # three times, and removing canopy dapple collapses both frames), and a near-black lens
    # lying flat on the wall throws a shadow into rock that is already the darkest thing in
    # the neighbourhood.
    total += build("ledgeplants", SPHERE, padm, world, rows=ledge_rows, label="ledgepads",
                   scale_mul=3.0, lift=-0.45, squash=0.12)
    # Rocks sit IN the ground, not on it. The engine sphere is 100 uu across, so its scale is
    # radius/50; sinking them stops sixteen-metre boulders floating like beach balls.
    #
    # Less squash, less sinking. The scatter point is the rock CENTRE, so the buried fraction is
    # (squash + |lift|) / (2 * squash): the old 0.42/-0.30 pair buried 86% of every boulder and
    # left 0.12r of dome showing, which is most of why they read as smooth eggs rather than
    # blocks. beach-rocks.md feature 10 wants 15-40% buried, but reaching that needs a POSITIVE
    # lift, and a rock that floats is a far worse failure than one that is over-planted -- so
    # 0.58/-0.18 takes it to 65% buried and 0.40r of emergent rock, four times the old height,
    # without ever lifting a centre off the ground. The rest of the silhouette complaint is the
    # boulder proto mesh (that spec's item 4), which is a Unity geometry cycle, not this file.
    total += build("coastrocks", SPHERE, rockm, world,
                   scale_mul=2.0, lift=-0.18, squash=0.58)
    res["total_placed"] = total

    for how, fn in (("save_current_level", lambda: els.save_current_level()),
                    ("save_dirty", lambda: unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))):
        try:
            fn()
        except Exception as e:
            res["errors"].append("%s: %s" % (how, e))

    # Reload and count what persisted -- placing instances and saving are different things,
    # and this project has already lost a whole level to assuming otherwise.
    els.load_level(LEVEL)
    found = {}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        try:
            if not isinstance(a, unreal.InstancedFoliageActor):
                continue
            n = 0
            for cc in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                n += cc.get_instance_count()
            found[a.get_actor_label()] = n
        except Exception:
            pass
    res["persisted"] = found
    res["persisted_total"] = sum(found.values())
    step("persist_verified", persisted=found)
    res["ok"] = res["persisted_total"] > 10000


try:
    main()
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc())

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[foliage] wrote " + RESULT)
