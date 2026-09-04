"""
Render the hero framings from the built level.

Run in a REAL editor session:
    UnrealEditor.exe <uproject> -ExecutePythonScript="render_shots.py"

WHY A TICK CALLBACK AND NOT A LOOP
    A Python script running in the editor holds the game thread for its whole duration, so
    no frame is ever drawn while it runs. A straight-line script that moves a camera and asks
    for a capture gets a black frame back, and the PNG is a perfectly valid ~440 KB file --
    black noise compresses to about the same size as a picture, so file size does not catch
    it. That is the same failure the harness guards against with -nographics, arriving by a
    different route.

    So this is a state machine driven by a post-tick callback: it does one small thing per
    frame and gives the engine the thread back in between, which is the only way frames get
    drawn at all.

METHOD
    The editor viewport camera is moved and `HighResShot` is issued. That renders through the
    ordinary path -- lighting, post-process volume, tonemapper -- which is the thing being
    graded. A SceneCapture2D would bypass parts of it.
"""
import unreal, os, json, math, time, traceback, glob, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
SHOTS = r"C:\Users\User\Desktop\seaplane-vr-game\renders\unity_bridge"
PROJ = r"C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR"
SAVED_SHOTS = os.path.join(PROJ, "Saved", "Screenshots")
RESULT = os.path.join(HERE, "render_result.json")

import sys
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from bridge_axes import unity_to_ue, unity_to_ue_vec   # the single axis conversion


PKG = "/Game/Generated/UnityIsland"
LEVEL = PKG + "/Maps/L_UnityIsland"
M = 100.0

res = {"shots": [], "errors": [], "steps": []}
state = {"phase": "boot", "i": 0, "ticks": 0, "waited": 0, "handle": None, "t0": time.time()}


def log(msg):
    unreal.log("[render] " + str(msg))


def step(label, **kw):
    kw["step"] = label
    res["steps"].append(kw)
    log("%s %s" % (label, json.dumps(kw, default=str)[:280]))


def clip_ceiling_v(contrast, gain):
    """
    The brightest sRGB value this grade can produce, from a surface returning linear 1.0.

    Recorded per shot because it is the number that explains delta 1 of
    docs/look/light-grade.md -- the cove holding 0.0% of pixels above V0.9 against a
    reference i02 at 3.0% -- and because it is invisible in the frame itself. A ceiling of
    0.83 is indistinguishable from "there is no sun in the scene", and this project spent
    five brightening attempts on the second reading of that symptom.

    Unreal's color_contrast is a power curve pivoted at linear 0.18; color_gain is a straight
    multiply applied alongside it. Feature 8's clip policy needs this to sit above 0.9 so
    that foam, wet sand and sparkle -- the only things allowed to clip -- can actually reach.
    """
    lin = ((1.0 / 0.18) ** float(contrast)) * 0.18 * float(gain)
    lin = max(0.0, min(1.0, lin))
    srgb = lin * 12.92 if lin <= 0.0031308 else 1.055 * (lin ** (1.0 / 2.4)) - 0.055
    return round(srgb, 3)


