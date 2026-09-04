"""
Build the Unity island into a level, light it, and render the two hero framings.

Run headless (needs a real RHI -- rendering with -NullRHI writes black frames that look
exactly like captures that worked):
    UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script=build_level.py -unattended -nosplash

WHAT THIS OWNS
    Placement of the imported meshes, the light rig, the sky, the fog, the post volume, and
    the cameras. It does NOT own shapes -- those come from Unity -- and it does not author
    materials, which make_materials.py builds.

THE TWO FRAMINGS
    Matched to the reference images, because a render taken from somewhere else cannot be
    compared with them at all. Everything is derived from config_echo.json so the cameras
    follow the cove if it is ever resized, rather than quietly framing empty water.

RENDERING
    A SceneCaptureComponent2D into a render target, exported to PNG. This works inside a
    commandlet, which Movie Render Queue does not.
"""
import unreal, os, sys, json, math, traceback
if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_axes import unity_to_ue

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
SHOTS = r"C:\Users\User\Desktop\seaplane-vr-game\renders\unity_bridge"
RESULT = os.path.join(HERE, "build_level_result.json")

PKG = "/Game/Generated/UnityIsland"
GEO = PKG + "/Geometry/island/StaticMeshes"
MAT = PKG + "/Materials"
LEVEL = "/Game/Generated/UnityIsland/Maps/L_UnityIsland"

M = 100.0          # metres -> Unreal units
res = {"steps": [], "errors": [], "shots": []}


def step(name, **kw):
    kw["step"] = name
    res["steps"].append(kw)
    unreal.log("[level] %s %s" % (name, json.dumps(kw, default=str)[:400]))


