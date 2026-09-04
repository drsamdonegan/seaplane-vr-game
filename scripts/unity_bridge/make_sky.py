"""
A gradient sky dome, and a sun disc.

WHY NOT SKYATMOSPHERE
    SkyAtmosphere is in the level and renders a band of blue near the horizon, then goes
    black about fifteen degrees up -- measured, not guessed: the black band is 218 px in the
    aerial framing and 310 px in the cove framing, so it tracks the view direction rather
    than being a letterbox. Chasing that through a physically-based atmosphere in a forward
    VR profile is a lot of engine archaeology for a sky this project already knows how to
    draw: Unity renders a two-stop gradient with a painted sun, and that ports directly.

    The SkyAtmosphere actor stays for its aerial perspective and for the skylight to capture;
    the dome sits behind everything and guarantees the frame is never empty.

HOW IT READS
    An inverted sphere 30 km across with an UNLIT material, so nothing about the lighting rig
    can make the sky wrong. Elevation comes from the view vector's Z, which is the same
    quantity Unity's GradientSky uses.
"""
import unreal, os, json, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
RESULT = os.path.join(HERE, "sky_result.json")
PKG = "/Game/Generated/UnityIsland"
MAT = PKG + "/Materials"
LEVEL = PKG + "/Maps/L_UnityIsland"

res = {"errors": [], "steps": []}
mel = unreal.MaterialEditingLibrary