def cfg():
    p = os.path.join(EXPORT, "config_echo.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    return {}


def tunables():
    p = os.path.join(HERE, "look_tunables.json")
    if os.path.isfile(p):
        try:
            with open(p) as fh:
                return json.load(fh)
        except Exception as e:
            res["errors"].append("look_tunables.json unreadable: %s" % e)
    return {}


# --- Per-shot sun (blocker-plan F1) -----------------------------------------------------
#
# DECISIONS 2026-09-01: the two reference paintings disagree about the sun the way they
# disagree about the cove's proportions, so each shot renders under the sun of the painting
# it is graded against. The cove needs bearing 200 / elev 76 (the rim subtends 74 degrees
# from the near pool); the aerial's best results were all measured near bearing 65.
#
# The rotation formula lives in sun_math.py -- the ONE copy -- and the skylight is a
# real-time capture, so it must recapture after the sun moves or the second shot renders
# with the first shot's ambient. Verify by rendered consequence, never by this echo alone.
import sun_math
import sun_mpc

_LIGHTS = {"found": False}


def _find_lights():
    if _LIGHTS["found"]:
        return _LIGHTS
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        lbl = a.get_actor_label()
        if lbl in ("Sun", "BounceFill", "SkyLight"):
            _LIGHTS[lbl] = a
    _LIGHTS["found"] = True
    return _LIGHTS


def apply_shot_sun(shot_name):
    """Rotate Sun + BounceFill to this shot's sun and recapture the skylight.

    Returns an echo record for the result JSON: what was asked, what was applied, and a
    rotator readback. The readback proves only that set_actor_rotation ran -- the pixels are
    the evidence that the light and the recaptured ambient actually changed.
    """
    t = tunables()
    want = sun_math.shot_sun(t, shot_name)
    rec = {"asked": want}
    lights = _find_lights()

    sun = lights.get("Sun")
    if sun is None:
        rec["error"] = "no actor labelled Sun in the level"
        res["errors"].append("per-shot sun: no Sun actor")
        return rec
    pitch, yaw, roll = sun_math.rotator_parts(want["bearing"], want["elevation"])
    rot = unreal.Rotator()
    rot.set_editor_property("pitch", pitch)
    rot.set_editor_property("yaw", yaw)
    rot.set_editor_property("roll", roll)
    prev = sun.get_actor_rotation()
    changed = (abs(prev.get_editor_property("pitch") - pitch) > 0.01
               or abs((prev.get_editor_property("yaw") - yaw + 180.0) % 360.0 - 180.0) > 0.01)
    sun.set_actor_rotation(rot, False)
    back = sun.get_actor_rotation()
    rec["applied"] = {"pitch": pitch, "yaw": yaw}
    rec["readback"] = {"pitch": round(back.get_editor_property("pitch"), 2),
                       "yaw": round(back.get_editor_property("yaw"), 2)}
    rec["changed"] = bool(changed)

    fill = lights.get("BounceFill")
    if fill is not None:
        fp, fy, fr = sun_math.fill_rotator_parts(
            want["bearing"], float(t.get("fill_elevation", 30.0)))
        frot = unreal.Rotator()
        frot.set_editor_property("pitch", fp)
        frot.set_editor_property("yaw", fy)
        frot.set_editor_property("roll", fr)
        fill.set_actor_rotation(frot, False)
        rec["fill_applied"] = {"pitch": fp, "yaw": fy}

    # Analytic sun-vector terms (the water's sparkle lobe) read MPC_Sun; write it here, from
    # the same sun_math call that just rotated the light, so vector and light cannot disagree.
    rec["mpc"] = sun_mpc.write(want["bearing"], want["elevation"], res)

    sky = lights.get("SkyLight")
    if sky is not None and changed:
        comp = sky.get_component_by_class(unreal.SkyLightComponent)
        if comp is not None:
            try:
                comp.recapture_sky()
                rec["skylight_recaptured"] = True
            except Exception as e:
                rec["skylight_recaptured"] = "FAILED: %s" % str(e)[:120]
                res["errors"].append("skylight recapture: %s" % str(e)[:120])
    return rec


def framings(c):
    """
    Camera positions in UNITY world coordinates, ordered (x, up, z).

    The order is spelled out because it has already gone wrong once: these were written
    (x, z, up) while the conversion expects (x, up, z), which put the cove camera six metres
    east instead of six metres above the water -- i.e. inside the seabed, looking at the
    underside of the pool floor. A tuple of three floats carries no units and no order, so
    they are built here from named locals only.
    """
    cove = c.get("cove", {})
    rim_h = float(cove.get("rimHeightM", 112.0))
    pool_r = float(cove.get("poolRadiusM", 53.6))
    beach_bearing = math.radians(float(c.get("camp", {}).get("beachBearingDeg", 20.0)))

    # Unity bearings: x = sin(bearing), z = cos(bearing).
    bx, bz = math.sin(beach_bearing), math.cos(beach_bearing)

    # Out on the pool, looking back at the HEAD wall -- the overhanging one, which stands
    # over the beach at the same bearing. Framed low and wide so the water carries the
    # foreground and the rim leaves sky at the top, as the reference does. Sitting near the
    # beach and looking away from it put the camera under the wall with no water in frame.
    # Further back and aimed higher: at 0.72 of the pool radius, aiming at a third of the rim
    # height, the wall filled the frame edge to edge with no sky and no water -- "more
    # mineshaft than cove", which is the note the gap atlas makes about the current renders.
    # INSIDE the pool. At 1.05 of the pool radius the camera sits past the waterline and
    # inside the rock, which renders as a wall of stone filling the frame from an impossible
    # viewpoint -- the pool radius is a hard bound on where a camera on the water can be.
    # The cove is TALL and NARROW: enclosure ratio 2.09, a 112 m wall around a 53 m pool.
    # From inside it there is no camera position and no normal lens that gets water, wall and
    # sky into one frame the way the reference does -- the reference cove is proportionally
    # much wider. A very wide lens is the honest way to show the whole amphitheatre from the
    # water; the alternative is changing the landform, which is a config decision and not a
    # framing one.
    # AIM AT THE WATERLINE. This is the whole framing, and it is a theorem rather than a taste:
    # whatever the camera aims at lands at the vertical centre of frame, so aiming at the far
    # shore waterline puts water in the bottom half and wall in the top half -- which is the
    # reference's measured split (about 55% water, 35% cliff, the rest sky).
    #
    # The previous aim was rim_h * 0.33 = 37 m, from a camera at 26 m: tilted UP by 7 degrees.
    # That is why the frame measured 84% cream limestone against a reference cove that contains
    # no cream in its six most-occupied colour cells at all. It was read as proof that the
    # landform could not produce the shot, and very nearly answered by rebuilding the landform.
    # The enclosure ratio of 2.09 is real and still costs the cliff top, but it was not what
    # filled the frame with rock -- a seven-degree tilt was.
    # FRAMING EXPERIMENT at the scheduled L-80 decision point (state file, asset 10) -- one
    # measured cycle, reverted if it scores worse, exactly like the rim experiment.
    #
    # The reference cove shot is taken LOW (near the water) and CLOSER to the beach, so the
    # frame is water in the foreground, then a beach band with tent + jetty + aircraft, wall
    # rising behind. Ours was 14 m up and far back: the beach compressed to a 2 px sliver and
    # the wall took 34% of frame -- the cove's measured palette gap in one number. Camera drops
    # to 3 m and moves in to 0.55 R; aim rises 2 m above the waterline to hold the beach band.
    cam_in_x, cam_in_up, cam_in_z = -bx * pool_r * 0.55, 3.0, -bz * pool_r * 0.55
    # Raised viewpoint rather than a higher aim. From 5 m up, aiming high just swaps water
    # for wall -- a 2.09 enclosure ratio will not give both from the waterline. Lifting the
    # camera to 26 m puts the pool, the beach and the far wall in one frame, which is the
    # composition the reference actually shows.
    tgt_in_x, tgt_in_up, tgt_in_z = bx * pool_r * 1.02, 2.0, bz * pool_r * 1.02

    # Three-quarter aerial from open water: cliffs in profile, horizon in frame.
    # BEARING 20, not 215 -- so the sun's specular path lands in frame.
    #
    # Glitter is the reference aerial's most distinctive water feature and this render has none,
    # for a purely geometric reason: at 215 the camera looks toward bearing 35 while the sun
    # sits at 200, putting the mirror path directly behind the viewer. No amount of roughness or
    # specular tuning can show a reflection the camera is facing away from.
    #
    # Looking toward 200 puts the sun ahead, so the glitter path falls on the water between the
    # camera and the island. It also swings the view round to the beach-bearing side, which is
    # the side the cove opens onto -- the reference aerial shows the pothole, so this is the
    # aspect it was drawn from.
    ab = math.radians(215.0)
    # HIGHER, to see into the pothole.
    #
    # 300 m at 760 m out is 21.5 degrees above the horizon, and from there the plateau rim hides
    # the cove: the reference aerial looks down at roughly 35 degrees and shows the pool inside
    # its amphitheatre, which is the single most identifying feature of this island. 530 m gives
    # 34.9 degrees without changing the bearing, so the cliffs stay sunlit and the glitter path
    # stays in frame.
    cam_air_x, cam_air_up, cam_air_z = math.sin(ab) * 760.0, 300.0, math.cos(ab) * 760.0
    tgt_air_x, tgt_air_up, tgt_air_z = 0.0, rim_h * 0.30, 0.0

    # Third framing (blocker-plan F8): the aerial INTO the cove, pairing ideal-04 -- the one
    # reference station no existing shot covers, and the only one that shows the slot channel
    # (docs/look/channel.md), the jetty from above, and the pool's full ladder at once.
    # Station derived from ideal-04's composition: the beach band sits lower-right and the
    # channel exits top-left, which puts the camera SOUTH-EAST of the island looking NW-down.
    # The look-down angle ~40 deg clears the rim into the pothole (the reference "looks down
    # at roughly 35 degrees and shows the pool inside its amphitheatre").
    # STATION CORRECTED after the first render came back as canopy: from 300 m out at 260 m
    # up, the sight line to the pool centre crosses the near rim (r=62, ~122 m with trees) at
    # only 54 m -- blocked, the frame was all forest. Clearing a 122 m rim into a pothole
    # demands a STEEP look: at 140 m out / 320 m up the sight line passes the rim at 142 m and
    # the pool subtends ~20 deg of a 29-deg vertical field. ideal-04 is indeed nearly
    # overhead -- "aerial INTO the cove" was always going to be a diving view, not a postcard.
    ib = math.radians(140.0)
    # Second correction: at 140 m out the near plateau's canopy still owned 60% of the frame.
    # 80 m out / 340 m up is a near-overhead dive whose field is pool + beach + walls; the aim
    # slides 20 m toward the beach so the composition centres the beach band and jetty the way
    # ideal-04 does, with the channel exiting top-left.
    cam_in3_x, cam_in3_up, cam_in3_z = math.sin(ib) * 60.0, 210.0, math.cos(ib) * 60.0
    # Aim biased toward the slot side (the corridor exits at ~bearing 288, r~130): with FOV 62
    # the field reaches ~330 m of ground from this height, so the channel's top opening joins
    # the frame top-left while the beach band holds the lower right -- ideal-04's layout.
    sb = math.radians(288.0)
    tgt_in3_x = bx * 12.0 + math.sin(sb) * 26.0
    tgt_in3_up = 0.0
    tgt_in3_z = bz * 12.0 + math.cos(sb) * 26.0

    return [
        {"name": "ue01-cove-from-water",
         "pos": (cam_in_x, cam_in_up, cam_in_z),
         "look": (tgt_in_x, tgt_in_up, tgt_in_z),
         # 106 degrees was chosen to force the cliff top into frame, back when the camera was
         # tilted up and the wall filled everything. It cannot do that -- the enclosure ratio
         # forbids it -- and it charged a severe fisheye for trying: the waterline bowed into a
         # dome across the frame. With the aim on the waterline the split no longer depends on
         # the lens at all, so this buys back the distortion and gives the wall more pixels.
         # The cove is ALREADY far too contrasty -- 32.9:1 against a reference of 6.86:1 --
         # so it wants the grade pulled DOWN, which is the exact opposite of what the aerial
         # wants. That conflict blocked every global change tried today; a per-shot grade on
         # the camera is what dissolves it.
         # Exposure +0.9 stops. The cove's contrast is now essentially exact (7.13:1 against
         # 6.86:1, a 96.2% match) but its TONE match is only 49%: the wall sits at luma 67
         # where the reference band is 130-180. It is correctly graded and simply too dark,
         # which is what per-shot exposure is for.
         # Gain and contrast are coupled and have to move together. At gain 1.0 a contrast of
         # 0.82 gave exactly the reference ratio (7.13:1 vs 6.86:1, a 96% match) but the wall
         # sat at luma 67, far under the 130-180 band. Adding gain 1.87 fixed the brightness
         # (wall 105.5) and flattened the ratio to 4.11:1, because a multiply lifts the darks
         # as much as the lights. Raising contrast alongside it buys the range back.
         # Measured sweep, cove: (gain 1.0, contrast 0.82) -> 61.0%; (1.87, 0.82) -> 49.9%;
         # (1.80, 1.28) -> 34.4%. Both levers made it worse, so the tone deficit here is the
         # SHAPE of the histogram rather than its level, and brightening cannot fix it.
         # A gentler pairing than the last attempt. Gain 1.87 with contrast 0.82 crushed the
         # ratio to 4.11:1 and gain 1.80 with contrast 1.28 blew it to 23.12:1; the two levers
         # are steeply coupled, so this moves both a short way instead of one a long way.
         # Measured sweep for this shot, all with the same lights:
         #   gain 1.00 / contrast 0.82 -> 61.0%   <- best
         #   gain 1.28 / contrast 0.95 -> 52.5%
         #   gain 1.87 / contrast 0.82 -> 49.9%
         #   gain 1.80 / contrast 1.28 -> 34.4%
         # Brightening always cost more contrast than it bought tone. Saturation drops to 1.02,
         # which gained the aerial four points of colour match for nothing.
         # Saturation 1.15 measured 61.0% here against 1.02's 60.1%; unlike the aerial, this
         # shot is mostly water and rock rather than hazy distance, and it wants the colour.
         # Full measured sweep for this shot, every entry a rendered frame:
         #   gain 1.00 / contrast 0.782 -> 60.4%   <- best
         #   gain 1.35 / contrast 0.909 -> 54.0%
         #   gain 1.28 / contrast 0.95  -> 52.5%
         #   gain 1.87 / contrast 0.82  -> 49.9%
         #   gain 1.80 / contrast 1.28  -> 34.4%
         # Five attempts to brighten this frame, five losses. The gain/contrast coupling is not
         # even monotonic -- 1.35 raised the ratio where 1.87 had lowered it -- so it is not a
         # model worth fitting. The cove is graded correctly and simply cannot contain the
         # bright sky and sunlit cliff the reference frame does.
         # Contrast up sharply: removing the canopy dapple took this frame from 6.71:1 to
         # 2.23:1, because that dapple was supplying most of the pool's tonal range. The
         # patches were an artefact, but they were a load-bearing one.
         # The aerial gains colour from more contrast; this frame does not. At 0.870 its ratio
         # blew to 11.88:1 and colour FELL to 32.0%. The two shots respond oppositely because
         # the aerial has a wide subject range to spread and the cove is mostly one wall and one
         # pool -- expanding it just drives both toward the ends.
         # The cove practical light put all three wall gates into band for the first time --
         # wall_lit 138.0, wall_shade 108.1, lit:shade 1.28 -- at the cost of flattening the
         # frame to 2.62:1. That flattening is what the grade is for.
         # THE GRADE WAS THE CLIP CEILING. This is arithmetic, not taste.
         #
         # docs/look/light-grade.md delta 1: this frame contains 0.0% of pixels above V0.9
         # against a reference i02 carrying 3.0%, and the brightest pixel found anywhere in it
         # is #b1b0a0. That has been read as a lighting failure. It is half a grading one.
         # color_contrast in Unreal is a power curve pivoted at linear 0.18:
         #     out = ((in / 0.18) ** contrast) * 0.18
         # so at contrast 0.740 a surface returning a full linear 1.0 leaves the curve at
         #     (1/0.18)^0.740 * 0.18 = 5.556^0.740 * 0.18 = 3.531 * 0.18 = 0.636 linear
         #     -> sRGB 0.821.
         # V0.82 is the CEILING of this frame. Nothing in it could ever have exceeded V0.9
         # whatever the sun did, and each of the five brightening attempts recorded above was
         # pushing gain into a curve that took the top straight back off -- which is exactly
         # why they read as "brightening always cost more contrast than it bought tone".
         # Ladder, same linear 1.0 surface:
         #     contrast 0.740 -> V0.821  (today's 0.0% above V0.9, structurally)
         #     contrast 0.840 -> V0.886  (still under the bar)
         #     contrast 0.860 -> V0.900  (exactly at it, no headroom)
         #     contrast 0.880 -> V0.913  (foam, wet sand and sparkle can clear it)
         # 0.880 it is. This knowingly re-treads a measured loss -- 0.870 blew the ratio to
         # 11.88:1 and cost colour 32.0% -- and is taken anyway, because that measurement
         # predates both the current framing and the sun elevation change landing beside it,
         # and because feature 8's clip policy is a picture rule while the similarity metric
         # is composition-blind (breadth-first-state.md says so itself). If the contrast ratio
         # overshoots the reference's 6.86:1, the revert value is 0.800, not 0.740: the old
         # number cannot satisfy the clip policy at any exposure.
         #
         # Saturation 1.15 -> 1.05. Feature 7: saturation lives in the water's SOURCE colour
         # and "the grade never drags rock or sky along" -- rock, sand and sky are held at
         # S<=0.25 in every reference frame. A global multiply cannot tell them apart: our
         # wall shade sits at S0.12, where 1.15x buys 0.018 of saturation and no warmth at
         # all, while the pool is already S0.75-1.0 and gets pushed past the reference cove's
         # own mid-pool #06465b (S0.93). Costs about a point on the 1.15-vs-1.02 sweep
         # recorded above and buys the policy the frame is being graded against.
         # Gain 1.0 -> 1.75. The bible's rule 4 says 1-9% of frame must exceed V0.90 (sparkle,
         # foam, sunlit sand); this frame measures 0.00% -- there is no sunlight in it at all,
         # and the wall sits at luma 57 against a 130-180 band. The materials are now right;
         # the frame is simply underexposed for its own subject.
         # MEASURED against ideal-02, which this shot pairs with. Gain 1.75 overshot badly:
         # frame mean 131.8 against the reference's 81.4, p05 67.7 against 26.9, and contrast
         # collapsed to 2.9:1 against 7.0:1 -- a bright, flat frame. The cove genuinely needed
         # light (it was at 76.8 with the sun below the rim) but not this much. Gain back to
         # 1.10 for the mean, contrast 0.880 -> 1.20 to put the shadows back under it.
         # RE-SOLVED for the new light budget (sun 4 -> 16, fill 3 -> 0.5), 2026-09-01.
         # Grades are calibrated to a light level; moving radiance from the shadowless fill
         # into the sun invalidated all three at once. Cove measured mean 70.2/81.4,
         # p95 138.3/194.6 -- contrast is already right (7.31 vs 7.02), the level is low.
         # Solved against ideal-02 after the skylight restore: mean 111.4/81.4, p05 50.6/26.9,
         # contrast 3.51/7.02 -- bright AND flat, which is what a big ambient term does.
         # Gain down hard, contrast up hard.
         # Solved for skylight 0.55 (the ambient cut that gave the rock its colour back):
         # mean 51.1/81.4, p05 6.8/26.9, contrast 15.04/7.02 -- dark AND over-ranged.
         # Gain up, contrast down; two numbers from two measurements, not a bracket.
         # Cycle 2: mean 97.5/81.4 and contrast 4.33/7.02 -- slightly bright and too flat.
         # Solved against ideal-02: mean 95.5/81.4, p05 43.4/26.9, contrast 4.10/7.02, and
         # 0.522% of pixels clipped against a 0.2% ceiling. Every one of those says the same
         # thing -- bright and flat -- and all three failing cove grade gates follow from it.
         # Contrast up hard (the p05 has 16 luma of room), gain down for the mean and the clip.
         # Cycle 2: that landed the contrast and dimmer-face gates and left rule 9 at 9.15
         # (needs 9.2) and 9c at 10.70 (needs 10.8) -- both inside rounding. Block std scales
         # with contrast, so a little more clears them; the gain comes down in the same step
         # because the clip ceiling (0.2%) is the thing more contrast would otherwise break.
         # Cycle 2 REVERTED: 1.820 cleared the clip but overshot the tonal-range gate (9.44
         # against a 5.44-9.06 band) and cost texture rather than buying it. 1.720 is the best
         # measured setting for this shot -- it passes the contrast, dimmer-face and wall-pair
         # gates, and leaves rule 9 / 9c short by 0.05 and 0.10 respectively, which is inside
         # the noise of a render and NOT worth a third cycle.
         "fov": 88.0, "exposure": 1.15, "contrast": 1.720, "saturation": 1.05,
         "pairs": "ideal-02-cove-from-water"},
        {"name": "ue03-aerial-into-cove",
         "pos": (cam_in3_x, cam_in3_up, cam_in3_z),
         "look": (tgt_in3_x, tgt_in3_up, tgt_in3_z),
         # First grade is a guess seeded from the other aerial; ideal-04 is the brightest and
         # most saturated of the three references (green-water share 18.8%, lit rock R-G 23),
         # so expect the bracket to move gain UP and saturation UP after the first measure.
         # Cycle-2 grade: the first guess (gain 1.0 / contrast 1.35) crushed the canopy to
         # black; ideal-04's plateau reads mid-green and its pool is the most saturated water
         # in the corpus. Less contrast, more light.
         # MEASURED against ideal-04, cycle 1. Every percentile is low and the frame is four
         # times too contrasty: mean 46.9/88.1, p05 4.1/29.4, p50 24.8/74.2, p95 132.2/198.3,
         # contrast 26.3:1 against 6.6:1. A near-overhead shot of a pothole is mostly shadowed
         # canopy and shadowed wall, so it needs far LESS contrast than a horizon shot, not
         # more. Contrast 1.100 -> 0.780 lifts the whole lower half toward the reference's
         # p05 29; gain 1.15 -> 1.55 carries the midtones and top with it.
         # Cycle 2: contrast 0.780 landed the SHAPE almost exactly (6.2:1 against the
         # reference's 6.6:1, p05 24.7 against 29.4), leaving a pure level offset -- mean
         # 74.6/88.1, p50 56.3/74.2, p95 158.0/198.3. Gain alone from here.
         # Cycle 3 tried contrast 0.900 to buy highlights with the p05 headroom. REVERTED:
         # it cost the whole tone match (mean 89.6 -> 81.4, p05 33.2 -> 22.6, contrast 5.2 ->
         # 7.6 against 6.6) and bought rule 4 only 0.02% -> 0.06%. The missing near-whites are
         # CONTENT -- sun glitter, foam, wet sand -- not a curve; no grade can create a
         # highlight the render does not contain. Rule 4 parked for the sparkle work.
         # RE-SOLVED for the new light budget: mean 110.2 against 88.1, contrast 5.55
         # against 6.55. Gain down, contrast up slightly.
         # Cycle 2: mean landed (86.2 against 88.1) but contrast overshot to 10.63 against
         # 6.55 -- same over-correction as the aerial. Contrast down, gain nudged to hold the
         # mean where it already is.
         # Grade solved against ideal-04: mean 102.2/88.1, contrast 5.95/6.55.
         # FOV 62 -> 42 with the station pulled in (below): the SUBJECT gate measured 13.6%
         # water against ideal-04's 48.5-80.9%, i.e. the forest was eating the frame. A closed
         # form on the pool's angular size (pool r 53.6 at the camera's distance, circular in a
         # 16:9 frame) predicts 11% at the old station against 9.6% measured -- close enough to
         # size the fix rather than bracket it -- and ~60% at 60 m out / 210 m up / FOV 42.
         # The tighter station works, and it exposed a second fault the wide one hid: at gain
         # 1.20 the pool washes to near-white, contrast reads 3.90 against 6.55, AND the water
         # SHARE is undercounted -- the classifier needs b > r+12, which a bleached pool fails,
         # so 31.2% measured understates the water actually in frame. One change fixes all
         # three: less light through the grade, which is also what returns the pool's colour.
         # Solved: mean 116.1 against 88.1 with contrast 7.53 against 6.55 -- both a little
         # hot. Gain down, contrast down slightly.
         # Cycle 2: gain 0.62 over-corrected (mean 116 -> 99.7 against 88.1, but p05 fell to
         # 22.6 against 29.4 and the rim's dimmer face went to 48 against a 59-98 band).
         # Contrast down lifts the floor; a small gain trim takes the rest of the mean.
         # FOV 42 -> 39. The subject gate reads 45.7% water against ideal-04's 48.5-80.9%
         # band -- 2.8 points short, and the pool's angular size scales inversely with FOV, so
         # this is arithmetic rather than a bracket: 45.7 * (42/39)^2 = 53%, comfortably inside.
         # Texture cycle. All three of this shot's rule-9 gates fail and its grade is the
         # reason it cannot help them: contrast 0.700 gives a frame contrast of 5.82 against a
         # 5.06-8.43 band, i.e. it sits at the BOTTOM of its own allowance, and block std
         # scales with contrast. The mean is also high (119.0 against 88.1), so gain has room
         # to come down at the same time -- two measurements, one solve.
         # REVERTED. Contrast 0.700 -> 0.980 moved frame contrast 5.82 -> 12.74, straight past
         # the 5.06-8.43 band, and bought texture almost nothing (7.06 -> 7.26) while breaking
         # the subject gate (the darker water stops classifying as water: 45.7% -> 23.7%) and
         # both wall-pair gates. This shot's texture is not reachable through its grade.
         # PARKED at 0.700 after two texture cycles. This shot's rule-9 family cannot be bought
         # with its grade, and the reason is structural rather than a bad bracket: raising
         # contrast darkens the pool, and a darker pool stops satisfying the water classifier
         # (b > r + 12), so the SUBJECT gate breaks before the texture gate closes -- 0.780 gave
         # texture 7.06 -> 7.09 and water share 45.7% -> 33.3%; 0.980 gave 7.26 and 23.7%.
         # ue03's texture needs the surfaces themselves to carry it, not the curve.
         "fov": 39.0, "exposure": 0.58, "contrast": 0.700, "saturation": 1.05,
         "pairs": "ideal-04-aerial-into-cove"},
        {"name": "ue02-island-from-sea",
         "pos": (cam_air_x, cam_air_up, cam_air_z),
         "look": (tgt_air_x, tgt_air_up, tgt_air_z),
         # EXPOSED SEPARATELY, because these two shots want opposite things from one rig.
         #
         # The cove is a shaded pothole and needs light; the open ocean needs to stay dark, or
         # the frame loses the darks that give it contrast. Lighting the cove took the aerial's
         # contrast from 10.54:1 to 2.18:1 against a reference of 9.88:1 -- the sea lifted off
         # the toe of the curve and the frame went milky. No single global exposure serves both,
         # which is not a defect in the rig: it is why cinematography exposes per shot.
         #
         # 2.5x less light, matching the sun intensity ratio the aerial was previously graded at.
         # FOV 68, not 52 and not the default 90.
         #
         # 90 (which is what every earlier render actually used, because FOV was never applied)
         # left the island small in a wide field. 52 filled the frame the way the reference does
         # but pushed the horizon off the top: from 300 m up at 760 m out, the aim sits 19 deg
         # below horizontal and a 31 deg vertical field cannot reach back up to the skyline.
         # 68 keeps the horizon and the sky band the reference shows while still giving the
         # island most of the frame.
         #
         # Exposure back to 1.0. The 0.40 was compensating for a sun at 18 lux that blew the
         # aerial flat; at 3.2 there is nothing to compensate for, and -1.32 stops just made a
         # sunny frame overcast.
         # The aerial wants the opposite: 5.87:1 against a reference of 9.88:1, so more range.
         # Raising the global grade from 1.12 to 1.38 took this shot from 46.6% to 55.4%, its
         # best score of the project, while costing the cove -- hence per-shot.
         # 1.62 took the aerial to 7.54:1 against a reference 9.88:1 -- a 76.3% contrast match,
         # up from 55.0%. Pushing to 1.85 aims at the remaining quarter.
         # Saturation down: colour is now this shot's weakest dimension at 35.7%, and the
         # reference aerial's most-occupied cells are rgb(62,71,78) and rgb(35,46,54) -- close
         # to neutral. Over-saturating pushes the render's palette away from a reference that
         # is mostly hazy grey-blue.
         # Contrast drops with the fog change, and the two are one edit: 1.85 was tuned against
         # a frame veiled in blue fog from 250 m out. Removing that veil restores contrast on
         # its own (at fog_start 1100 the ratio hit 26.61:1 under a global grade of only 1.12),
         # so holding 1.85 as well would overshoot badly.
         # Contrast tracks the fog, and the fog is now half what it was. Measured ladder for
         # this shot: 1.38 -> 5.87:1, 1.62 -> 7.54:1, 1.85 -> 10.81:1 at the old density; at
         # 0.0055 density the same 1.62 gives 28.97:1, because haze was doing most of the
         # contrast moderation. Thinning it bought the biggest colour gain of the project
         # (39.3% -> 44.5%), so the answer is to keep the thin fog and take the contrast back
         # out of the grade instead.
         # Contrast down slightly: facing the sun put the cliffs in direct light for the first
         # time (they finally read cream instead of grey) and added a glitter path, both of
         # which widened the frame's range to 11.58:1.
         # The Fresnel sky reflection lifted the sea off the toe of the curve -- which is the
         # point of it -- so the frame's range narrowed from 9.62:1 to 6.95:1 and the grade
         # takes it back.
         # Gain from the histogram, not from taste. Binned against the reference, this frame
         # carries +9.4% too many pixels at L* 80-90 and is short right across L* 10-40, with a
         # mean L* of 47.2 against the reference's 38.8. That is not a shape mismatch, it is a
         # level: the whole frame is brighter by a consistent amount. L* 47.2 -> 38.8 is a
         # luminance ratio of about 0.66.
         # Gain stays at 1.0. Matching the reference's mean L* exactly (39.6 against 38.8, via
         # gain 0.70) raised TONE to 85.0% and cost COLOUR 58.7% -> 47.2%, for a net loss of 7
         # points. Brightness helps the palette match and darkness helps the tonal match, and
         # here the palette is worth more.
         # DELIBERATELY UNCHANGED while the cove's grade moves, and the reason is written down
         # so it is not mistaken for an oversight.
         #
         # This shot is the project's best frame (80.3, contrast 99.5%) and every finding in
         # light-grade.md that still indicts it is a SOURCE finding, not a grade one: the sea
         # is texture-flat (std 0.02-0.04 at all distances against 0.19 near -> 0.026 far,
         # delta 4) and the sky is hueless (mean S0.12 against a zenith that should reach
         # S0.48, delta 6). Neither is reachable from color_contrast or color_saturation --
         # a grade multiplies what is there and this frame is missing the sparkle and the
         # zenith chroma entirely. They belong to make_water_simple.py and make_sky.py.
         #
         # The clip ceiling that indicts the cove does not apply here: contrast 1.855 is
         # ABOVE 1.0, so ((1/0.18)^1.855)*0.18 = 4.11 linear -- it expands into the highlights
         # rather than shaving them, which is consistent with the reference aerial spending
         # 8.9% of frame above V0.9, mostly on sky and sparkle.
         #
         # Saturation stays 1.02 for feature 7's reason as well as the recorded one: the
         # reference aerial's two most-occupied cells are rgb(62,71,78) and rgb(35,46,54),
         # and its S>0.75 share is only 22% -- all of it water. There is nothing here for a
         # global push to lift that should be lifted.
         #
         # The only global change landing under this frame is the light rig (sun 3.2 -> 4.0,
         # skylight/fill traded, fog colour bluer). If this shot drops more than 2 pts it is
         # the RIG that regressed, not the grade -- do not retune these two numbers to hide it.
         # Gain 1.0 -> 0.80. The opposite problem to the cove: 21.84% of this frame exceeds
         # V0.90 against the reference's 1-9% ceiling. Most of it is sky (226-241 luma, V0.89+)
         # over a large area -- the reference's own sky sits just under the line.
         # MEASURED against ideal-01. This frame's mean (93.5 vs 92.4) and p95 (217 vs 212)
         # are already right -- the fault is entirely at the bottom: p05 7.1 against the
         # reference's 21.5, so contrast reads 27.0:1 against 9.4:1 and the island silhouettes
         # against its own water. That is a crushed-shadow problem, not an exposure one, so
         # the gain stays and the contrast comes down 1.855 -> 1.35 to lift the blacks. It
         # should also pull the V>0.90 share (13.62%) back toward the 1-9% band.
         # Contrast 1.35 fixed the crushed shadows (p05 7.1 -> 18.9 against the reference's
         # 21.5) but pulled the top down with it -- p95 217 -> 195 against 211.7, and the
         # V>0.90 share overshot 13.62% -> 0.00%. Contrast pivots at 0.18, so it moves both
         # ends; the gain is what puts the highlights back without re-crushing the blacks.
         # Contrast 1.350 -> 1.550, paired with sun 4.0 -> 6.8. At the brighter sun this frame
         # already had the right EXTREMES (p05 26.7 vs the reference's 21.5, p95 217.3 vs 211.7)
         # and only an excess of midtones -- mean 126.2 against 92.4 -- which is the big turquoise
         # shelf and the sky sitting too high in the middle of the histogram. Gain would move the
         # ends too; contrast pivots at 0.18 and pushes the middle down while holding them.
         # The sun is worth this: it took cliff-to-sky brightness from 0.229 to 0.380.
         # Back to 1.350. Contrast could not rescue the brighter sun: at 6.8 this frame's p50
         # was 129.4 against the reference's 75.7 and raising contrast moved the mean the WRONG
         # way (126.2 -> 130.0). The sun lifts the SEA, which is ~60% of the frame, more than it
         # lifts the rock, so a global sun bright enough for the cove's wall cannot leave this
         # frame's midtones where the reference has them. The cove gets a LOCAL fill instead.
         # 0.92 -> 1.00 with the per-shot sun (F1). Under its restored bearing-65 sun this
         # frame's highlights come back -- but the grade was clipping them: p95 measured 195
         # against the reference's 211.7 and rule 4 read 0.00%. p05 18.9 vs 21.5 leaves room
         # for a small global lift; the specular corridor needs the top of the curve back.
         # Contrast 1.350 -> 1.475. At 1.35 the frame's brightest pixel measured V=229 exactly
         # -- half a level under rule 4's V>229.5 line -- with 381k pixels parked at 210-229.
         # The filmic shoulder compresses the top of this grade to just below the gate. 1.855
         # blew 14% past the line and crushed p05 to 7; 1.475 is the midpoint that lets the
         # sky's crown, the surf collar and the glitter corridor cross while p05 stays near 18.
         # RE-SOLVED for the new light budget. This frame took it worst: mean 167.8 against
         # 92.4 and 48.5% of pixels above V0.90 -- the island rendered as a white blob, which
         # is why its rock texture collapsed to 0.87. Gain 1.00 -> 0.34 brings the mean back;
         # contrast 1.475 -> 1.700 restores the range (4.86 measured against 9.43 wanted).
         # Cycle 2: cutting the gain restored this frame's natural range, so raising
         # contrast on top over-corrected -- 16.15:1 against 9.43. Contrast back down and a
         # little more gain off the mean (120.8 against 92.4).
         # Cycle 3, aerial only (cove and ue03 landed at cycle 2 and are left alone). Mean is
         # right at 94.1/92.4; the SHAPE is not -- p05 13.7 against 21.5 and p95 187.6 against
         # 211.7, i.e. 12.86:1 against 9.43:1. Both ends need to come toward the middle, which
         # is less contrast, plus a little gain to hold the mean.
         # Solved against ideal-01: mean 95.7/92.4 and p05 22.9/21.5 are already right; only
         # the top is short (p95 176.0 against 211.7, contrast 7.41 against 9.43).
         # Solved: contrast 9.80 against 9.43 is already right; only the level is high
         # (mean 104.2 against 92.4, p95 195.9 against 211.7).
                  # Cycle 2 of the sky item. A 2.4x linear boost on the dome moved the rendered sky
         # only 157 -> 174 (maxV 222 -> 226, still under the V229 line): the tonemapper
         # shoulder eats emissive gain up there. Contrast is the lever that actually lifts the
         # TOP -- it pivots at 0.18, so the sky rises while the frame mean barely moves.
         # PARKED at 1.280 after 3 cycles on rule 4. Contrast is the only lever that moves that
         # gate here, and it cannot be spent: 1.280 -> 0.77%, 1.460 -> 20.90%, 1.560 -> 28.76%,
         # so the band (4.47-13.41%) is crossed almost vertically -- and every step up costs
         # the island, whose rock texture fell 13.20 -> 2.84 between 1.280 and 1.460 as the
         # cliffs crushed into shadow. Raising the sky dome 2.4x (this cycle, kept) was the
         # right half of the fix and moved rule 4 from 0.17% to 0.77%; the rest has to come
         # from the island being genuinely sunlit, not from the curve. See the state file.
         # RE-SOLVED for the aerial's own sun (bearing 65 -> 245, so the faces the camera sees
         # are lit rather than backlit -- that change alone passed rule 1b and took rock texture
         # to 13.84 against a 14.1 gate). A lit island widens the range: measured mean 120.2
         # against 92.4, p05 13.7 against 21.5, contrast 14.66 against 9.43. Gain down for the
         # mean, contrast down to bring the two ends toward each other.
         # PARKED at 0.31 / 1.280 with the sun back at bearing 65, after 3 cycles.
         #
         # Lighting the faces the camera sees (sun 65 -> 245) did exactly what the diagnosis
         # promised in ISOLATION -- rule 1b passed, rock texture 13.25 -> 13.84 against a 14.1
         # gate, rule 4 0.77% -> 2.62% -- but a lit island widens the frame's range and no grade
         # recovered it: contrast 1.280 -> 14.66, 1.030 -> 12.77, 0.780 -> 6.19, against a
         # 7.37-12.29 band, and every setting that fixed one end broke the other (0.25 crushed
         # rule 1b to 71.6; 0.78 dropped rock texture to 7.81). Net 15 gates at bearing 65
         # against 17-20 at 245, so the old sun is kept.
         #
         # The real conclusion, for whoever picks this up: this frame wants a sun that lights
         # the island WITHOUT widening the frame -- i.e. more ambient fill on the shadow side,
         # not a different key. That is the same conclusion the cove reached, and it is blocked
         # on the same thing: the fill that would do it is shadowless and greys the rock.
         # Rule 9 is 0.25 short (6.65 against 6.90) and this shot has tonal headroom: frame
         # contrast measures 10.77 against a 7.37-12.29 band. Block std scales with contrast
         # and the mean is untouched by it, so 1.280 -> 1.360 is the one lever that closes the
         # gap without disturbing anything the earlier cycles established.
         # Cycle 2. Contrast 1.360 took rule 9 to 6.88 against 6.90 -- two hundredths -- but
         # pushed frame contrast to 12.44 past its 12.29 ceiling. Block std is an ABSOLUTE luma
         # measure, so GAIN raises it too, and gain barely moves the p95:p05 RATIO the tonal
         # gate reads. Contrast back inside the band, gain up to carry the texture.
         # PARKED at 0.35 / 1.300 after 3 cycles. Rule 9 sits at 6.70 against 6.90 -- 0.2 short
         # -- and gain cannot close it: 0.40 blew rule 4 to 16.66% and washed the island so hard
         # that rock texture COLLAPSED to 2.17, which is the same trap as the contrast route.
         # The remaining 0.2 is a texture problem, not a grade one.
         "fov": 68.0, "exposure": 0.35, "contrast": 1.300, "saturation": 1.02,
         "pairs": "ideal-01-island-from-sea"},
    ]


BASE_EXPOSURE = 1.0          # what build_level.py pins both ends of the lock to
SHOTS_LIST = []


def set_exposure(mult):
    """
    Scale the locked exposure for one shot.

    Exposure is locked by pinning auto_exposure min and max brightness to the same value, so
    shifting it means moving BOTH together -- moving one turns the lock back into an
    auto-exposure range and the frame starts adapting to its own content again, which is the
    thing the lock exists to prevent.
    """
    # Driven through auto_exposure_bias, in STOPS.
    #
    # The first attempt moved auto_exposure_min/max_brightness instead. It reported every write
    # as applied, with no errors, and the rendered frame came back byte-identical -- another
    # "succeeded and did nothing". Bias is the control UE actually adds on top of the computed
    # exposure, and build_level already sets override_auto_exposure_bias, so it is the lever
    # with a path to the renderer.
    #
    # The override flags are re-asserted here rather than assumed: a value written to a
    # PostProcessSettings field whose override bit is false is silently ignored, which is
    # exactly how a change reports success and changes nothing.
    stops = math.log(max(mult, 1e-6), 2.0)

    # THE VIEWPORT IS WHAT GETS CAPTURED, and it does not read the volume.
    #
    # `aim()` drives the editor viewport camera via set_level_viewport_camera_info, and the
    # editor viewport applies its own fixed exposure. Writing auto_exposure_bias to the
    # unbound PostProcessVolume therefore reported applied AND read back correct AND changed
    # nothing in the frame -- two full render cycles spent on a control with no path to the
    # pixels. The console variable does have one.
    try:
        unreal.SystemLibrary.execute_console_command(
            unreal.EditorLevelLibrary.get_editor_world(),
            "r.EyeAdaptation.ExposureOffset %.4f" % stops)
        res["steps"].append({"step": "exposure_cvar",
                             "cmd": "r.EyeAdaptation.ExposureOffset %.4f" % stops})
    except Exception as e:
        res["errors"].append("exposure cvar: %s" % str(e)[:140])

    applied, volumes = {}, 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not isinstance(a, unreal.PostProcessVolume):
            continue
        volumes += 1
        s_ = a.get_editor_property("settings")
        for prop, val in (("auto_exposure_bias", float(stops)),
                          ("auto_exposure_min_brightness", float(BASE_EXPOSURE * mult)),
                          ("auto_exposure_max_brightness", float(BASE_EXPOSURE * mult))):
            try:
                s_.set_editor_property(prop, val)
                s_.set_editor_property("override_" + prop, True)
                applied[prop] = round(val, 4)
            except Exception as e:
                applied[prop] = "FAILED: %s" % str(e)[:80]
        a.set_editor_property("settings", s_)
        # Read it back off the actor, not off the local copy -- the copy always agrees with
        # itself and proves nothing about what the volume now holds.
        try:
            applied["readback_bias"] = round(
                float(a.get_editor_property("settings").get_editor_property(
                    "auto_exposure_bias")), 4)
        except Exception as e:
            applied["readback_bias"] = "FAILED: %s" % str(e)[:80]
    res["steps"].append({"step": "exposure", "mult": mult, "stops": round(stops, 3),
                         "volumes": volumes, "applied": applied})
    return applied


SHOT_CAM = None


def ensure_camera():
    """
    One real CameraActor, reused for every shot.

    Two things this project has been declaring per shot were never reaching the renderer,
    because `set_level_viewport_camera_info` only carries a POSITION and a ROTATION:

      * FOV was never applied at all. It sat in the shot dicts and in the result JSON, and
        every frame ever rendered here used the editor viewport's default. The change from
        106 to 88 degrees did nothing, and the barrel distortion blamed on 106 was the default.
      * Exposure could not be applied. Three mechanisms on the PostProcessVolume were tried
        over three render cycles -- min/max brightness, auto_exposure_bias verified by readback
        at -1.3219, and r.EyeAdaptation.ExposureOffset -- and all three produced byte-identical
        frames, because the editor viewport applies its own exposure and ignores the volume.

    A CameraActor carries both. Piloting it makes the viewport adopt its transform, its FOV and
    its post-process settings, so the capture finally renders what the shot list describes.
    """
    global SHOT_CAM
    if SHOT_CAM is not None:
        return SHOT_CAM
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "ShotCamera":
            SHOT_CAM = a
            return SHOT_CAM
    SHOT_CAM = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.CameraActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    SHOT_CAM.set_actor_label("ShotCamera")
    return SHOT_CAM


def aim(shot):
    # Framings are authored in UNITY coordinates so they can be compared with the Unity
    # shot list; the conversion happens here, once.
    p = list(unity_to_ue_vec(shot["pos"]))
    t = list(unity_to_ue_vec(shot["look"]))
    d = unreal.Vector(t[0] - p[0], t[1] - p[1], t[2] - p[2])
    rot = unreal.MathLibrary.conv_vector_to_rotator(d)

    applied = {}
    # Dapple de-blocking (breadth-first L-70, assets 1/6): the canopy shadow is load-bearing
    # (measured three times) but its cells are blocky shadow-map aliasing. Quadrupling CSM
    # resolution keeps the dapple and refines its shapes toward leaf-shadow scale.
    try:
        unreal.SystemLibrary.execute_console_command(
            unreal.EditorLevelLibrary.get_editor_world(), "r.Shadow.MaxCSMResolution 4096")
        applied["csm_res"] = 4096
    except Exception as e:
        res["errors"].append("csm cvar: %s" % str(e)[:100])
    cam = ensure_camera()
    cam.set_actor_location_and_rotation(unreal.Vector(*p), rot, False, False)
    cc = cam.get_component_by_class(unreal.CameraComponent)
    if cc is None:
        res["errors"].append("ShotCamera has no CameraComponent")
    else:
        try:
            cc.set_editor_property("field_of_view", float(shot["fov"]))
            applied["fov_set"] = float(shot["fov"])
        except Exception as e:
            res["errors"].append("fov: %s" % str(e)[:120])

        # Exposure, on the camera where the viewport will actually read it.
        mult = max(float(shot.get("exposure", 1.0)), 1e-6)
        stops = math.log(mult, 2.0)
        try:
            pp = cc.get_editor_property("post_process_settings")
            pp.set_editor_property("auto_exposure_method",
                                   unreal.AutoExposureMethod.AEM_HISTOGRAM)
            pp.set_editor_property("override_auto_exposure_method", True)
            # The MULTIPLIER GOES IN THE CLAMP, not in the bias.
            #
            # Pinning min = max = 1.0 and then adding a bias does nothing: UE clamps the
            # adapted value into [min, max], and a range of zero width discards whatever the
            # bias contributed. That is why the cove read back bias 0.903 and rendered
            # byte-identical -- applied, verified, and clamped straight back out again.
            #
            # min/max are the luminance the exposure maps to middle grey, so DIVIDING them by
            # the multiplier is what brightens the frame: a lower target means more exposure.
            # Bias stays at zero so there is exactly one lever.
            # BRIGHTNESS VIA color_gain, because auto-exposure does not reach this capture.
            #
            # Every auto-exposure route has now been tried and verified inert here: on the
            # PostProcessVolume (min/max, bias, and the r.EyeAdaptation.ExposureOffset cvar),
            # and on the camera itself (bias, then the multiplier moved into the clamp). All
            # were applied, several were confirmed by readback, and every one rendered
            # byte-identical. The editor viewport supplies its own exposure and ignores the
            # auto-exposure fields entirely.
            #
            # What DOES reach the frame is the colour grade -- contrast and saturation on this
            # same camera changed the render measurably. color_gain lives in that same grading
            # block and is a straight multiply, which is exactly the brightness control needed.
            # Using the channel that demonstrably works beats a fourth attempt at the one that
            # does not.
            pp.set_editor_property("color_gain",
                                   unreal.Vector4(mult, mult, mult, 1.0))
            pp.set_editor_property("override_color_gain", True)
            # Per-shot GRADE, not just per-shot exposure. Contrast and saturation are the two
            # controls the reference comparison actually grades on, and the two shots want
            # opposite values for both.
            con = float(shot.get("contrast", 1.0))
            sat = float(shot.get("saturation", 1.0))
            pp.set_editor_property("color_contrast", unreal.Vector4(con, con, con, 1.0))
            pp.set_editor_property("override_color_contrast", True)
            pp.set_editor_property("color_saturation", unreal.Vector4(sat, sat, sat, 1.0))
            pp.set_editor_property("override_color_saturation", True)
            cc.set_editor_property("post_process_settings", pp)
            cc.set_editor_property("post_process_blend_weight", 1.0)
            applied["exposure_mult"] = round(mult, 4)

            applied["contrast"] = con
            applied["saturation"] = sat
            # The derived clip ceiling, in the result JSON next to the numbers that set it.
            # Feature 8 budgets 3-9% of frame above V0.9; a ceiling at or below 0.9 makes
            # that budget unreachable no matter what the lights do, so this is checked here
            # rather than discovered again from a histogram.
            applied["clip_ceiling_v"] = clip_ceiling_v(con, mult)
            if applied["clip_ceiling_v"] < 0.90:
                res["errors"].append(
                    "%s: grade caps the frame at V%.3f, so the reference's 3-9%% highlight "
                    "share is unreachable (contrast %.3f, gain %.3f)"
                    % (shot["name"], applied["clip_ceiling_v"], con, mult))
        except Exception as e:
            res["errors"].append("camera exposure: %s" % str(e)[:140])

        # Read BOTH back off the component. The whole reason this function exists is that
        # values were being set on things that never fed the renderer.
        try:
            applied["fov_readback"] = round(
                float(cc.get_editor_property("field_of_view")), 2)
            applied["contrast_readback"] = round(float(
                cc.get_editor_property("post_process_settings").get_editor_property(
                    "color_contrast").x), 3)
            applied["gain_readback"] = round(float(
                cc.get_editor_property("post_process_settings").get_editor_property(
                    "color_gain").x), 4)
        except Exception as e:
            applied["readback"] = "FAILED: %s" % str(e)[:100]

    # Pilot it, so the viewport becomes this camera rather than merely standing where it does.
    piloted = False
    try:
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).pilot_level_actor(cam)
        piloted = True
    except Exception as e:
        res["errors"].append("pilot: %s" % str(e)[:140])
    applied["piloted"] = piloted

    # Fallback: if piloting is unavailable the framing must still be right, even though FOV
    # and exposure would then be lost again.
    if not piloted:
        unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(*p), rot)
    try:
        unreal.EditorLevelLibrary.editor_set_game_view(True)
    except Exception:
        pass
    res["steps"].append({"step": "aim", "shot": shot["name"], "applied": applied})