def srgb8_to_linear(c):
    """
    One sRGB byte -> linear float. Every colour that enters this rig has to go through here.

    docs/look/light-grade.md quotes its swatches as sRGB hex sampled off the reference PNGs
    (#685c52, #454950, #92b7d9 ...). Everything Unreal consumes -- LinearColor, material
    constants -- is LINEAR. Dividing by 255 and calling it done is how a warm shade becomes a
    grey one: the transfer is steepest in the shadows, exactly where signature cue 1 lives, so
    the naive route squashes the R-B gap that CARRIES the warmth.

    Kept as a function rather than as inline arithmetic because the numbers then appear once
    and can be checked against the comment that quotes them.
    """
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def look_tunables():
    """
    The handful of numbers that get iterated on while matching the references.

    In a file rather than in this script, because tuning a look is a loop and editing code
    between every render invites a stray change nobody notices. Defaults here are the
    starting point, not the answer.
    """
    d = {
        # Raised 3.0 -> 10.0 together with the bounce cut. The two are one change: the fill
        # was supplying ~86% of the cove wall and the key ~6%, which is why a sunlit wall
        # measured a lit:shade ratio of 1.04. Cutting the fill without raising the key would
        # have produced the same formless wall, only darker.
        # A DEEP POTHOLE IS SHADED, and that is geometry rather than a lighting bug.
        #
        # At 46 degrees a 112 m rim throws a 108 m shadow across a cove 124 m wide, so almost
        # the whole interior sits in its own shade. That is why the cove wall stayed at luma 52
        # through an exposure rebuild, a fill rebuild, four rounds of material work and the sun
        # bearing fix -- none of them could light a surface the rim was blocking.
        #
        # 64 degrees drops the shadow to 55 m and lets the sun onto the far wall and the pool.
        # It is an art-direction choice, not a physical correction: the reference cove interior
        # is brightly lit, which a low sun over a wall this tall cannot produce.
        "sun_elevation_override": 64.0,
        "sun_intensity": 18.0,          # lux. With exposure locked at 1.0, this lands the lit
                                       # limestone in the 130-180 luma band the project grades on.
        "sun_color": [255, 246, 232],
        # The warm bounce, as a directional fill. Elevation is POSITIVE because this light
        # points up: it stands in for light already scattered off sand and shallow water.
        "fill_intensity": 2.2,
        "fill_elevation": 22.0,
        "fill_color": [255, 214, 168],
        "cove_fill_intensity": 90000.0,
        "skylight_intensity": 1.0,
        # Raised 0.002 -> 0.011. Two reasons, one measured and one structural.
        #
        # Measured: the open ocean occupies 31% of the aerial at rgb(0, 18, 80), a saturated
        # near-black navy. The reference's two most-occupied cells are rgb(62, 71, 78) and
        # rgb(35, 46, 54) -- far lighter, far less saturated. Reference sea gets its brightness
        # from haze and sun glitter, not from base colour, and this scene had neither.
        #
        # Structural: SkyAtmosphere's aerial perspective is the "proper" tool here, and it does
        # not bind -- `aerial_perspective_view_distance_scale` reports "Failed to find property"
        # on this engine build. Height fog does reach the same end and is known to work, so the
        # haze is bought where it can actually be paid for. Start distance stays at 250 m, which
        # is beyond the cove's 94 m sightlines, so the interior is unaffected.
        "fog_density": 0.011,
        "fog_start_m": 250.0,
        # THE COLOUR OF DISTANT SHADE, expressed as the colour of the distant sky.
        #
        # Was a bare literal at the set site. Promoted to a tunable because it is the ONE
        # lever this rig has on far-shade hue, and the reference makes far-shade hue an
        # identity decision rather than a detail.
        #
        # light-grade.md feature 6: "fog colour IS the horizon sky colour (the far sea
        # converges on #92b7d9 ~= sky-at-horizon #9abfde)" -- which is the design already in
        # this file, so this changes no structure. What the spec adds is a HUE LAW: sky and
        # sea stay pinned at 206-211 from zenith to horizon, and the far shade planes land at
        # #454950 (H218) and #2f3b3e (H192) precisely because the sky is what lights them.
        # Ours does neither: the aerial's shaded cliff samples #3b3b3b at S0.00, and
        # "nowhere in any frame is a shadow desaturated grey".
        #
        # #b0c4d8 = RGB(176, 196, 218) -> H211, S0.193, V0.855. The OLD literal (0.50, 0.56,
        # 0.66) is sRGB(188, 197, 212) -> H218, S0.113, V0.831. So the value is held, the hue
        # moves 7 deg to land INSIDE the reference's pinned 206-211 band, and the saturation
        # does the work: 0.113 -> 0.193. That is the reference's own law for distance --
        # "desaturation, not hue drift" (feature 5) -- run backwards.
        #
        # sRGB -> linear, checkable by hand:
        #   176/255 = 0.6902 -> ((0.6902 + 0.055)/1.055)^2.4 = 0.7063^2.4 = 0.434
        #   196/255 = 0.7686 -> ((0.7686 + 0.055)/1.055)^2.4 = 0.7807^2.4 = 0.552
        #   218/255 = 0.8549 -> ((0.8549 + 0.055)/1.055)^2.4 = 0.8625^2.4 = 0.701
        #
        # KNOWN HAZARD, recorded because this is a partial re-tread of a reverted change:
        # (0.42, 0.56, 0.70) = sRGB(173, 197, 218) -- only slightly bluer than this -- was
        # tried and reverted for making the cliffs read B > G > R. It was tried at
        # fog_density 0.011 / start 250 m; the override file now runs 0.0055 / 350 m, about
        # 2.5x less optical depth over an island 760 m out. This sits roughly 60% of the way
        # back toward it, and what makes that defensible is the asymmetry the old attempt did
        # not have room to exploit: for the same additive inscatter a LIT cliff at V0.61
        # barely moves while a SHADED one at V0.15 goes steel-blue. That asymmetry is
        # signature cue 1's far half. If the lit cliffs come back blue, this is the first
        # thing to revert, to [180, 196, 215].
        "fog_color": [176, 196, 218],
        "exposure_lock": 1.0,
        "saturation": 1.10,
        "contrast": 1.05,
    }
    # THE FILE WINS, AND THAT HAS TO BE VISIBLE.
    #
    # `d.update(...)` means any key present in look_tunables.json silently replaces the default
    # above. That is the intended design -- tuning a look is a loop and editing code between
    # renders invites stray changes -- but it cost a whole session here: sun_intensity was
    # edited in this file from 3.0 to 10.0 to 18.0 across three render cycles while the JSON
    # held 3.2, so the sun never moved and every conclusion drawn from those frames was drawn
    # about a scene nobody had actually changed. fog_density went the same way, 0.011 in code
    # against 0.001 in the file.
    #
    # So the overrides are now RECORDED, and the result carries both values.
    p = os.path.join(HERE, "look_tunables.json")
    if os.path.isfile(p):
        try:
            with open(p) as fh:
                over = json.load(fh)
            # UNDERSCORE KEYS ARE PROSE, NOT TUNABLES.
            #
            # JSON has no comments, so the override file could not say WHY any of its values
            # differed from the defaults below -- and this is the file whose silent overrides
            # already cost a whole session (see the block above). `_notes` carries that
            # reasoning next to the numbers it explains; stripping the underscore keys here
            # keeps them out of the tunables dict and out of the override diff, so the diff
            # still shows only real value changes.
            over = {k: v for k, v in over.items() if not k.startswith("_")}
            res["tunable_overrides"] = {k: {"code": d.get(k), "file": v}
                                        for k, v in over.items() if d.get(k) != v}
            d.update(over)
        except Exception as e:
            res["errors"].append("look_tunables.json unreadable: %s" % e)
    res["look_tunables"] = d
    return d


