"""
The camp: a plank jetty running off the sand, and a ridge tent behind it.

WHY THESE ARE GENERATED AND NOT PLACED
    This project's first principle is that the scene is an output, not a document -- nothing is
    hand-placed, because a hand-placed prop cannot be regenerated when the landform moves and
    silently ends up floating or buried. So the jetty is built from its own dimensions, on the
    beach bearing the config already stores, and every plank's small deviation comes from a
    seeded RNG rather than from a nudge in the viewport.

    The randomness is the project's own discipline: never `random`, never wall-clock. This uses
    an explicit LCG seeded from the config seed, so two runs of the same config give the same
    jetty. A world that changes between runs cannot be graded, because a fix is indistinguishable
    from a reseed.

WHY THE PLANKS ARE NOT ALL THE SAME
    A jetty of identical planks at identical spacing reads as generated instantly -- it is the
    same corduroy tell the limestone bedding had to be rescued from, and the fix is the same:
    vary the EXPRESSION, not just the spacing. Each plank gets its own small yaw, its own gap,
    its own thickness and its own tone, drawn from ranges that are narrow enough to look like
    weathering rather than damage.
"""
import unreal, os, sys, json, math, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from bridge_axes import unity_to_ue

EXPORT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "exports", "unity")
RESULT = os.path.join(HERE, "camp_result.json")
MAT = "/Game/Generated/UnityIsland/Materials"
LEVEL = "/Game/Generated/UnityIsland/Maps/L_UnityIsland"
CUBE = "/Engine/BasicShapes/Cube"

res = {"errors": [], "built": {}}
mel = unreal.MaterialEditingLibrary
eas = unreal.EditorAssetLibrary


def cfg():
    p = os.path.join(EXPORT, "config_echo.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    return {}


CFG = cfg()


class Rng(object):
    """A small LCG. Deterministic, seeded from config -- never wall-clock, never `random`."""

    def __init__(self, seed):
        self.s = (int(seed) ^ 0x9E3779B9) & 0xFFFFFFFF

    def next(self):
        self.s = (1664525 * self.s + 1013904223) & 0xFFFFFFFF
        return self.s / 4294967296.0

    def range(self, lo, hi):
        return lo + (hi - lo) * self.next()


def simple_mat(name, colour, rough):
    """
    A constant-colour material, with both of its connections RECORDED.

    connect_material_property returns a bool instead of raising, so a drifted pin name produces
    a material that compiles and renders as the default grey rather than an error -- which is
    indistinguishable, in a render, from "the camp is the wrong colour". The palette below is
    the whole point of this step, so every connection is written into res["materials"][name]
    and a failure is pushed into res["errors"] where the harness reads it.
    """
    path = MAT + "/" + name
    rec = {"colour": [round(float(x), 4) for x in colour], "rough": float(rough)}
    res.setdefault("materials", {})[name] = rec
    m = eas.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, MAT, unreal.Material, unreal.MaterialFactoryNew())
        rec["action"] = "created"
    else:
        mel.delete_all_material_expressions(m)
        rec["action"] = "rebuilt"
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(colour[0], colour[1], colour[2], 1.0))
    rec["base_colour"] = bool(
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR))
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 160)
    r.set_editor_property("r", float(rough))
    rec["roughness"] = bool(
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS))
    mel.recompile_material(m)
    eas.save_asset(path)
    if not (rec["base_colour"] and rec["roughness"]):
        res["errors"].append("material %s has an unconnected pin: %s" % (name, rec))
    return m