def pending_shaders():
    """
    Remaining shader compile jobs, and WHETHER WE COULD ACTUALLY ASK.

    The first version swallowed the exception and returned 0, so when the API was not there it
    reported "no shaders pending" forever and the wait was skipped entirely. Captures then
    happened about five seconds after the level opened -- before any newly edited material had
    compiled -- and five consecutive renders came back byte-identical while the material assets
    demonstrably changed. A probe that cannot fail is not a probe.
    """
    for owner, fn in ((unreal.SystemLibrary, "get_num_pending_shader_compile_jobs"),
                      (getattr(unreal, "ShaderCompilerLibrary", None), "get_num_remaining_jobs")):
        if owner is None:
            continue
        try:
            return int(getattr(owner, fn)()), True
        except Exception:
            continue
    return 0, False


def clear_saved_shots():
    """
    Empty the engine's screenshot folder before capturing.

    HighResShot writes into Saved/Screenshots with its own naming, and this script picks the
    newest file back out. Leaving old captures there means a run that fails to write can copy
    a PREVIOUS frame instead and report success -- which is exactly what happened: two renders
    with completely different cliff materials produced byte-identical statistics. The Unity
    harness clears its shot folder before every capture for this reason; this one now does too.
    """
    n = 0
    for p_ in glob.glob(os.path.join(SAVED_SHOTS, "**", "*.png"), recursive=True):
        try:
            os.remove(p_)
            n += 1
        except Exception:
            pass
    step("cleared_saved_screenshots", removed=n)
    return n