def cfg():
    p = os.path.join(EXPORT, "config_echo.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    res["errors"].append("no config_echo.json; falling back to defaults")
    return {}


# ----------------------------------------------------------------- level

def new_level():
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ok = els.new_level(LEVEL)
    step("new_level", path=LEVEL, ok=bool(ok))
    return els



def world_ctx():
    """The editor world, for APIs that demand a world context object."""
    try:
        return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    except Exception as e:
        res["errors"].append("no editor world: %s" % e)
        return None


def comp(actor, cls, label):
    """
    Component lookup by CLASS, not by property name.

    The convenience accessors (actor.directional_light_component and friends) are renamed
    between engine versions; get_component_by_class is stable and fails loudly when the
    component genuinely is not there.
    """
    if actor is None:
        res["errors"].append("no actor for " + label)
        return None
    try:
        c = actor.get_component_by_class(cls)
        if c is None:
            res["errors"].append("no %s on %s" % (cls.__name__, label))
        return c
    except Exception as e:
        res["errors"].append("component lookup %s: %s" % (label, e))
        return None


def spawn(cls, loc=(0, 0, 0), rot=(0, 0, 0), label=None):
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(
        cls, unreal.Vector(*loc), unreal.Rotator(*rot))
    if a and label:
        try:
            a.set_actor_label(label)
        except Exception:
            pass
    return a


def place_meshes():
    """
    The meshes carry world transforms already -- Unity baked them in -- so every one goes
    down at the origin. Anything placed with an offset here would put the water somewhere
    other than where the seabed says it is.
    """
    placed = {}
    for name in ("Cliffs", "Plateau", "Seabed", "Arch", "Water"):
        path = "%s/%s" % (GEO, name)
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if mesh is None:
            res["errors"].append("missing mesh " + path)
            continue
        actor = spawn(unreal.StaticMeshActor, (0, 0, 0), (0, 0, 0), "SM_" + name)
        smc = comp(actor, unreal.StaticMeshComponent, "SM_" + name)
        if smc is None:
            continue
        smc.set_static_mesh(mesh)
        try:
            smc.set_editor_property("cast_shadow", True)
            # The sea sheet is 40 km across; shadowing from it buys nothing and costs a lot.
            if name == "Water":
                smc.set_editor_property("cast_shadow", False)
                # And it is PERFECTLY FLAT, so its bounding box has zero thickness in Z.
                # Unreal culls that: the mesh imports with the right vertex count, the right
                # material and "visible: True", and is simply never drawn -- a flat unlit
                # magenta material on it rendered 0% magenta, which is how it was caught.
                # Inflating the bounds gives the culler something to intersect.
                smc.set_editor_property("bounds_scale", 4.0)
        except Exception as e:
            res["errors"].append("shadow flag %s: %s" % (name, e))
        mat = mesh.get_material(0)
        placed[name] = {
            "material": mat.get_name() if mat else None,
            "verts": mesh.get_num_vertices(0),
        }
    step("meshes_placed", placed=placed)
    return placed


def light_rig(c):
    look = c.get("sun", {})
    t0 = look_tunables()
    # Unity's 54 deg puts the cove interior almost entirely in its own shade -- physically
    # right for a deep pothole, and not what the references show, which are plainly sunlit
    # inside. The sun angle is therefore an ART decision on this side and overridable here.
    elev = float(t0.get("sun_elevation_override") or look.get("elevationDeg", 54.0))
    bearing = float(t0.get("sun_bearing_override") or look.get("bearingDeg", 148.0))

    # Unity: elevation above horizon, bearing clockwise from north. Unreal: pitch negative
    # points down. Set by NAME rather than by positional Rotator(a, b, c) -- the argument
    # order is roll/pitch/yaw, which is not the order anyone reads it in, and a sun pointing
    # at the horizon instead of down looks like a broken sky rather than a swapped argument.
    # THE SUN WAS 90 DEGREES OUT, from the first render to this one.
    #
    # `yaw = bearing` reads as obviously right and is obviously wrong once the axis mapping is
    # carried through. A Unity bearing B puts the sun at horizontal (sin B, cos B), so light
    # TRAVELS along -(sin B, cos B). Mapping that to Unreal (X = x, Y = -z) gives a travel
    # vector of (-sin B, cos B), whose atan2 is B + 90 -- not B.
    #
    # Measured from the readback: with the config asking for bearing 200, the sun was actually
    # at bearing 110. The cove opens on bearing 20, so the wall the camera looks at was being
    # lit edge-on at best and was mostly backlit, which is why that frame stayed dark through
    # every exposure and fill change, and why the cliffs read blue -- they were lit by sky
    # because they were never really lit by sun.
    #
    # forward_z was gated from the start and always passed: it only ever proved the sun pointed
    # DOWNWARD. Nothing checked which way round the compass it pointed.
    sun = spawn(unreal.DirectionalLight, (0, 0, 20000), (0, 0, 0), "Sun")
    rot = unreal.Rotator()
    rot.set_editor_property("pitch", -elev)
    rot.set_editor_property("yaw", bearing + 90.0)
    rot.set_editor_property("roll", 0.0)
    sun.set_actor_rotation(rot, False)

    sc = comp(sun, unreal.DirectionalLightComponent, "Sun")
    if sc is None:
        raise RuntimeError("no DirectionalLightComponent - cannot light the scene")

    # Read it back. The whole frame's modelling depends on this vector, and it is exactly the
    # kind of thing that is wrong by ninety degrees without ever raising.
    try:
        actual = sun.get_actor_rotation()
        fwd = sun.get_actor_forward_vector()
        res["sun"] = {
            "requested_elev": elev, "requested_bearing": bearing,
            "actual_pitch": round(actual.pitch, 2), "actual_yaw": round(actual.yaw, 2),
            "forward_z": round(fwd.z, 3),
        }
        # Forward is the direction light travels: it must point DOWNWARD.
        if fwd.z > -0.2:
            res["errors"].append(
                "sun points along the horizon (forward.z=%.3f) - the scene will not model" % fwd.z)

        # And it must point the right way round the COMPASS. Convert the forward vector back
        # into a Unity bearing and compare with what was asked for. This is the gate that was
        # missing while the sun sat 90 degrees away from its configured bearing for the whole
        # project: every render was lit from the wrong quarter and nothing said so.
        ux, uz = fwd.x, -fwd.y                      # UE -> Unity horizontal
        actual_bearing = math.degrees(math.atan2(-ux, -uz)) % 360.0
        err = abs((actual_bearing - (bearing % 360.0) + 180.0) % 360.0 - 180.0)
        res["sun"]["actual_bearing"] = round(actual_bearing, 1)
        res["sun"]["bearing_error_deg"] = round(err, 1)
        if err > 2.0:
            res["errors"].append(
                "sun is at bearing %.1f but %.1f was requested (%.1f deg out) - the frame is "
                "lit from the wrong quarter" % (actual_bearing, bearing % 360.0, err))
    except Exception as e:
        res["errors"].append("sun readback: %s" % e)

    t = look_tunables()
    sc.set_editor_property("intensity", float(t["sun_intensity"]))
    sc.set_editor_property("light_color", unreal.Color(*t["sun_color"]))
    try:
        sc.set_editor_property("dynamic_shadow_distance_movable_light", 250000.0)  # 2.5 km
        sc.set_editor_property("dynamic_shadow_cascades", 4)
        sc.set_editor_property("cascade_distribution_exponent", 3.0)
    except Exception as e:
        res["errors"].append("cascades: %s" % e)
    try:
        sc.set_editor_property("atmosphere_sun_light", True)
    except Exception:
        pass

    # ---------------------------------------------------------------- warm bounce, as a LIGHT
    #
    # The cliffs measured rgb(42, 72, 87): B > G > R, a BLUE rock. Limestone must read R > G > B.
    # The cause is that a real-time-capture skylight IS the sky, so it is blue and ignores its
    # own light_color, and every surface the sun does not reach is lit only by it.
    #
    # The old answer was a flat Emissive term in the material, which warmed the rock and
    # destroyed its form at the same time -- it is unlit and direction-blind, so it cannot do
    # anything else. A second directional light does the same warming job and still MODELS:
    # faces turned toward it are lit, faces turned away are not.
    #
    # Aimed up and back along the sun's own bearing, because that is where the real bounce comes
    # from -- hot sand and bright shallow water below and in front of the rock. Shadows OFF: a
    # fill that casts shadows produces a second, contradictory set of them, and this light is
    # standing in for light that has already scattered.
    fill = spawn(unreal.DirectionalLight, (0, 0, 19000), (0, 0, 0), "BounceFill")
    frot = unreal.Rotator()
    frot.set_editor_property("pitch", float(t["fill_elevation"]))   # positive = pointing UP
    # SAME bearing as the sun, not the opposite one.
    #
    # Aiming it at bearing + 180 seemed right -- fill the side the sun misses -- and it is
    # exactly wrong. That makes a second KEY light on the shadow side, and the measurement said
    # so immediately: lit:shade INVERTED to 0.46, the shaded wall reading 106 against the
    # sunlit wall's 49.
    #
    # Real bounce does not come from behind. It comes off the hot sand and bright shallow water
    # IN FRONT OF the cliff, which are lit by the sun, so it arrives from the sun's own bearing
    # and from below. Pointing up at the sun's bearing lifts the undersides and lower faces of
    # exactly the surfaces the sun is already modelling, which is what deepens the form instead
    # of cancelling it.
    frot.set_editor_property("yaw", bearing + 90.0)   # same convention as the sun; see above
    frot.set_editor_property("roll", 0.0)
    fill.set_actor_rotation(frot, False)
    fc = comp(fill, unreal.DirectionalLightComponent, "BounceFill")
    if fc is not None:
        # THIS LIGHT OWNS THE HUE OF NEAR SHADE, and its colour is already right.
        #
        # light-grade.md, signature cue 1: near shade keeps the local hue and darkens while
        # GAINING saturation -- shadow on sand #534637 is H32 against lit sand's own H32,
        # bed-underside shadow #685c52 is H27, deep crevice #2d2b25 is H45. The whole warm
        # band is H25-45. This light's colour, RGB(255, 214, 168), computes to
        # H = (214 - 168)/(255 - 168) * 60 = 31.7, S = 87/255 = 0.341 -- H32, dead centre of
        # that band and the exact hue of the sampled sand shadow. So the colour is NOT the
        # defect and is deliberately left alone.
        #
        # The defect is the BALANCE against the captured skylight, which is blue and which
        # the cove wall sees far more of than it sees this. Measured, our cove wall shade
        # samples #49483f / #535249 at S0.12 -- desaturated grey, "the one thing the
        # reference never does". Raising this light alone is the move that has already cost
        # 8, 8 and 15 points (see the practical-light note further down): it reaches the
        # aerial and flattens it. The override file therefore TRADES instead of raising --
        # skylight down, this up -- so the ambient HUE moves warm without the ambient LEVEL
        # moving much. See look_tunables.json `_notes`.
        fc.set_editor_property("intensity", float(t["fill_intensity"]))
        fc.set_editor_property("light_color", unreal.Color(*t["fill_color"]))
        for prop, val in (("cast_shadows", False), ("cast_static_shadows", False),
                          ("cast_dynamic_shadows", False), ("atmosphere_sun_light", False)):
            try:
                fc.set_editor_property(prop, val)
            except Exception as e:
                res["errors"].append("fill %s: %s" % (prop, str(e)[:80]))
        ffwd = fill.get_actor_forward_vector()
        res["fill"] = {"intensity": float(t["fill_intensity"]),
                       "color_srgb": list(t["fill_color"]),
                       "forward_z": round(ffwd.z, 3)}
        # It must point UPWARD, or it is a second sun and the frame gets two shadow directions.
        if ffwd.z < 0.1:
            res["errors"].append(
                "bounce fill points downward (forward.z=%.3f); it would act as a second sun"
                % ffwd.z)
    else:
        res["errors"].append("no DirectionalLightComponent on BounceFill")

    sky_atm = spawn(unreal.SkyAtmosphere, (0, 0, 0), (0, 0, 0), "SkyAtmosphere")
    sac = comp(sky_atm, unreal.SkyAtmosphereComponent, "SkyAtmosphere")
    if sac is not None:
        for p_, v_ in (("multi_scattering_factor", 1.0),
                       ("sky_luminance_factor", unreal.LinearColor(1.0, 1.0, 1.0, 1.0)),
                       ("aerial_perspective_view_distance_scale", 1.0)):
            try:
                sac.set_editor_property(p_, v_)
            except Exception as e:
                res["errors"].append("skyatm %s: %s" % (p_, e))

    # NO REFLECTION CAPTURE. One was added here and measured: the open sea came back at
    # rgb(9.4, 28.8, 49.9) against rgb(9.3, 28.7, 50.0) without it -- identical to a tenth of a
    # level -- and the aerial's palette match fell from 43.6% to 39.8%. Forward shading plus
    # this water material simply is not taking specular from a capture, so the sea's colour is
    # its albedo and the light on it, full stop. Recorded so the next person does not spend a
    # render cycle rediscovering it.
    # A PRACTICAL LIGHT INSIDE THE COVE.
    #
    # The cove wall sits at luma 60.8 against a 95-150 band, and 45.8% of that frame is uniform
    # warm grey across three adjacent colour cells -- while the reference's cliff is bright
    # enough, and varied enough, to spread across many. Brightening it is the largest single
    # thing left for that shot.
    #
    # Every global attempt has failed: the warm directional fill was raised to 4.5, 6.0 and 9.0
    # and cost 8, 8 and 15 points respectively, because it reaches the aerial and blows its
    # contrast. A POINT light does not have that problem -- it has a radius, it sits inside a
    # 112 m shaft, and from 760 m away in the aerial it is almost entirely occluded by the rim.
    #
    # This is a practical light, the same thing a gaffer would rig into a set that the key
    # cannot reach. Shadows off: it stands in for bounce off the pool and the sand, which has
    # already scattered.
    cove_cfg = cfg().get("cove", {})
    pool_r_m = float(cove_cfg.get("poolRadiusM", 53.6))
    rim_m = float(cove_cfg.get("rimHeightM", 112.0))
    # OFF-CENTRE, so it rakes rather than floods.
    #
    # At the pool's centre this light hit the whole wall at the same angle and flattened it:
    # lit:shade went to 1.04 and the frame's contrast to 2.93:1, even though it did put the wall
    # inside its brightness band for the first time. A fill that removes the modelling it was
    # meant to reveal is not a fill.
    #
    # Placing it off-centre on the sun's own side keeps the same side of the cove brighter than
    # the other, which is what a bounce off sunlit water would actually do.
    _cb = math.radians(float(t0.get("sun_bearing_override") or 65.0))
    _off = pool_r_m * 0.55
    _ox, _oy, _ = unity_to_ue(math.sin(_cb) * _off, 0.0, math.cos(_cb) * _off)
    cove_light = spawn(unreal.PointLight, (_ox, _oy, rim_m * 0.30 * M), (0, 0, 0), "CoveFill")
    plc = comp(cove_light, unreal.PointLightComponent, "CoveFill")
    if plc is not None:
        for prop, val in (("intensity", float(t.get("cove_fill_intensity", 90000.0))),
                          ("attenuation_radius", pool_r_m * 2.4 * M),
                          ("light_color", unreal.Color(255, 232, 205)),
                          ("cast_shadows", False),
                          ("use_inverse_squared_falloff", False),
                          ("light_falloff_exponent", 2.0)):
            try:
                plc.set_editor_property(prop, val)
                res.setdefault("cove_fill", {})[prop] = "ok"
            except Exception as e:
                res.setdefault("cove_fill", {})[prop] = "FAILED: %s" % str(e)[:90]
        res["cove_fill"]["z_m"] = round(rim_m * 0.30, 1)
        res["cove_fill"]["radius_m"] = round(pool_r_m * 2.4, 1)
    else:
        res["errors"].append("no PointLightComponent on CoveFill")

    skylight = spawn(unreal.SkyLight, (0, 0, 15000), (0, 0, 0), "SkyLight")
    slc = comp(skylight, unreal.SkyLightComponent, "SkyLight")
    try:
        assert slc is not None
        # Real-time capture stays ON. It gives the fill the right DIRECTIONALITY, which the
        # cove needs -- switching to a specified cubemap with none supplied removed the fill
        # entirely and the wall measured rgb(2, 3, 4).
        #
        # KNOWN GAP: because the captured sky is blue, shaded limestone still renders
        # blue-grey (measured R-B = -117) where the reference is warm. light_color is IGNORED
        # under real-time capture, so this cannot be tinted away. The correct fix is Unity's
        # own: a warm bounce term inside the limestone material, _BounceColour x (1 - skyVis)
        # x _BounceAmount, which lifts only the surfaces that cannot see sky. That is a
        # material change, not a light setting, and is the next piece of work.
        slc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE)
        slc.set_editor_property("real_time_capture", True)
        # INTENSITY IS THE ONLY REAL LEVER HERE, and it is a hue lever, not a level one.
        #
        # light_color is inert under real-time capture (the KNOWN GAP note above), so the
        # amount of BLUE in every shaded surface is set by this one number and nothing else.
        # light-grade.md's first signature cue is that shade must never be desaturated grey,
        # and grey is exactly what a warm limestone albedo plus a blue captured sky averages
        # to. Lowering this and raising the warm BounceFill by a matching step moves the
        # ambient hue warm at roughly constant ambient level -- the trade the override file
        # makes, rather than the fill raise that has cost 8, 8 and 15 points on its own.
        #
        # HONEST CAVEAT: "roughly constant" is an argument, not a measurement. SkyLight
        # intensity is a unitless scale on a captured cubemap and DirectionalLight intensity
        # is lux; they are not commensurable, so the exposure may move a little and the pair
        # has to be judged on the render. Both numbers are recorded in res["shade_hue"] so the
        # next cycle can move them together or put them back together.
        slc.set_editor_property("intensity", float(t["skylight_intensity"]))
        # Tinted warm on purpose. A skylight that captures the sky is BLUE, and in a pothole
        # the wall sees little else -- so shaded limestone renders blue-grey no matter how
        # warm its albedo is. Unity carries a separate bounce term for exactly this
        # (_BounceColour x (1 - skyVis)); tinting the fill toward sand-and-water bounce is
        # the same idea with one number.
        try:
            slc.set_editor_property("light_color", unreal.Color(*t.get("skylight_color", [255, 236, 210])))
        except Exception as e:
            res["errors"].append("skylight colour: %s" % e)
    except Exception as e:
        res["errors"].append("skylight: %s" % e)

    # Height fog, deliberately thin. The current Unreal renders veil the foreground as
    # heavily as the horizon, which conveys no distance at all; the reference is crisp near
    # and hazy only at the horizon.
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, 0), (0, 0, 0), "HeightFog")
    fc = comp(fog, unreal.ExponentialHeightFogComponent, "HeightFog")
    try:
        assert fc is not None
        fc.set_editor_property("fog_density", float(t["fog_density"]))
        fc.set_editor_property("fog_height_falloff", 0.08)
        fc.set_editor_property("start_distance", float(t["fog_start_m"]) * M)
        # CAP THE FOG so the sky keeps some of its own colour.
        #
        # The dome is at 15 km, so without a cap it saturates completely and the sky renders as
        # the fog constant exactly -- measured rgb(181, 197, 210) against a fog whose sRGB is
        # (190, 198, 210). That forced a choice between a blue sky and untinted cliffs, since
        # one constant was doing both jobs: colouring the fog made the cove better and the
        # aerial worse in almost equal measure (67.7% -> 67.3%).
        #
        # A maximum opacity below 1 breaks the tie. The sky retains a share of the dome's blue
        # however far away it is, while the cliffs at 760 m -- which were never near the cap --
        # are unaffected.
        try:
            fc.set_editor_property("fog_max_opacity", 0.62)
        except Exception as e:
            res["errors"].append("fog_max_opacity: %s" % str(e)[:100])
        # WARM NEUTRAL, not blue.
        #
        # This was (0.42, 0.56, 0.70) -- a saturated blue-grey -- and it is what made the cliffs
        # measure B > G > R on a cream limestone. A sun-only render with skylight and fill at
        # zero still showed blue rock, which ruled out every light and left the fog: the island
        # is 760 m away and the fog started at 250 m, so it was seen through 510 m of blue.
        #
        # Simply pushing the fog past the island fixed the colour (saturation 26.4 -> 12.7) but
        # removed the aerial perspective that was moderating contrast, which promptly hit
        # 29.97:1 against a reference of 9.88:1. Keeping the haze and warming it gets both:
        # depth without a blue cast. Real coastal haze is a pale warm grey, not cobalt.
        # A slight blue, not a saturated one. Fully warming it (0.60, 0.58, 0.55) did clear the
        # cliffs -- saturation 26.4 -> 11.0 -- but the fog also tints the SKY at distance, and
        # the sky went to near-white at saturation 4.0 against a reference that is properly
        # blue. This keeps a little blue for the sky and pairs it with half the density, so the
        # veil over the island is weak enough not to colour the rock.
        # THIS IS THE SKY COLOUR, not just the haze colour.
        #
        # The dome sits at 15 km, far beyond any fog start, so it is fully fogged and the sky
        # renders as this constant exactly: measured rgb(181, 197, 210) against a value whose
        # sRGB is (190, 198, 210). The reference's sky band is rgb(155, 194, 228) -- markedly
        # bluer -- so a neutral fog was costing the palette score twice over, once on the sky
        # and once on the ~10% of frame it occupies.
        #
        # Blue enough to give the sky back, but not the old (0.42, 0.56, 0.70): the cliffs at
        # 760 m receive only a fraction of this while the dome at 15 km receives all of it, so
        # the sky gets the full hue and the rock gets a much weaker version of it.
        #
        # NOW A TUNABLE, authored in sRGB. The literal used to sit here in linear, which meant
        # every comment about it had to carry a hand conversion to be comparable with a
        # sampled swatch, and one of them (sRGB 190/198/210 for a value that is actually
        # 185/197/212) was already drifting. The spec quotes sRGB; the file now stores sRGB;
        # the conversion happens once, in srgb8_to_linear, and BOTH values are recorded.
        _fog_srgb = list(t.get("fog_color", [176, 196, 218]))
        _fog_lin = [srgb8_to_linear(x) for x in _fog_srgb[:3]]
        fc.set_editor_property("fog_inscattering_luminance",
                               unreal.LinearColor(_fog_lin[0], _fog_lin[1], _fog_lin[2], 1.0))
        # Read it back. This constant colours the sky, the haze AND the far shade, so a
        # silently-failed set would be misread as three separate art faults.
        try:
            _rb = fc.get_editor_property("fog_inscattering_luminance")
            res["fog"] = {"srgb": _fog_srgb,
                          "linear_requested": [round(x, 4) for x in _fog_lin],
                          "linear_readback": [round(_rb.r, 4), round(_rb.g, 4),
                                              round(_rb.b, 4)],
                          "density": float(t["fog_density"]),
                          "start_m": float(t["fog_start_m"])}
            if max(abs(a - b) for a, b in zip(_fog_lin, (_rb.r, _rb.g, _rb.b))) > 1e-3:
                res["errors"].append(
                    "fog_inscattering_luminance did not take: asked %s, got %s"
                    % (res["fog"]["linear_requested"], res["fog"]["linear_readback"]))
        except Exception as e:
            res["errors"].append("fog colour readback: %s" % str(e)[:100])
    except Exception as e:
        res["errors"].append("fog: %s" % e)

    ppv = spawn(unreal.PostProcessVolume, (0, 0, 0), (0, 0, 0), "PostProcess")
    try:
        ppv.set_editor_property("unbound", True)
        s = ppv.get_editor_property("settings")
        # Fixed exposure. Auto-exposure hides every brightness fault by compensating for it,
        # and the whole point here is to measure brightness against the references.
        #
        # Locked by pinning min and max brightness to the same value, which is the reliable
        # way to get a fixed exposure in Unreal. AEM_MANUAL instead derives exposure from the
        # camera's shutter/ISO/aperture, whose defaults are an indoor exposure -- with a +10 EV
        # compensation on top, the first render came back a uniform blown white and looked
        # like a material fault.
        s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM)
        s.set_editor_property("override_auto_exposure_method", True)
        #
        # BOTH ends read the SAME tunable. They used to differ -- min was the literal 1.0
        # while max was exposure_lock -- so the exposure was locked only for as long as
        # exposure_lock happened to equal 1.0. Setting exposure_lock to anything else would
        # have re-opened the min/max window and handed auto-exposure back silently, and an
        # auto-exposure frame reads as a material fault rather than as a lighting-config one.
        # No behaviour change at exposure_lock 1.0; this closes the trap for the next value.
        for p_, v_ in (("auto_exposure_min_brightness", float(t["exposure_lock"])),
                       ("auto_exposure_max_brightness", float(t["exposure_lock"])),
                       ("auto_exposure_bias", 0.0)):
            try:
                s.set_editor_property(p_, v_)
                s.set_editor_property("override_" + p_, True)
            except Exception as e:
                res["errors"].append("exposure %s: %s" % (p_, e))
        sat, con = float(t["saturation"]), float(t["contrast"])
        for prop, val in (("color_saturation", unreal.Vector4(sat, sat, sat, 1.0)),
                          ("color_contrast", unreal.Vector4(con, con, con, 1.0))):
            try:
                s.set_editor_property(prop, val)
                s.set_editor_property("override_" + prop, True)
            except Exception:
                pass
        try:
            s.set_editor_property("bloom_intensity", 0.35)
            s.set_editor_property("override_bloom_intensity", True)
        except Exception:
            pass
        ppv.set_editor_property("settings", s)
    except Exception as e:
        res["errors"].append("post: %s" % e)

    # THE SHADE-HUE LEDGER.
    #
    # Signature cue 1 of light-grade.md -- warm hue-preserving shade near, steel-blue shade
    # far -- is not owned by any one setting; it is the balance of three, and every previous
    # attempt at it moved one of them in isolation. Recording all three together, with the
    # near/far split spelled out, so a render that still measures grey shade can be attributed
    # to a number instead of re-derived from scratch.
    res["shade_hue"] = {
        "near_warm_from": {"fill_intensity": float(t["fill_intensity"]),
                           "fill_color_srgb": list(t["fill_color"]),
                           "skylight_intensity": float(t["skylight_intensity"])},
        "far_cool_from": {"fog_color_srgb": list(t.get("fog_color", [176, 196, 218])),
                          "fog_density": float(t["fog_density"]),
                          "fog_start_m": float(t["fog_start_m"])},
        # What the render has to show for it, so the check is written down before the frame
        # exists rather than fitted to it afterwards.
        "targets": {"cove_wall_shade_hue_deg": [25, 45],
                    "cove_wall_shade_saturation_min": 0.20,
                    "aerial_cliff_shade_hue_deg": [190, 220],
                    "shade_grey_guard_saturation_min": 0.08},
    }
    step("light_rig", sun_elev=elev, sun_bearing=bearing)