def box(label, cube, mat, origin, local, size_cm, base_yaw, extra_yaw=0.0, roll=0.0):
    """
    One cube as its own StaticMeshActor, placed in WORLD space.

    Not a component attached to a parent actor, which is the obvious shape and does not work:
    UE 5.8 exposes no add_component_by_class to Python, so a component built and attached from a
    script never becomes a registered part of the actor. `place_foliage` hit this already and
    its comment is the reason this was caught before a render rather than after one.

    So the parenting is done by arithmetic instead: `local` is the offset along the jetty, and
    it is rotated by the jetty's own yaw to reach world space. The engine cube is 100 cm, so
    scale is simply size/100.
    """
    a = math.radians(base_yaw)
    wx = origin[0] + local[0] * math.cos(a) - local[1] * math.sin(a)
    wy = origin[1] + local[0] * math.sin(a) + local[1] * math.cos(a)
    wz = origin[2] + local[2]

    act = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(wx, wy, wz),
        unreal.Rotator(roll, 0.0, base_yaw + extra_yaw))
    act.set_actor_label(label)
    smc = act.get_component_by_class(unreal.StaticMeshComponent)
    if smc is None:
        res["errors"].append("no StaticMeshComponent for " + label)
        return None
    smc.set_editor_property("static_mesh", cube)
    smc.set_material(0, mat)
    try:
        smc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    except Exception:
        pass
    act.set_actor_scale3d(unreal.Vector(size_cm[0] / 100.0, size_cm[1] / 100.0,
                                        size_cm[2] / 100.0))
    return act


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
    cube = eas.load_asset(CUBE)
    if cube is None:
        raise RuntimeError("engine cube missing at " + CUBE)

    cove, camp = CFG.get("cove", {}), CFG.get("camp", {})
    pool_r = float(cove.get("poolRadiusM", 53.6))
    bearing = math.radians(float(camp.get("beachBearingDeg", 20.0)))
    seed = int(CFG.get("seed", 20240617))
    rng = Rng(seed)

    # The jetty runs from the sand out over the water, along the beach bearing, toward the
    # middle of the pool -- which is also where the aircraft is moored.
    # 23 m, not 15. Measured off the reference: the deck runs x288-700 = 412 px at the 18 px/m
    # the moored aircraft calibrates (735-950 px for a ~12 m wingspan). A 15 m jetty hugging a
    # distant shoreline is one of the three stacked reasons the camp contributed ZERO pixels to
    # either render; the other two (deck height and palette) are fixed below.
    JETTY_LEN, JETTY_W = 23.0, 1.9
    start_r = pool_r + 2.0                      # a little way up the dry sand
    bx, bz = math.sin(bearing), math.cos(bearing)
    # Unreal yaw for a structure pointing along the bearing. Derived from the mapped axes
    # rather than assumed: bearing 0 in Unity is +Z, which the bridge sends to -Y in Unreal.
    ex0, ey0, _ = unity_to_ue(bx * start_r, 0.0, bz * start_r)
    ex1, ey1, _ = unity_to_ue(bx * (start_r - JETTY_LEN), 0.0, bz * (start_r - JETTY_LEN))
    yaw = math.degrees(math.atan2(ey1 - ey0, ex1 - ex0))
    res["jetty_yaw"] = round(yaw, 1)

    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        lbl = a.get_actor_label()
        if lbl.startswith("Jetty") or lbl.startswith("Tent"):
            unreal.EditorLevelLibrary.destroy_actor(a)

    # THE PALETTE. The camp is a TWO-TONE statement and nothing in between: a bleached deck
    # over a near-black understructure. That is what makes a jetty read as wood at all, and the
    # old table had neither half of it -- four mid-dark browns around linear (0.116,0.076,0.044),
    # i.e. sRGB ~(96,79,62), which is dark-on-dark over dark water at any distance.
    #
    # The reference hexes, converted with linear = ((s/255 + 0.055)/1.055)^2.4:
    #     deck #e0c19a (224,193,154) -> (0.745, 0.533, 0.323)
    #          #f4e5cd (244,229,205) -> (0.905, 0.784, 0.610)   brightest, square-on to the sun
    #          #c7b79f (199,183,159) -> (0.571, 0.474, 0.347)   greyed-out plank
    #     stringer #060200 (6,2,0)   -> (0.002, 0.001, 0.000)
    #              #2c1a0d (44,26,13)-> (0.025, 0.010, 0.004)
    #     pile #2b1a0c (43,26,12)    -> (0.024, 0.010, 0.004)
    #          #553518 (85,53,24)    -> (0.091, 0.036, 0.009)   where it stands on lit sand
    # Those deck values are LIT, tone-mapped pixels, not albedo, so the deck is authored across
    # the albedo band camp.md derives from them -- (0.30,0.24,0.16) to (0.55,0.47,0.36). The
    # understructure hexes are already so dark that their linear values ARE usable as albedo.
    #
    # Six tones, not four: the reference reads 6-8 distinct plank values. They ALTERNATE warm
    # with grey-bleached, because feature 1 is explicit that brightness varies only about +-10%
    # while SATURATION varies more. Measured B/R in linear: warm #d1b189 = 0.250/0.638 = 0.39,
    # grey #c7b79f = 0.347/0.571 = 0.61. Varying value alone would give a corduroy of light and
    # dark boards -- the same one-frequency tell the limestone bedding had to be rescued from.
    DECKS = ((0.300, 0.240, 0.160),     # camp.md low end
             (0.335, 0.248, 0.140),     # warm      B/R 0.42
             (0.385, 0.325, 0.262),     # bleached  B/R 0.68
             (0.435, 0.325, 0.185),     # warm      B/R 0.43
             (0.490, 0.410, 0.310),     # bleached  B/R 0.63
             (0.550, 0.470, 0.360))     # camp.md high end, the #f4e5cd plank
    # Roughness 0.88: there is no specular streak anywhere along 400 px of reference deck under
    # a 60-degree sun, so the bright planks are diffuse bleach and not gloss.
    decks = [simple_mat("M_Camp_Wood_v%d" % i, c, 0.88) for i, c in enumerate(DECKS)]

    # Everything vertical goes DARKER, not lighter. Wet wood at the waterline, one step up for
    # wood standing on lit sand.
    wet_wood = simple_mat("M_Camp_Wood_Wet", (0.020, 0.012, 0.006), 0.90)
    dry_wood = simple_mat("M_Camp_Wood_Dry", (0.050, 0.030, 0.015), 0.88)
    # The board the plank gaps look down onto. Feature 2 measured the seams: luma drops from
    # ~235 to 171-198, "darker tan, NOT black" -- only the post stations reach 43-106. With
    # nothing under the planks every gap would be a void showing water or the near-black
    # stringer, which is the wrong reading in the wrong direction.
    bearer = simple_mat("M_Camp_Bearer", (0.150, 0.115, 0.078), 0.90)
    # End fascia: #795940 (121,89,64) -> linear (0.191,0.100,0.051); mid-value because it faces
    # the sun side, and the highest-contrast silhouette edge of the whole jetty.
    fascia = simple_mat("M_Camp_Fascia", (0.200, 0.130, 0.080), 0.85)

    # Canvas, in two materials rather than one. The critical colour fact in feature 9 is that
    # the shaded canvas is MORE saturated than the lit face, not greyer: shade/lit is R 0.53,
    # G 0.50, B 0.39, blue dropping hardest. One constant canvas colour cannot express that at
    # all, which is why the current tent has no interior read. Lit #bfa77d -> linear
    # (0.521,0.386,0.205); shade #5a4928 -> (0.102,0.067,0.021), R:G:B ~ 1:0.68:0.27 against the
    # lit face's 1:0.79:0.44.
    canvas = simple_mat("M_Camp_Canvas", (0.420, 0.330, 0.185), 0.90)
    canvas_shade = simple_mat("M_Camp_Canvas_Shade", (0.110, 0.075, 0.030), 0.90)
    # The one light accent: #ccb386/#e6dbcc cream in shade. Without it the open gable is a black
    # hole rather than an opening (feature 10 `edges`).
    cream = simple_mat("M_Camp_Cream", (0.700, 0.620, 0.500), 0.85)
    # Feature 7: the water darkens ~45-55% under the deck -- #086256 against #1b817e ambient a
    # metre away. See the slab below for why this is a material and not a water-shader change.
    watershade = simple_mat("M_Camp_WaterShade", (0.012, 0.020, 0.018), 0.90)

    # ---------------------------------------------------------------- jetty
    # Deck 1.10 m over the water, not 0.60 m. The reference deck sits 1.1-1.3 m above the pool
    # and is only ~0.6 m thick; at 0.60 m ours was a sub-pixel sliver lying ON dark water rather
    # than standing over it, and the near-black band that defines the jetty had nowhere to go.
    origin = (ex0, ey0, 110.0)
    jetty_n = 0

    # Bearer board, full length, directly under the planks -- see the M_Camp_Bearer comment.
    box("Jetty_bearer", cube, bearer, origin,
        (JETTY_LEN * 50.0, 0.0, -9.0),
        (JETTY_LEN * 100.0, JETTY_W * 100.0, 8.0), yaw)
    jetty_n += 1

    # Edge stringers: the continuous near-black horizontal that IS the jetty (feature 3). The
    # deck top is within a few points of the sand it sits on, so what makes it read as a
    # structure over water is this band under it -- 0.3-0.4 m tall, running the full length,
    # shaded geometry that simply never sees the sun.
    for side in (-1, 1):
        box("Jetty_stringer_%d" % int(side > 0), cube, wet_wood, origin,
            (JETTY_LEN * 50.0, side * (JETTY_W * 0.5 - 0.045) * 100.0, -30.0),
            (JETTY_LEN * 100.0, 9.0, 34.0), yaw)
        jetty_n += 1

    planks, along = 0, 0.35
    to_seam = int(rng.range(3.0, 5.0))
    while along < JETTY_LEN - 0.2:
        w = rng.range(0.20, 0.26)
        th = rng.range(0.045, 0.075)
        # Every 4-5 planks one gap opens wide. Feature 2 measured the strong transverse dips on
        # the reference at y=523: x = 551, 576, 599, 622, 643, 657, i.e. 25, 23, 23, 21, 14 px
        # at 18 px/m -- loosely regular, tightening with distance, NEVER metronomic. Between
        # them the planks separate by barely-visible 1 px dips, which is the 1.5-5.5 cm case.
        # 4-5 boards at a ~0.265 m pitch plus the wide gap lands the seams 1.05-1.55 m apart.
        if to_seam <= 0:
            gap = rng.range(0.09, 0.13)
            to_seam = int(rng.range(3.0, 5.0))
        else:
            gap = rng.range(0.015, 0.055)       # weathered, not milled
            to_seam -= 1
        # ~1 plank in 10 is a much darker replacement board (feature 1 `variation`). Four tones
        # was not enough on its own; the rare dark board is what stops the six reading as a set.
        tone = dry_wood if rng.next() < 0.10 else decks[int(rng.next() * len(decks)) % len(decks)]
        # A plank sits slightly proud or slightly sunk, and slightly askew.
        box("Jetty_plank_%d" % planks, cube, tone, origin,
            (along * 100.0, rng.range(-4.0, 4.0), rng.range(-2.0, 2.0)),
            (w * 100.0, JETTY_W * 100.0, th * 100.0), yaw, extra_yaw=rng.range(-1.1, 1.1))
        along += w + gap
        planks += 1
    jetty_n += planks

    # Piles in pairs. They must reach the seabed, which slopes -- so they get longer as the
    # jetty goes out. Depth here follows the cove floor rather than a flat guess.
    floor_d = abs(float(cove.get("floorDepthM", -10.0)))
    piles, bollards = 0, 0
    for i in range(1, int(JETTY_LEN // 3.0) + 1):
        # Stations every ~3 m, jittered: even spacing is the reliable generated tell, and the
        # reference's pile stations are "every ~3-4.5 m", not every 3.00 m.
        d = i * 3.0 + rng.range(-0.35, 0.35)
        # Linear approach to the floor depth over the jetty's run: enough to keep every pile
        # planted rather than hanging in the water.
        depth = min(floor_d, 0.6 + (d / JETTY_LEN) * 4.2)
        # Every third station carries its posts up above the deck as bollard heads. Feature 4
        # puts visible head pairs at x ~ 292/322, 470/502, 632/656 -- roughly every 8-9 m, which
        # at 3 m stations is every third one -- and they are the only thing that breaks the
        # deck's otherwise ruler-straight silhouette.
        head = (i % 3 == 1)
        for side in (-1, 1):
            h = depth + 1.08                    # deck underside down to the seabed
            box("Jetty_pile_%d" % piles, cube, wet_wood, origin,
                (d * 100.0, side * (JETTY_W * 0.5 - 0.16) * 100.0, -(h * 0.5) * 100.0 - 2.0),
                (rng.range(0.16, 0.21) * 100.0, rng.range(0.16, 0.21) * 100.0, h * 100.0),
                yaw, extra_yaw=rng.range(-2.5, 2.5))
            piles += 1
            if head:
                # 0.22 m square, protruding ~0.34 m above the deck, blunt and slightly tilted.
                # Heads land 1.58 m apart across the 1.9 m deck, against the reference's ~1.6 m.
                box("Jetty_bollard_%d" % bollards, cube, dry_wood, origin,
                    (d * 100.0, side * (JETTY_W * 0.5 - 0.16) * 100.0, 17.0),
                    (22.0, 22.0, 40.0), yaw,
                    extra_yaw=rng.range(-3.0, 3.0), roll=rng.range(-2.0, 2.0))
                bollards += 1
    jetty_n += piles + bollards

    # End fascia over deep water (feature 5): one board face, 1.9 m x ~0.3 m, mid-value.
    box("Jetty_fascia", cube, fascia, origin,
        (JETTY_LEN * 100.0 + 4.0, 0.0, -15.0),
        (8.0, JETTY_W * 100.0, 34.0), yaw)
    jetty_n += 1

    # The water darkening under the deck (feature 7), done from HERE rather than in the water
    # material: a thin dark slab hugging the deck line, its top 0.25 m under the surface and
    # its underside at 0.37 m. The water is translucent and its opacity ramps with depth, so
    # a slab veiled by a quarter-metre of water column reads as the soft-edged ~50% darkening
    # the reference shows (#086256 under the deck end against #1b817e ambient a metre away)
    # rather than as a hard-edged rectangle -- and it costs the water shader nothing, which
    # matters because make_water_simple.py is not this step's file to change.
    # It starts 8 m out, well clear of the waterline at pool_r, so it can never surface or push
    # through the sand where the cove floor is still shallow.
    shade_from = 8.0
    shade_len = JETTY_LEN - shade_from
    box("Jetty_watershade", cube, watershade, origin,
        ((shade_from + shade_len * 0.5) * 100.0, 0.0, -141.0),
        (shade_len * 100.0, 240.0, 12.0), yaw)
    jetty_n += 1

    res["built"]["jetty"] = {"planks": planks, "piles": piles, "bollards": bollards,
                             "actors": jetty_n, "length_m": JETTY_LEN,
                             "deck_z_m": origin[2] / 100.0, "yaw": round(yaw, 1)}

    # ---------------------------------------------------------------- tent
    # On the dry sand, set back from the jetty head and off to one side.
    tr = pool_r + 5.5
    tx, ty, _ = unity_to_ue(bx * tr - bz * 4.0, 0.0, bz * tr + bx * 4.0)
    torigin = (tx, ty, 0.0)
    tyaw = yaw + 14.0

    # An OPEN-GABLE A-frame, not a closed pup tent. 2.35 m to the ridge and 4 m along it: the
    # reference apex is at (517,447) with its near-gable corner at (497,489), so 42 px of height
    # at 18 px/m is 2.35 m, and the gable base is ~2.4 m -- the apex is NOT centred between the
    # two corner samples because the ridge runs away from camera, which is what fixes the ridge
    # length at ~4 m rather than the 4.9 m a flat reading of (497..585) would give.
    #
    # The panel angle is now DERIVED from TW/TH instead of guessed at 52 degrees, so the two
    # slopes actually meet at the ridge; the roll SIGN pairing is the one the original tent
    # used, and it is the right one -- UE follows the aviation convention where positive roll
    # drops the +Y side, so side +1 needs a negative roll to lean its top in toward y=0.
    TL, TW, TH = 4.0, 2.4, 2.35
    half = math.degrees(math.atan2(TW * 0.5, TH))       # 27.0 deg off vertical
    slope = math.hypot(TW * 0.5, TH)                    # 2.639 m of canvas per side
    ch, sh = math.cos(math.radians(half)), math.sin(math.radians(half))
    tent_n = 0
    for side in (-1, 1):
        roll = -side * half
        cy, cz = side * TW * 0.25, TH * 0.5              # midpoint of (0,TH)->(side*TW/2, 0)
        box("Tent_panel_%d" % tent_n, cube, canvas, torigin,
            (0.0, cy * 100.0, cz * 100.0),
            (TL * 100.0, 5.0, slope * 100.0), tyaw, roll=roll)
        tent_n += 1
        # The interior. Cheapest path to an open gable that is dark inside without two-sided
        # material work: duplicate each slope 5 cm inward in the dark canvas, so what you see
        # through the opening is the underside of the far slope in shade. Inward is
        # (-side*cos(half), -sin(half)) in the tent's Y-Z plane -- the panel's own normal,
        # negated -- so the offset stays perpendicular to the canvas at any pitch.
        box("Tent_inner_%d" % tent_n, cube, canvas_shade, torigin,
            (0.0, (cy - side * ch * 0.05) * 100.0, (cz - sh * 0.05) * 100.0),
            (TL * 100.0 - 6.0, 4.0, slope * 100.0 - 8.0), tyaw, roll=roll)
        tent_n += 1
    # The ridge reads as a slightly darker seam in the reference (#3f372e-ish at (540,449)), so
    # the pole takes the dark wood rather than a deck tone.
    box("Tent_ridge", cube, wet_wood, torigin, (0.0, 0.0, TH * 100.0),
        (TL * 105.0, 7.0, 7.0), tyaw)
    tent_n += 1

    # Bedroll at the opening. +X local points from the beach out toward the pool, which is the
    # camera side, so the near gable is at +TL/2 and the bundle sits half inside it.
    box("Tent_bedroll", cube, cream, torigin,
        (TL * 50.0 - 35.0, -18.0, 20.0), (80.0, 50.0, 40.0), tyaw, extra_yaw=9.0)
    tent_n += 1

    # Guy lines (feature 11): from 55% down each slope to a stake 1.0 m clear of the eave --
    # 1.87 m at 34 degrees to the ground, against the reference's 1.5-2 m at 35-45. They are one
    # pixel wide there and readable only where they cross the shadow pool, so 3 cm boxes read
    # identically. Kept in the tent's Y-Z plane so a roll alone aims them: box() has no pitch,
    # which is a real constraint here rather than an oversight.
    gy, gz = 0.55 * TW * 0.5, 0.45 * TH                  # anchor on the slope
    sy = TW * 0.5 + 1.0                                  # stake, 1 m out from the eave
    glen = math.hypot(sy - gy, gz)
    for side in (-1, 1):
        box("Tent_guy_%d" % tent_n, cube, cream, torigin,
            (TL * 50.0 - 10.0, side * (gy + sy) * 50.0, gz * 50.0),
            (3.0, 3.0, glen * 100.0), tyaw,
            roll=math.degrees(math.atan2(-side * (sy - gy), gz)))
        tent_n += 1
        box("Tent_stake_%d" % tent_n, cube, wet_wood, torigin,
            (TL * 50.0 - 10.0, side * sy * 100.0, 9.0), (6.0, 6.0, 26.0), tyaw)
        tent_n += 1

    res["built"]["tent"] = {"length_m": TL, "width_m": TW, "height_m": TH,
                            "panel_deg_off_vertical": round(half, 1), "actors": tent_n}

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
    res["persisted"] = {"jetty": len([l for l in labels if l.startswith("Jetty_")]),
                        "tent": len([l for l in labels if l.startswith("Tent_")])}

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
    # The gate that would have caught the zero-pixel camp.
    #
    # The old one asked only "did at least 30 planks persist", and it passed happily while the
    # camp was a 15 m jetty 0.6 m over the water in four mid-dark browns -- 69 actors that
    # contributed no pixels to either render. Actor counts cannot see that. So the dimensions
    # that made it invisible are now asserted directly: a deck shorter than 20 m or lower than
    # 1.0 m over the water fails here rather than in a render nobody can read.
    res["gates"] = {
        "length_m": JETTY_LEN >= 20.0,
        "deck_z_m": origin[2] >= 100.0,
        "planks": planks >= 60,             # 23 m at ~0.28 m pitch is ~80 boards
        "piles": piles >= 12,
        "bollards": bollards >= 4,          # feature 4: the deck silhouette must be broken
        "jetty_persisted": res["persisted"]["jetty"] == jetty_n,
        "tent_persisted": res["persisted"]["tent"] == tent_n,
        "world_intact": len(survivors) == 6,
    }
    res["ok"] = all(res["gates"].values())
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1200])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[camp] wrote " + RESULT)