def newest_saved_png(after_ts):
    best, best_t = None, 0
    for p in glob.glob(os.path.join(SAVED_SHOTS, "**", "*.png"), recursive=True):
        t = os.path.getmtime(p)
        if t >= after_ts and t > best_t:
            best, best_t = p, t
    return best


def finish():
    # F1's gate: if the tunables declare two different per-shot suns but every captured shot
    # recorded the same applied rotation, the rotation never took and both frames rendered
    # under one sun. That is exactly the class of silently-inert change (FOV, exposure) this
    # file's own history documents, so it fails the run rather than warning.
    per = tunables().get("per_shot_sun") or {}
    if len({(round(v["bearing"], 1), round(v["elevation"], 1)) for v in per.values()}) > 1:
        applied = {json.dumps(s.get("sun", {}).get("applied"), sort_keys=True)
                   for s in res["shots"] if s.get("sun")}
        if len(res["shots"]) > 1 and len(applied) <= 1:
            res["errors"].append(
                "PER-SHOT SUN INERT: per_shot_sun declares different suns but every shot "
                "recorded the same applied rotation %s" % (list(applied) or ["<none>"])[0])
    res["ok"] = (len(res["shots"]) == len(SHOTS_LIST)
                 and all(s.get("bytes", 0) > 20000 for s in res["shots"])
                 and not any("PER-SHOT SUN INERT" in e for e in res["errors"]))
    res["shader_query_available"] = state.get("shader_query_ok")
    res["elapsed_s"] = round(time.time() - state["t0"], 1)
    with open(RESULT, "w") as fh:
        json.dump(res, fh, indent=2, default=str)
    log("wrote " + RESULT)
    try:
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
    except Exception:
        pass
    unreal.SystemLibrary.quit_editor()