# ----------------------------------------------------------------- cameras

def framings(c):
    cove = c.get("cove", {})
    rim_r = float(cove.get("rimRadiusM", 62.0))
    rim_h = float(cove.get("rimHeightM", 112.0))
    pool_r = float(cove.get("poolRadiusM", 53.6))
    beach_bearing = math.radians(float(c.get("camp", {}).get("beachBearingDeg", 20.0)))

    # In-cove, from the water a little off the beach, looking across the pool at the far
    # wall -- the reference's framing, low enough that the wall does not fill the frame.
    bx, by = math.sin(beach_bearing), math.cos(beach_bearing)
    cam_in = (bx * (pool_r * 0.80), by * (pool_r * 0.80), 6.0)
    tgt_in = (-bx * (pool_r * 0.55), -by * (pool_r * 0.55), rim_h * 0.42)

    # Three-quarter aerial from open water: cliffs in profile, horizon in frame. The current
    # renders are near top-down, which leaves half the reference's content out of shot.
    ab = math.radians(215.0)
    dist, alt = 760.0, 300.0
    cam_air = (math.sin(ab) * dist, math.cos(ab) * dist, alt)
    tgt_air = (0.0, 0.0, rim_h * 0.30)

    return [
        {"name": "ue01-cove-from-water", "pos": cam_in, "look": tgt_in, "fov": 62.0,
         "pairs": "ideal-02-cove-from-water"},
        {"name": "ue02-island-from-sea", "pos": cam_air, "look": tgt_air, "fov": 52.0,
         "pairs": "ideal-01-island-from-sea"},
    ]