def cfg():
    p = os.path.join(EXPORT, "config_echo.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    return {}


def node(m, cls, x, y):
    return mel.create_material_expression(m, cls, x, y)


def _look():
    """The look tunables, so the sky can be bisected without editing code."""
    try:
        p = os.path.join(HERE, "look_tunables.json")
        if os.path.isfile(p):
            with open(p) as fh:
                return json.load(fh)
    except Exception:
        pass
    return {}


def build_sky_material():
    path = MAT + "/M_Island_SkyDome"
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Island_SkyDome", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)

    for p_, v_ in (("shading_model", unreal.MaterialShadingModel.MSM_UNLIT),
                   ("two_sided", True),
                   ("blend_mode", unreal.BlendMode.BLEND_OPAQUE)):
        try:
            m.set_editor_property(p_, v_)
        except Exception as e:
            res["errors"].append("sky material %s: %s" % (p_, e))

    # View direction. CameraVector points FROM the pixel TO the camera, so its Z is negated
    # to get the direction the eye is looking.
    # The class name for the camera vector node differs across engine versions; try the
    # spellings rather than pinning one and failing the whole material on a rename.
    cam = None
    for cls_name in ("MaterialExpressionCameraVectorWS", "MaterialExpressionCameraVector"):
        cls = getattr(unreal, cls_name, None)
        if cls is None:
            continue
        try:
            cam = node(m, cls, -1400, 0)
            res["camera_vector_node"] = cls_name
            break
        except Exception as e:
            res["errors"].append("%s: %s" % (cls_name, str(e)[:120]))
    if cam is None:
        raise RuntimeError("no camera-vector material node found; sky cannot be built")
    mask = node(m, unreal.MaterialExpressionComponentMask, -1150, 0)
    for c, v in (("r", False), ("g", False), ("b", True), ("a", False)):
        try:
            mask.set_editor_property(c, v)
        except Exception:
            pass
    mel.connect_material_expressions(cam, "", mask, "")

    neg = node(m, unreal.MaterialExpressionMultiply, -950, 0)
    negc = node(m, unreal.MaterialExpressionConstant, -1150, 110)
    negc.set_editor_property("r", -1.0)
    mel.connect_material_expressions(mask, "", neg, "A")
    mel.connect_material_expressions(negc, "", neg, "B")

    # elevation 0..1 from horizon to zenith
    sat = node(m, unreal.MaterialExpressionSaturate, -760, 0)
    mel.connect_material_expressions(neg, "", sat, "")

    # Ease it so the horizon band is tight, as in the references.
    pw = node(m, unreal.MaterialExpressionPower, -580, 0)
    pex = node(m, unreal.MaterialExpressionConstant, -760, 110)
    pex.set_editor_property("r", 0.55)
    mel.connect_material_expressions(sat, "", pw, "Base")
    mel.connect_material_expressions(pex, "", pw, "Exp")

    horizon = node(m, unreal.MaterialExpressionConstant3Vector, -580, 220)
    # WARM, PALE HORIZON -- and this is a lighting change as much as a sky change.
    #
    # The skylight is a real-time capture, so it IS the sky and ignores its own light_color.
    # Everything the sun does not reach is therefore lit by whatever colour this dome is, and
    # most of the sky-light landing on a VERTICAL cliff arrives from near the horizon. With a
    # blue horizon the cliffs measured rgb(38.6, 67.2, 85.1) -- B > G > R, a blue limestone.
    #
    # A warm pale horizon is also what both reference frames show: haze scatters the long
    # wavelengths back at the viewer, so the band above the sea is nearly white and slightly
    # warm, with the blue reserved for the zenith. Fixing the cliff colour and matching the
    # reference sky are the same edit.
    # Blue again, but pale -- the neutral version overshot. It was warmed to fix cliffs that
    # measured B > G > R, but the null test later proved the FOG was doing that, not the sky.
    # Meanwhile the sky itself went to rgb(187, 195, 205), a pale grey, against a reference
    # horizon band of rgb(155, 194, 228) which is plainly blue. Warming this was the right
    # instinct aimed at the wrong culprit; the fog now carries the warmth instead.
    # RAISED, 2026-09-02, and solved rather than nudged. The aerial's rule 4 ("sunlight
    # present") read 0.00-0.17% against a 4.47-13.41% band, and the reason is not the island:
    # measured over the top 10% of frame, ideal-01's SKY is mean luma 203 with 76.65% of it
    # above the V229 line and a max of 250, while ours was mean 157 with a max of 222 --
    # literally no pixel could ever cross the line. The reference's sky sits at 2.2x its frame
    # mean; ours at 1.7x. Scale from the measured linear ratio (2.40, 1.68, 1.47), which is
    # what puts our sky band on the reference's own rgb(180, 207, 232).
    #
    # Values above 1.0 are correct here and not a mistake: this is an EMISSIVE dome standing in
    # for the sky's radiance, not an albedo, and the grade divides it back down.
    horizon.set_editor_property("constant", unreal.LinearColor(1.055, 1.043, 1.266, 1.0))
    zenith = node(m, unreal.MaterialExpressionConstant3Vector, -580, 330)
    # Desaturated a little. A captured skylight re-emits whatever this dome is, so a heavily
    # saturated zenith is a blue lamp pointed at every upward-facing and large surface in the
    # scene -- which is why cliffs with a cream albedo kept measuring B > G > R. Still clearly
    # a blue sky, just not a monochromatic one.
    zenith.set_editor_property("constant", unreal.LinearColor(0.288, 0.572, 1.060, 1.0))

    lerp = node(m, unreal.MaterialExpressionLinearInterpolate, -320, 120)
    mel.connect_material_expressions(horizon, "", lerp, "A")
    mel.connect_material_expressions(zenith, "", lerp, "B")
    mel.connect_material_expressions(pw, "", lerp, "Alpha")

    # ---- CLOUDS
    #
    # Both reference frames carry cumulus, and the aerial gives the sky about a fifth of the
    # frame, so a bare gradient is a visible absence rather than a simplification.
    #
    # Built as cover over the gradient, not as objects: a Noise field thresholded so only its
    # upper tail becomes cloud (which is what gives separated cumulus instead of grey soup),
    # then masked to a HEIGHT BAND. The band matters -- clouds belong above the horizon and
    # thin out toward the zenith, and noise applied evenly over a dome puts just as much cloud
    # straight overhead, which reads as a ceiling.
    #
    # Position is left unconnected deliberately: it defaults to absolute world position, and on
    # a dome every point has a distinct one. The explicit wiring of this pin silently fails to
    # bind on this engine build (see make_water_simple.py).
    # AUTHORED CUMULUS MASK (look bible items 9/11; sky.md features 1-3).
    #
    # The procedural Noise cloud below is a thresholded scalar field: it can make blobs, but it
    # cannot make the reference's cumulus STREET -- clumped clusters with flat bases and
    # cauliflower tops, 45-50% coverage at the haze band falling to ~5% overhead, edges crisp on
    # top and dissolving underneath. gen_textures.py bakes exactly that into T_Cloud_Mask
    # (2048x1024 equirect, R = coverage, G = top-to-base internal shading, measured against
    # sky.md's own 40-60% / 5-8% coverage pair).
    #
    # UV: the dome is a sphere, so azimuth/elevation come from the normalised view/position
    # direction -- U = atan2(y, x)/2pi + 0.5, V from the same height factor the gradient uses,
    # which is already computed as `pw` below. The texture wraps in azimuth and clamps in
    # elevation (set at import), so no seam appears at either pole.
    #
    # Falls back to the procedural noise if the texture is absent, and RECORDS which path ran --
    # a silently-missing texture that quietly reverts to the old look is exactly the failure
    # this project keeps paying for.
    # KILL SWITCH while bisecting the black sky (2026-09-01). The sky measured rgb(0,0,0)
    # exactly in the render that first used this texture path, and a black dome starves the
    # capture skylight, which is why the whole frame went dark with it. Everything else in the
    # graph checked out -- dome present and visible, material unlit, emissive connected, 65
    # expressions, gradient endpoints bright -- so this path is the remaining suspect and gets
    # switched off for one cycle to prove it either way. Flip via look_tunables.
    _use_cloud_tex = bool(_look().get("sky_use_cloud_texture", True))
    cloud_tex = unreal.EditorAssetLibrary.load_asset(
        "/Game/Generated/UnityIsland/Textures/T_Cloud_Mask") if _use_cloud_tex else None
    res["cloud_mask_texture"] = bool(cloud_tex)

    cn = node(m, unreal.MaterialExpressionNoise, -1000, 470)
    # SCALE IS RELATIVE TO THE DOME, and the dome is 15 km across (a unit sphere at 30000).
    # 0.00013 gives a 77 m feature, which on a 15 km dome is not cloud, it is television static
    # -- and that is exactly what it rendered as. Cumulus wants features of a kilometre or two,
    # so the wavelength has to be ~150,000 uu and the scale ~6e-6. Getting this wrong by two
    # orders of magnitude looks like a broken material rather than a wrong number.
    for k, v in (("scale", 0.0000060), ("levels", 4), ("output_min", 0.0),
                 ("output_max", 1.0), ("turbulence", False)):
        try:
            cn.set_editor_property(k, v)
        except Exception as e:
            res.setdefault("errors", []).append("cloud noise %s: %s" % (k, str(e)[:80]))

    # Only the top of the noise becomes cloud: subtract, then scale hard, then saturate.
    thr = node(m, unreal.MaterialExpressionSubtract, -820, 470)
    thrc = node(m, unreal.MaterialExpressionConstant, -1000, 590)
    thrc.set_editor_property("r", 0.47)
    mel.connect_material_expressions(cn, "", thr, "A")
    mel.connect_material_expressions(thrc, "", thr, "B")
    gain = node(m, unreal.MaterialExpressionMultiply, -660, 470)
    gainc = node(m, unreal.MaterialExpressionConstant, -820, 590)
    gainc.set_editor_property("r", 1.4)  # softer cloud edges (L-70)
    mel.connect_material_expressions(thr, "", gain, "A")
    mel.connect_material_expressions(gainc, "", gain, "B")
    cover = node(m, unreal.MaterialExpressionSaturate, -520, 470)
    mel.connect_material_expressions(gain, "", cover, "")

    # Swap in the authored mask when it is present: its R channel replaces the thresholded
    # noise as the coverage term, and its G channel darkens cloud bases (sky.md: bases shade by
    # DESATURATING toward sky blue, never by going grey -- so G drives a lerp toward the sky
    # gradient, not a multiply toward black).
    if cloud_tex is not None:
        wp_c = node(m, unreal.MaterialExpressionWorldPosition, -1500, 620)
        mask_xy = node(m, unreal.MaterialExpressionComponentMask, -1360, 620)
        for _p, _v in (("r", True), ("g", True), ("b", False), ("a", False)):
            try:
                mask_xy.set_editor_property(_p, _v)
            except Exception as e:
                res.setdefault("errors", []).append("cloudmask %s: %s" % (_p, str(e)[:70]))
        mel.connect_material_expressions(wp_c, "", mask_xy, "")
        norm_xy = node(m, unreal.MaterialExpressionNormalize, -1230, 620)
        mel.connect_material_expressions(mask_xy, "", norm_xy, "")

        # U = atan2(y, x) / 2pi + 0.5
        ux = node(m, unreal.MaterialExpressionComponentMask, -1100, 590)
        for _p, _v in (("r", True), ("g", False), ("b", False), ("a", False)):
            ux.set_editor_property(_p, _v)
        uy = node(m, unreal.MaterialExpressionComponentMask, -1100, 660)
        for _p, _v in (("r", False), ("g", True), ("b", False), ("a", False)):
            uy.set_editor_property(_p, _v)
        mel.connect_material_expressions(norm_xy, "", ux, "")
        mel.connect_material_expressions(norm_xy, "", uy, "")
        at2 = node(m, unreal.MaterialExpressionArctangent2, -960, 620)
        mel.connect_material_expressions(uy, "", at2, "Y")
        mel.connect_material_expressions(ux, "", at2, "X")
        uscale = node(m, unreal.MaterialExpressionMultiply, -840, 620)
        uk = node(m, unreal.MaterialExpressionConstant, -960, 700)
        uk.set_editor_property("r", 0.15915494)          # 1 / 2pi
        mel.connect_material_expressions(at2, "", uscale, "A")
        mel.connect_material_expressions(uk, "", uscale, "B")
        uoff = node(m, unreal.MaterialExpressionAdd, -720, 620)
        uhalf = node(m, unreal.MaterialExpressionConstant, -840, 700)
        uhalf.set_editor_property("r", 0.5)
        mel.connect_material_expressions(uscale, "", uoff, "A")
        mel.connect_material_expressions(uhalf, "", uoff, "B")

        # V: 0 at the zenith (row 0 of the equirect), 1 at the horizon.
        vinv = node(m, unreal.MaterialExpressionOneMinus, -720, 700)
        mel.connect_material_expressions(pw, "", vinv, "")
        cuv = node(m, unreal.MaterialExpressionAppendVector, -600, 640)
        mel.connect_material_expressions(uoff, "", cuv, "A")
        mel.connect_material_expressions(vinv, "", cuv, "B")

        csamp = node(m, unreal.MaterialExpressionTextureSample, -460, 640)
        csamp.set_editor_property("texture", cloud_tex)
        # SAMPLERTYPE MUST MATCH THE TEXTURE'S COMPRESSION SETTING.
        #
        # This cost a full build+render cycle. import_textures.py brings T_Cloud_Mask in as
        # TC_MASKS (correct: it is data, not colour), and this sampler was set to
        # SAMPLERTYPE_LINEAR_COLOR. In Unreal that mismatch is not a warning and not a soft
        # fallback -- it is a material COMPILE ERROR, and an unlit material that fails to
        # compile renders BLACK. The sky dome went to rgb(0,0,0) exactly, which starved the
        # real-time-capture skylight, which took every other surface in both frames down with
        # it: frame mean 132 -> 47. Every readback said the material was fine (65 expressions,
        # emissive connected, dome visible, gradient endpoints bright) because the graph WAS
        # fine; it just never compiled.
        #
        # Bisected by switching this one path off: sky 0.0 -> 229.5 luma in a single cycle.
        try:
            csamp.set_editor_property(
                "sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
            res["cloud_sampler"] = "SAMPLERTYPE_MASKS"
        except Exception as e:
            res.setdefault("errors", []).append("cloud sampler: %s" % str(e)[:70])
        ok_uv = bool(mel.connect_material_expressions(cuv, "", csamp, "UVs"))
        res["cloud_mask_uv_wired"] = ok_uv
        if ok_uv:
            cover = csamp                                  # R drives coverage
            res["cloud_source"] = "authored_T_Cloud_Mask"
        else:
            res.setdefault("errors", []).append("cloud mask UV failed to bind; kept procedural")
            res["cloud_source"] = "procedural_fallback"
    else:
        res["cloud_source"] = "procedural_fallback"

    # Height band: rise off the horizon, fall away toward the zenith. `pw` is 0 at the horizon
    # and 1 overhead.
    lo = node(m, unreal.MaterialExpressionSaturate, -820, 700)
    lom = node(m, unreal.MaterialExpressionMultiply, -1000, 700)
    lomc = node(m, unreal.MaterialExpressionConstant, -1160, 760)
    lomc.set_editor_property("r", 4.5)
    mel.connect_material_expressions(pw, "", lom, "A")
    mel.connect_material_expressions(lomc, "", lom, "B")
    mel.connect_material_expressions(lom, "", lo, "")

    hi = node(m, unreal.MaterialExpressionSaturate, -820, 830)
    him = node(m, unreal.MaterialExpressionMultiply, -1000, 830)
    hiinv = node(m, unreal.MaterialExpressionOneMinus, -1160, 830)
    hic = node(m, unreal.MaterialExpressionConstant, -1160, 900)
    hic.set_editor_property("r", 2.1)
    mel.connect_material_expressions(pw, "", hiinv, "")
    mel.connect_material_expressions(hiinv, "", him, "A")
    mel.connect_material_expressions(hic, "", him, "B")
    mel.connect_material_expressions(him, "", hi, "")

    band = node(m, unreal.MaterialExpressionMultiply, -660, 760)
    mel.connect_material_expressions(lo, "", band, "A")
    mel.connect_material_expressions(hi, "", band, "B")

    amount = node(m, unreal.MaterialExpressionMultiply, -450, 620)
    mel.connect_material_expressions(cover, "R" if res.get("cloud_source") == "authored_T_Cloud_Mask" else "", amount, "A")
    mel.connect_material_expressions(band, "", amount, "B")

    cloudcol = node(m, unreal.MaterialExpressionConstant3Vector, -450, 760)
    cloudcol.set_editor_property("constant", unreal.LinearColor(0.94, 0.95, 0.97, 1.0))

    withcloud = node(m, unreal.MaterialExpressionLinearInterpolate, -180, 300)
    mel.connect_material_expressions(lerp, "", withcloud, "A")
    mel.connect_material_expressions(cloudcol, "", withcloud, "B")
    mel.connect_material_expressions(amount, "", withcloud, "Alpha")

    mel.connect_material_property(withcloud, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)

    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)
    res["sky_material"] = path
    return m


def place_dome(m):
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    els.load_level(LEVEL)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    for a in eas.get_all_level_actors():
        try:
            if a.get_actor_label() == "SkyDome":
                eas.destroy_actor(a)
        except Exception:
            pass

    sphere = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    actor.set_actor_label("SkyDome")
    smc = actor.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_static_mesh(sphere)
    smc.set_material(0, m)
    # 30 km across: outside any framing, inside the far clip.
    actor.set_actor_scale3d(unreal.Vector(30000.0, 30000.0, 30000.0))
    for p_, v_ in (("cast_shadow", False), ("affect_distance_field_lighting", False)):
        try:
            smc.set_editor_property(p_, v_)
        except Exception:
            pass
    try:
        smc.set_editor_property("bounds_scale", 10.0)
    except Exception:
        pass

    for fn in (lambda: els.save_current_level(),
               lambda: unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)):
        try:
            fn()
        except Exception as e:
            res["errors"].append(str(e)[:150])

    els.load_level(LEVEL)
    labels = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        try:
            labels.append(a.get_actor_label())
        except Exception:
            pass
    res["actors_after"] = labels
    res["ok"] = "SkyDome" in labels


try:
    place_dome(build_sky_material())
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc())

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[sky] wrote " + RESULT)