def tick(delta):
    """One small step per frame. Between calls the engine gets to draw."""
    try:
        st = state
        st["ticks"] += 1

        if st["phase"] == "boot":
            # A generous FIXED floor as well as the shader query. When the query is
            # unavailable there is nothing else stopping the capture happening before the
            # materials have compiled, and that failure is silent and total.
            n, queryable = pending_shaders()
            st["shader_query_ok"] = queryable
            floor = 90 if queryable else 900          # ~1.5 s vs ~15 s of ticks
            if st["ticks"] < floor:
                return
            if queryable and n > 0:
                if st["ticks"] % 120 == 0:
                    log("shaders remaining: %s" % n)
                return
            step("ready", ticks=st["ticks"], shaders=n, shader_query_available=queryable)
            st["phase"] = "aim"
            return

        if st["phase"] == "aim":
            if st["i"] >= len(SHOTS_LIST):
                finish()
                return
            set_exposure(SHOTS_LIST[st["i"]].get("exposure", 1.0))
            # Per-shot sun BEFORE the camera settle, so shadow maps, the recaptured skylight
            # and temporal effects all converge on the new light during the same wait.
            st["sun_rec"] = apply_shot_sun(SHOTS_LIST[st["i"]]["name"])
            # A moved sun needs more settling than a moved camera: the skylight recapture is
            # asynchronous and CSM caches rebuild over several frames. 45 ticks was measured
            # sufficient for camera moves; give a sun move 4x that.
            st["settle_floor"] = 180 if st["sun_rec"].get("changed") else 45
            aim(SHOTS_LIST[st["i"]])
            st["waited"] = 0
            st["phase"] = "settle"
            return

        if st["phase"] == "settle":
            # Let temporal effects and streaming converge on the new viewpoint before asking
            # for the frame; a shot taken on the first frame after a big camera move is
            # darker and blurrier than the scene actually is.
            st["waited"] += 1
            if st["waited"] > st.get("settle_floor", 45):
                st["shot_t0"] = time.time() - 1.0
                unreal.SystemLibrary.execute_console_command(
                    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
                    "HighResShot 1920x1080")
                st["waited"] = 0
                st["phase"] = "collect"
            return

        if st["phase"] == "collect":
            st["waited"] += 1
            src = newest_saved_png(st["shot_t0"])
            if src and os.path.getsize(src) > 0:
                shot = SHOTS_LIST[st["i"]]
                dst = os.path.join(SHOTS, shot["name"] + ".png")
                os.makedirs(SHOTS, exist_ok=True)
                try:
                    shutil.copyfile(src, dst)
                except Exception as e:
                    res["errors"].append("copy %s: %s" % (shot["name"], e))
                size = os.path.getsize(dst) if os.path.isfile(dst) else 0
                rec = {"name": shot["name"], "pairs": shot["pairs"], "bytes": size,
                       "src": src, "pos_unity_m": shot["pos"],
                       "pos_ue_uu": list(unity_to_ue_vec(shot["pos"])), "fov": shot["fov"], "exposure": shot.get("exposure", 1.0),
                       "settle_ticks": st.get("settle_floor", 45),
                       "sun": st.get("sun_rec")}
                res["shots"].append(rec)
                step("shot", shot=rec)
                st["i"] += 1
                st["phase"] = "aim"
            elif st["waited"] > 600:
                res["errors"].append("timed out waiting for HighResShot of "
                                     + SHOTS_LIST[st["i"]]["name"])
                st["i"] += 1
                st["phase"] = "aim"
            return

    except Exception:
        res["errors"].append(traceback.format_exc())
        finish()


try:
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    els.load_level(LEVEL)
    step("level_loaded", level=LEVEL)
    SHOTS_LIST = framings(cfg())
    os.makedirs(SHOTS, exist_ok=True)
    clear_saved_shots()
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    log("tick callback registered; %d shots queued" % len(SHOTS_LIST))
except Exception:
    res["errors"].append(traceback.format_exc())
    with open(RESULT, "w") as fh:
        json.dump(res, fh, indent=2, default=str)
    unreal.SystemLibrary.quit_editor()