def look_rot(pos, tgt):
    d = unreal.Vector(tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2])
    return unreal.MathLibrary.conv_vector_to_rotator(d)


def render(shots, width=1920, height=1080):
    os.makedirs(SHOTS, exist_ok=True)

    # Create the render target as an ASSET rather than via KismetRenderingLibrary, which
    # wants a world context object a commandlet does not readily have.
    rt_path = PKG + "/RT_Shot"
    rt = unreal.EditorAssetLibrary.load_asset(rt_path)
    if rt is None:
        rt = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "RT_Shot", PKG, unreal.TextureRenderTarget2D,
            unreal.TextureRenderTargetFactoryNew())
    rt.set_editor_property("size_x", width)
    rt.set_editor_property("size_y", height)
    try:
        rt.set_editor_property("render_target_format",
                               unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    except Exception as e:
        res["errors"].append("rt format: %s" % e)
    unreal.EditorAssetLibrary.save_asset(rt_path)
    cap_actor = spawn(unreal.SceneCapture2D, (0, 0, 0), (0, 0, 0), "ShotCamera")
    cap = comp(cap_actor, unreal.SceneCaptureComponent2D, "ShotCamera")
    if cap is None:
        raise RuntimeError("no SceneCaptureComponent2D - cannot render")
    cap.set_editor_property("texture_target", rt)
    cap.set_editor_property("capture_source",
                            unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    try:
        cap.set_editor_property("b_capture_every_frame", False)
        cap.set_editor_property("b_capture_on_movement", False)
    except Exception:
        pass
    try:
        cap.set_editor_property("fov_angle", 60.0)
    except Exception:
        pass
    # The capture must see the world's post-processing, or the grade being tuned is not the
    # grade being measured.
    try:
        pp = cap.get_editor_property("post_process_settings")
        cap.set_editor_property("post_process_blend_weight", 1.0)
    except Exception:
        pass

    for s in shots:
        p = [v * M for v in s["pos"]]
        t = [v * M for v in s["look"]]
        cap_actor.set_actor_location(unreal.Vector(*p), False, False)
        cap_actor.set_actor_rotation(look_rot(p, t), False)
        try:
            cap.set_editor_property("fov_angle", s["fov"])
        except Exception:
            pass
        cap.capture_scene()
        out = os.path.join(SHOTS, s["name"] + ".png")
        size = 0
        exported_by = None
        # Two spellings of the world context, because a commandlet is not a running game and
        # which object satisfies it varies. Whichever writes bytes wins; both failing is
        # recorded rather than left as a mysterious zero-byte PNG.
        for ctx_label, ctx in (("actor", cap_actor), ("editor_world", world_ctx())):
            if ctx is None:
                continue
            try:
                unreal.RenderingLibrary.export_render_target(ctx, rt, SHOTS, s["name"] + ".png")
                if os.path.isfile(out) and os.path.getsize(out) > 0:
                    size = os.path.getsize(out)
                    exported_by = ctx_label
                    break
            except Exception as e:
                res["errors"].append("export %s via %s: %s" % (s["name"], ctx_label, str(e)[:200]))
        rec = {"name": s["name"], "pairs": s["pairs"], "bytes": size,
               "exported_by": exported_by,
               "pos_m": s["pos"], "look_m": s["look"], "fov": s["fov"]}
        # A tiny PNG is a black frame. It looks exactly like a capture that worked.
        if size < 20000:
            rec["WARN"] = "suspiciously small - likely a black frame"
        res["shots"].append(rec)
        step("shot", shot=rec)


# ----------------------------------------------------------------- main

def save_and_verify(els):
    """
    Save the level, then RELOAD it and count what actually persisted.

    The first version of this script called save_current_level() and believed it. The map it
    wrote had zero actors in it -- every mesh and every light was placed into a world that was
    then thrown away -- and the only symptom was that the renders came out black, which reads
    as a lighting or capture fault and was chased as one for three rounds. Saving is not
    something to take on trust.
    """
    saved = {}
    world = world_ctx()
    for how, fn in (
        ("save_current_level", lambda: els.save_current_level()),
        ("save_map", lambda: unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)),
        ("save_dirty_packages", lambda: unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)),
    ):
        try:
            fn()
            saved[how] = "ok"
        except Exception as e:
            saved[how] = "FAILED: %s" % str(e)[:150]
    step("saved", methods=saved)

    # Reload and count. This is the gate.
    try:
        els.load_level(LEVEL)
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        actors = eas.get_all_level_actors()
        names = [a.get_actor_label() for a in actors]
        res["persisted_actor_count"] = len(actors)
        res["persisted_actors"] = names
        step("save_verified", count=len(actors), actors=names[:20])
    except Exception as e:
        res["errors"].append("could not verify save: %s" % e)
        res["persisted_actor_count"] = -1
    return res.get("persisted_actor_count", -1)


def main():
    c = cfg()
    els = new_level()
    res["placed"] = place_meshes()
    light_rig(c)
    n = save_and_verify(els)
    if n < 10:
        res["errors"].append(
            "only %s actors persisted; expected 5 meshes + sun + bounce fill + sky + skylight "
            "+ fog + post" % n)

    res["gate_all_placed"] = len(res.get("placed", {})) == 5
    res["gate_persisted"] = res.get("persisted_actor_count", 0) >= 9
    res["ok"] = res["gate_all_placed"] and res["gate_persisted"]


try:
    main()
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc())

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[level] wrote " + RESULT)
