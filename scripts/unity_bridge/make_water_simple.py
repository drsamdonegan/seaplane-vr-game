"""
A simple, legible water material.

WHY REPLACE THE BIG ONE
    The generated water material has 70 nodes and renders BLACK. Bisecting a 70-node graph
    through four-minute render cycles is not a good use of anyone's time, and the reference
    does not need most of it yet. This is the smallest material that produces the thing the
    reference actually shows: a depth-graded turquoise that goes transparent over sand and
    saturates to navy offshore.

    Depth comes from the seabed height texture sampled by world XY -- exact, and independent
    of any UV convention.

WHY IT IS NO LONGER TWO LERPS
    docs/look/water-pool.md and docs/look/water-shallow.md both open with the same finding,
    and it is the loudest failure in the whole project: the reference pool walks a LADDER of
    at least five sampled stops, and its MIDDLE stops are GREEN. Sampled: #8b9c78 at 0.5 m,
    #539076 at ~1 m, #0d7775 on the shelf, #023349 deep, #001a2c in the deepest trough. The
    aerial confirms it (#7fb390 -> #49a67f -> #088260 -> #027572 -> #044153 -> #00355c).
    Measured on our render: NO cove pixel has G > B anywhere.

    A single shallow->deep LinearInterpolate cannot produce that. A lerp walks a straight
    line in RGB, and the reference path bows hard through the green corner; a straight line
    from turquoise to navy passes through cyan-grey and never touches green. So the ramp is
    now five stops chained through four lerps, keyed on depth in METRES rather than on a
    normalised alpha, so each stop sits where the reference put it.

    Everything else here -- the Fresnel sky reflection, the surf chain, the caustic band, the
    mooring wake -- was retuned rather than deleted; each retune says what moved and why.
"""
import unreal, os, json, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
PKG = "/Game/Generated/UnityIsland"
MAT = PKG + "/Materials"
TEX = PKG + "/Textures"
GEO = PKG + "/Geometry/island/StaticMeshes"
RESULT = os.path.join(HERE, "water_result.json")

res = {"errors": [], "conns": {}}
mel = unreal.MaterialEditingLibrary


def sidecar():
    p = os.path.join(EXPORT, "seabed_height.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    return {"worldMinX": -400.0, "worldMaxX": 400.0}


def n(m, cls, x, y):
    return mel.create_material_expression(m, cls, x, y)


def wire(a, ao, b, bi, tag):
    ok = bool(mel.connect_material_expressions(a, ao, b, bi))
    res["conns"][tag] = ok
    return ok


def const(m, x, y, v):
    """Scalar constant. Enough of these appear below that the two-liner earns a name."""
    c = n(m, unreal.MaterialExpressionConstant, x, y)
    c.set_editor_property("r", float(v))
    return c


def col3(m, x, y, r, g, b):
    c = n(m, unreal.MaterialExpressionConstant3Vector, x, y)
    c.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    return c


def noise(m, x, y, tag, **props):
    """
    Noise, with every property recorded so a silent set failure is visible in the result.

    NOTE: the Position input is deliberately left UNCONNECTED throughout this file. It
    defaults to absolute world position, which is what every noise here wants, and the
    explicit wiring failed to bind ("wp->swell" / "wp->chop" both returned False) while
    everything downstream reported success -- a connection that silently does not take is
    worse than one never attempted.

    Scale calibration, paid for earlier in this file: wavelength_m ~= 0.01 / scale. The
    `swell` octave at 0.0022 measured 4.5 m on screen and the colour ripple at 0.0033
    measured 3 m; both agree with that rule, so every new scale below is written as
    0.01 / (target wavelength in metres) and the target is given in the comment.
    """
    nd = n(m, unreal.MaterialExpressionNoise, x, y)
    for k, v in props.items():
        try:
            nd.set_editor_property(k, v)
        except Exception as e:
            res["errors"].append("%s %s: %s" % (tag, k, str(e)[:80]))
    return nd


try:
    sc = sidecar()
    half = float(sc.get("worldMaxX", 400.0))          # metres
    span_uu = half * 2.0 * 100.0                       # box width in Unreal units
    min_uu = float(sc.get("worldMinX", -400.0)) * 100.0

    # A DISTINCT NAME, deliberately.
    #
    # make_materials.py also writes M_Island_Water, and sharing the asset produced a hybrid:
    # 54 expressions containing both this script's constants and the other script's colours,
    # twice over, with no way to know which chain was actually connected. Three consecutive
    # renders came back byte-identical while the values in the asset plainly changed. Owning
    # a separate asset means the render can only be showing this material.
    path = MAT + "/M_Island_WaterSimple"
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Island_WaterSimple", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)

    for p_, v_ in (("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT),
                   ("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT),
                   # TWO-SIDED, and this is the whole reason the sea kept disappearing.
                   # The flat sheet's faces point DOWN after the trip, so single-sided culls it
                   # from every camera above the waterline. The flat magenta probe that proved
                   # the mesh "draws" was two-sided; the real material was not, and four
                   # renders came back byte-identical while the water material was retuned.
                   # A sheet costs nothing to draw both ways.
                   ("two_sided", True)):
        try:
            m.set_editor_property(p_, v_)
        except Exception as e:
            res["errors"].append("water %s: %s" % (p_, e))
    try:
        m.set_editor_property("translucency_lighting_mode",
                              unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    except Exception as e:
        res["errors"].append("translucency mode: %s" % str(e)[:140])

    # =====================================================================================
    # 1. DEPTH, in metres, from the seabed height texture sampled by world XY
    # =====================================================================================
    wp = n(m, unreal.MaterialExpressionWorldPosition, -2600, 0)
    xy = n(m, unreal.MaterialExpressionComponentMask, -2440, 0)
    for c, v in (("r", True), ("g", True), ("b", False), ("a", False)):
        try: xy.set_editor_property(c, v)
        except Exception: pass
    wire(wp, "", xy, "", "worldpos->mask")

    off = n(m, unreal.MaterialExpressionAdd, -2300, 0)
    offc = const(m, -2440, 120, -min_uu)
    wire(xy, "", off, "A", "mask->add.A")
    wire(offc, "", off, "B", "offset->add.B")

    div = n(m, unreal.MaterialExpressionDivide, -2160, 0)
    divc = const(m, -2300, 130, span_uu)
    wire(off, "", div, "A", "add->div.A")
    wire(divc, "", div, "B", "span->div.B")

    tex = unreal.EditorAssetLibrary.load_asset(TEX + "/T_Island_SeabedHeight")

    # NO MIPMAPS ON THE DEPTH TEXTURE.
    #
    # The water is a 20 km sheet seen at a grazing angle, so Unreal picks a very coarse mip for
    # it -- around mip 4, which is 128x128 over 800 m, or 6.25 m per texel. The depth ramp then
    # quantises into blocks of about that size, and the render showed exactly that: hard-edged
    # teal patches roughly 5 m across scattered over the navy.
    #
    # They were twice misread. First as shadows -- but they are BRIGHTER than their surround,
    # and shadows darken. Then as the roughness noise, whose wavelength happens to be a similar
    # 4.5 m; narrowing that range from 0.055..0.170 to 0.078..0.118 changed nothing at all,
    # which is what ruled it out. A coincidence of scale is not evidence.
    #
    # This texture is data, not decoration: every texel is a depth in metres, and averaging
    # depths down a mip chain is meaningless. It should never have had mips.
    if tex is not None:
        for prop, val in (("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS),
                          ("filter", unreal.TextureFilter.TF_BILINEAR)):
            try:
                tex.set_editor_property(prop, val)
                res.setdefault("depth_texture", {})[prop] = "ok"
            except Exception as e:
                res.setdefault("depth_texture", {})[prop] = "FAILED: %s" % str(e)[:100]
        try:
            unreal.EditorAssetLibrary.save_asset(TEX + "/T_Island_SeabedHeight")
            res["depth_texture"]["saved"] = True
        except Exception as e:
            res["errors"].append("save depth texture: %s" % str(e)[:120])
    samp = n(m, unreal.MaterialExpressionTextureSample, -2000, 0)
    samp.set_editor_property("texture", tex)
    try:
        samp.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    except Exception as e:
        res["errors"].append("sampler: %s" % str(e)[:120])
    wire(div, "", samp, "UVs", "uv->sample")

    # samp.R is already metres of depth, >= 0. No negation, no scale: every stop below is
    # written in metres so it can be checked directly against the reference's depth column.

    # =====================================================================================
    # 2. RIPPLE BAND FIELD -- the interlocking sinuous bands, at TWO world scales
    # =====================================================================================
    #
    # Ranked failure 2: "interlocking sinuous bands lighter AND less saturated than their
    # troughs at 0.3-0.7 m under a 3-6 m swell grouping; ours reads as posterised polygons at
    # one scale". Measured on our render: pale #425961 patches 2-6 m across with 1 px hard
    # edges, all at the ONE frequency of the old colour-ripple noise. That is grading-tell #1.
    #
    # The fix is a single scalar `band01` in [0,1] -- 0.5 is flat water, above 0.5 is a
    # sky-facing crest, below is a trough -- built from a fine field MODULATED by a coarse
    # one, so the fine bands are grouped into lighter and darker fields instead of marching at
    # one spacing. band01 then drives five separate things (apparent-depth warp, band
    # lightening, roughness, sparkle gating, plume shredding), which is what makes the
    # expression vary as well as the spacing -- TRAPS D1: aperiodic is not sufficient.
    #
    # Preferred source is the authored normal map T_Water_Ripple_N (generated by a sibling
    # script). FAIL SOFT: if it is not on disk yet the same two-scale structure is built from
    # noise, recorded in res["ripple_texture"], and the render is still legible.
    RIP_FINE_M = 6.0     # world tile for the fine octave; the texture carries ~10 crests per
                         # tile, so 6 m lands crest spacing at ~0.6 m -- the spec's 0.3-0.7 m
    RIP_SWELL_M = 30.0   # same texture at 5x -> ~3 m grouping, the spec's 3-6 m swell fields

    riptex = unreal.EditorAssetLibrary.load_asset(TEX + "/T_Water_Ripple_N")
    res["ripple_texture"] = {"path": TEX + "/T_Water_Ripple_N", "loaded": riptex is not None}

    def ripple_uv(tile_m, y):
        """world XY (uu) / tile (uu) -- the same world-XY chain the depth texture uses."""
        d = n(m, unreal.MaterialExpressionDivide, -2160, y)
        c = const(m, -2300, y + 70, tile_m * 100.0)
        wire(xy, "", d, "A", "ripuv%d.A" % int(tile_m))
        wire(c, "", d, "B", "ripuv%d.B" % int(tile_m))
        return d

    if riptex is not None:
        uvA = ripple_uv(RIP_FINE_M, 300)
        uvB = ripple_uv(RIP_SWELL_M, 460)
        rsA = n(m, unreal.MaterialExpressionTextureSample, -2000, 300)
        rsB = n(m, unreal.MaterialExpressionTextureSample, -2000, 460)
        signed = True
        for s, uv, tg in ((rsA, uvA, "ripfine"), (rsB, uvB, "ripswell")):
            s.set_editor_property("texture", riptex)
            try:
                s.set_editor_property("sampler_type",
                                      unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
                res["ripple_texture"]["%s_sampler" % tg] = "NORMAL"
            except Exception as e:
                # Not a normal-compressed texture: fall back to a plain colour sample. Its R
                # is then already 0..1 rather than the unpacked -1..1, and band01 must not
                # re-centre it. Recorded because it changes the arithmetic two blocks down.
                signed = False
                res["ripple_texture"]["%s_sampler" % tg] = "LINEAR_COLOR (%s)" % str(e)[:60]
                try:
                    s.set_editor_property("sampler_type",
                                          unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
                except Exception as e2:
                    res["errors"].append("ripple sampler %s: %s" % (tg, str(e2)[:80]))
            wire(uv, "", s, "UVs", "uv->%s" % tg)

        # X-slope of the ripple normal IS the band field: the face tilted toward the low sky
        # is the bright band, the face tilted away is the trough. Reading a channel rather
        # than the lit result means the bands survive even if the sheet's flipped tangent
        # basis (its faces point down -- see two_sided above) puts the lighting on the wrong
        # side of them.
        #
        # The NORMAL sampler unpacks to -1..1, which is already the signed slope band01 wants.
        # A LINEAR_COLOR fallback hands back 0..1 and has to be re-centred, so which sampler
        # actually bound changes the arithmetic and is recorded above.
        fine_s, swell_s = rsA, rsB
        fine_out = swell_out = "R"
        recenter = not signed
    else:
        # FALLBACK. Two signed smooth octaves; turbulence OFF because turbulence folds the
        # noise about zero and gives ridged cells, not the sinuous signed slopes the spec
        # describes ("Y-junctions and dead-ends, never closed cells").
        fine_s = noise(m, -2000, 300, "ripfine",
                       scale=0.0182,            # 0.01/0.55 m -> 0.55 m crest spacing
                       levels=3, output_min=-1.0, output_max=1.0, turbulence=False)
        swell_s = noise(m, -2000, 460, "ripswell",
                        scale=0.0022,           # 0.01/4.5 m -> 4.5 m swell grouping
                        levels=2, output_min=-1.0, output_max=1.0, turbulence=False)
        fine_out = swell_out = ""
        recenter = False

    def recentre(src, out, y, tag):
        """0..1 -> -1..1 for the non-normal sampler branch."""
        if not recenter:
            return src, out
        mu = n(m, unreal.MaterialExpressionMultiply, -1860, y)
        two = const(m, -2000, y + 70, 2.0)
        wire(src, out, mu, "A", "%s->rc.A" % tag)
        wire(two, "", mu, "B", "%s->rc.B" % tag)
        sb = n(m, unreal.MaterialExpressionSubtract, -1760, y)
        one = const(m, -1860, y + 70, 1.0)
        wire(mu, "", sb, "A", "%s->rcs.A" % tag)
        wire(one, "", sb, "B", "%s->rcs.B" % tag)
        return sb, ""

    fine_s, fine_out = recentre(fine_s, fine_out, 300, "ripfine")
    swell_s, swell_out = recentre(swell_s, swell_out, 460, "ripswell")

    # grouping = 0.75 + 0.35 * swell   -> 0.40..1.10, so the swell field MULTIPLIES the fine
    # band contrast rather than adding another set of stripes. That is the difference between
    # "two frequencies visible" and "one frequency organising the other", and the spec is
    # explicit that the 3-6 m scale "groups the fine bands into lighter and darker fields".
    grpm = n(m, unreal.MaterialExpressionMultiply, -1620, 460)
    grpc = const(m, -1760, 530, 0.35)
    wire(swell_s, swell_out, grpm, "A", "swell->grp.A")
    wire(grpc, "", grpm, "B", "grpamp->grp.B")
    grp = n(m, unreal.MaterialExpressionAdd, -1500, 460)
    grpb = const(m, -1620, 530, 0.75)
    wire(grpm, "", grp, "A", "grpm->grp.A")
    wire(grpb, "", grp, "B", "grpbase->grp.B")

    bmul = n(m, unreal.MaterialExpressionMultiply, -1380, 340)
    wire(fine_s, fine_out, bmul, "A", "fine->bmul.A")
    wire(grp, "", bmul, "B", "grp->bmul.B")
    bamp = n(m, unreal.MaterialExpressionMultiply, -1260, 340)
    bampc = const(m, -1380, 410, 0.60)
    wire(bmul, "", bamp, "A", "bmul->bamp.A")
    wire(bampc, "", bamp, "B", "bandamp->bamp.B")

    # ...plus a small unmodulated swell lift, so the 3-6 m scale also shows as whole lighter
    # and darker FIELDS and not only as a contrast envelope.
    blift = n(m, unreal.MaterialExpressionMultiply, -1380, 560)
    bliftc = const(m, -1500, 630, 0.12)
    wire(swell_s, swell_out, blift, "A", "swell->blift.A")
    wire(bliftc, "", blift, "B", "bliftamp->blift.B")
    bsum = n(m, unreal.MaterialExpressionAdd, -1140, 400)
    wire(bamp, "", bsum, "A", "bamp->bsum.A")
    wire(blift, "", bsum, "B", "blift->bsum.B")
    bhalf = n(m, unreal.MaterialExpressionAdd, -1020, 400)
    bhalfc = const(m, -1140, 470, 0.5)
    wire(bsum, "", bhalf, "A", "bsum->bhalf.A")
    wire(bhalfc, "", bhalf, "B", "half->bhalf.B")
    band01 = n(m, unreal.MaterialExpressionSaturate, -900, 400)
    wire(bhalf, "", band01, "", "bhalf->band01")

    # =====================================================================================
    # 3. APPARENT-DEPTH WARP -- the ladder wanders with the ripple, at two scales
    # =====================================================================================
    #
    # RIPPLE IN THE COLOUR, not just the roughness. The pool's interior variation used to come
    # from a shadow-aliasing artefact; this is the authored replacement. The reference's ramp
    # is "warped locally by the ripple field (+/-1-2 m apparent depth)", so the warp is added
    # to depth in METRES and both scales contribute:
    #   * `rip`, kept from the previous build at scale 0.0033 (3 m), retuned from +/-0.055 of
    #     a normalised alpha to +/-1.6 m of real depth -- the same physical amount it used to
    #     mean at the old 30 m divisor, now stated in the units it actually is.
    #   * band01, the 0.55 m fine field, at +/-0.7 m.
    # Colour ONLY. Opacity and the surf gate keep the clean depth so the shallows stay clear
    # and the paid-for "surf needs water" gate is not perturbed.
    rip = noise(m, -2000, 640, "ripplecol",
                scale=0.0033,                    # 0.01/3 m -> 3 m wander, unchanged
                levels=3, output_min=-1.6, output_max=1.6, turbulence=True)
    bwarp = n(m, unreal.MaterialExpressionSubtract, -780, 520)
    bwc = const(m, -900, 590, 0.5)
    wire(band01, "", bwarp, "A", "band01->bwarp.A")
    wire(bwc, "", bwarp, "B", "half->bwarp.B")
    bwarpa = n(m, unreal.MaterialExpressionMultiply, -660, 520)
    bwarpc = const(m, -780, 590, 1.4)            # +/-0.5 * 1.4 = +/-0.7 m
    wire(bwarp, "", bwarpa, "A", "bwarp->amp.A")
    wire(bwarpc, "", bwarpa, "B", "warpamp->amp.B")

    # WARP CLAMPED, 2026-09-02. The warp is documented as "+/-1.6 m" (rip) and "+/-0.7 m"
    # (band), i.e. an EDGE effect that should never decide which rung a pixel lands on. It was
    # deciding exactly that: at a measured 6 m of real depth the pool renders R = 4, below even
    # the teal stop's own R of 8 and matching only the steel/navy stops, while the ladder's
    # arithmetic at 6 m calls for sRGB (82, 179, 156). Depth is right (debug render: 6-7 m),
    # the sky mix is ruled out (null test), the band term is gated to zero inside the cove --
    # so the inflation is in this sum, and the only unbounded member is a
    # MaterialExpressionNoise whose output_min/output_max are set through a try/except that
    # swallows a silent no-op (a value that echoes correctly and means nothing: this project's
    # most expensive recurring bug).
    #
    # Summing the two warps FIRST and clamping the total to its documented magnitude makes the
    # graph honest about its own intent, and immune to whether those properties took.
    warp_sum = n(m, unreal.MaterialExpressionAdd, -1000, 600)
    wire(rip, "", warp_sum, "A", "rip->warpsum.A")
    wire(bwarpa, "", warp_sum, "B", "bandwarp->warpsum.B")
    warp_cl = n(m, unreal.MaterialExpressionClamp, -800, 600)
    wire(warp_sum, "", warp_cl, "", "warpsum->clamp")
    wire(const(m, -1000, 680, -2.3), "", warp_cl, "Min", "warpmin->clamp")
    wire(const(m, -1000, 730, 2.3), "", warp_cl, "Max", "warpmax->clamp")
    dwarp = n(m, unreal.MaterialExpressionAdd, -540, 560)
    wire(samp, "R", dwarp, "A", "depth->dwarp.A")
    wire(warp_cl, "", dwarp, "B", "warpclamped->dwarp.B")
    res["depth_warp_clamp_m"] = 2.3

    # =====================================================================================
    # WORKING-SPACE GAIN: KEPT, and here is why, because the argument for removing it is good
    # and it is still wrong. The gain's stated purpose is to compensate for the body colour being
    # diluted by the Fresnel sky mix, and block 6 now uses a physical Schlick curve which cut
    # that dilution about five-fold -- so on the face of it the gain became a correction for
    # something already fixed. Removing it was tried, measured, and reverted.
    #
    # What the argument misses is that the gain is a MULTIPLIER, so it scales the G-B MARGIN
    # along with the brightness. At the teal stop raw G-B is +0.0066; at gain 1.5 it is +0.038,
    # a 5.7x wider margin, and that margin is what survives being mixed with a blue sky. Dropping
    # the gains took rule 5 from 2.83% of frame green to 0.01% while darkening the water by only
    # 10% (luma 159.8 -> 145.3). It bought almost nothing and cost the whole feature.
    #
    # The water IS still too bright -- against ideal-02 the reference's cove water is DARKER than
    # its rock (luma 71.9 vs 90.1, ratio 0.80) and ours is 2.17 -- but the brightness is not in
    # these stops. It is the analytic sky reflection, which has no notion of occlusion: inside a
    # 112 m pothole the water should be mirroring dark cliff, not open sky. That is the fix worth
    # making, and it belongs in block 6, not here.
    #
    # LADDER x1.40, 2026-09-02 -- BREAKING THE AMBIENT COUPLING.
    #
    # The pool's colour had been arriving through the SCENE's ambient: the water body is lit by
    # it, so `skylight_intensity` was simultaneously the pool's turquoise and the rock's grey.
    # A null test proved the rock's desaturation is the captured (blue) skylight -- limestone
    # renders sat 0.535 / R-G +34 unlit and 0.06 / -1 lit -- so the ambient had to come down,
    # and the pool went navy with it. That is one knob owning two subjects, which is the shape
    # of problem this file's cove-occlusion term was written to avoid.
    #
    # The stops carry the compensation instead: x1.40 restores the ladder's own radiance at
    # skylight 0.55, so the pool's colour is a property of the WATER rather than of how much
    # sky happens to be lighting the scene. G>=B is preserved at every stop by construction
    # (a uniform scale cannot change the sign of G-B), so rule 5 is unaffected by the change.
    #
    # 4. THE DEPTH COLOUR LADDER -- five stops, four chained lerps, keyed in metres
    # =====================================================================================
    #
    # Sub-alphas are built so that each one is still 0 where the previous has not yet reached
    # 1: a1 saturates at 1.5 m and a2 starts at 1.5 m, and so on. The chain therefore never
    # double-blends and each stop is reached exactly at its own depth.
    #
    # COLOUR CONVERSION. The spec quotes sRGB sampled off the reference; materials are LINEAR.
    #   lin = ((s + 0.055) / 1.055) ^ 2.4   for s > 0.04045, else s / 12.92,  s = srgb/255
    # Worked per stop below.
    #
    # WORKING-SPACE GAIN. The sampled linear is the value of a rendered PIXEL, which is the
    # water body already diluted by the Fresnel sky mix and then graded. The `deep` constant
    # this file arrived at by bracketing over several renders was (0.028, 0.062, 0.112)
    # against reference #023349 whose sampled linear is (0.0006, 0.033, 0.067) -- a ratio of
    # 1.87 on G and 1.68 on B. So the deep end of the ladder needs roughly a 1.8x gain to land
    # on its target, and the shallow end needs none, because the sky mix is now depth-gated
    # down to 22% there (block 6). The gain is therefore ramped 1.0 -> 1.8 with depth, stop by
    # stop, and each stop records both the raw conversion and the gain applied.

    # STOP 0 -- 0 m, awash. #7fb390 rgb(127,179,144) @ (1450,725) i04, "sand seen through a
    # skin of water", the pale sage where sand albedo still dominates.
    #   R 127/255=0.498039 -> (0.553039/1.055)^2.4 = 0.524208^2.4 = 0.2122
    #   G 179/255=0.701961 -> (0.756961/1.055)^2.4 = 0.717499^2.4 = 0.4508
    #   B 144/255=0.564706 -> (0.619706/1.055)^2.4 = 0.587399^2.4 = 0.2789
    # gain 1.00 (opacity here is 0.04, so this stop is 4% of the pixel and must not be hot).
    C0 = col3(m, -540, 700, 0.297, 0.631, 0.391)

    # STOP 1 -- 1.5 m, jade. #539076 rgb(83,144,118) @ (285,585) i02.
    #   R 83/255=0.325490 -> 0.360654^2.4 = 0.0865
    #   G 144/255                          = 0.2789
    #   B 118/255=0.462745 -> 0.490754^2.4 = 0.1811
    # gain 1.20 -> (0.104, 0.335, 0.217). G/B = 1.54: unambiguously green-dominant, which is
    # ranked failure 1 and the reason this stop exists at all.
    C1 = col3(m, -540, 780, 0.146, 0.469, 0.304)

    # STOP 2 -- 3.5 m, shelf teal. #0d7775 rgb(13,119,117) @ (500,620) i02.
    #   R 13/255=0.050980 -> 0.100455^2.4 = 0.0040
    #   G 119/255=0.466667 -> 0.494471^2.4 = 0.1846
    #   B 117/255=0.458824 -> 0.487037^2.4 = 0.1780
    # gain 1.50 -> (0.006, 0.277, 0.267). Pushed to (0.006, 0.300, 0.262): the reference has
    # G within 2 of B here, and the sky lerp downstream is B-dominant (0.44,0.62,0.86), so a
    # body colour at parity comes out of the render blue. Biasing G/B to 1.15 in the body is
    # what makes the shelf land at parity in the PIXEL, which is where the criterion is read.
    C2 = col3(m, -540, 860, 0.008, 0.420, 0.367)

    # STOP 3 -- 7 m, steel. #044153 rgb(4,65,83) @ (800,600) i04. This is where blue takes
    # over, and the crossover between stops 2 and 3 IS the shelf break the spec calls a drawn
    # line.
    #   R 4/255=0.015686 <= 0.04045 -> 0.015686/12.92 = 0.0012
    #   G 65/255=0.254902 -> 0.293746^2.4 = 0.0529
    #   B 83/255=0.325490 -> 0.360654^2.4 = 0.0865
    # gain 1.80 -> (0.002, 0.095, 0.156)
    C3 = col3(m, -540, 940, 0.003, 0.133, 0.218)

    # STOP 4 -- 14 m and beyond, open-sea near-black. #00234f rgb(0,35,79), the median of the
    # clean deep window (1480,600)-(1672,941) in i01.
    #   R 0
    #   G 35/255=0.137255 -> 0.182233^2.4 = 0.0168
    #   B 79/255=0.309804 -> 0.345786^2.4 = 0.0782
    # gain 1.80 -> (0.000, 0.030, 0.141)
    #
    # DARKER THAN THE OLD `deep` (0.028, 0.062, 0.112), deliberately, and this reverses an
    # earlier decision. That constant was bracketed against a palette histogram: fully neutral
    # (0.052,0.068,0.086) cost 7 points of aerial match, so it was set between neutral and
    # navy. What the histogram could not say is that the reference's pale sea cells come from
    # GRAZING sky reflection, not from a pale body -- water-deep.md measures the clean deep
    # window at luma 31 with zero sparkle, against our render's luma p95 of 207. The pale half
    # of the reference histogram is now supplied by the Fresnel term and the glitter corridor
    # (blocks 6 and 10), so the body is free to be as dark as it actually is. If the aerial
    # palette match falls, this constant is the one-line revert.
    C4 = col3(m, -540, 1020, 0.000, 0.042, 0.197)

    def subalpha(lo, width, y, tag):
        """saturate((depth_warped - lo) / width) -- one rung of the ladder."""
        s = n(m, unreal.MaterialExpressionSubtract, -420, y)
        lc = const(m, -540, y + 60, lo)
        wire(dwarp, "", s, "A", "%s->sub.A" % tag)
        wire(lc, "", s, "B", "%s->sub.B" % tag)
        d = n(m, unreal.MaterialExpressionDivide, -320, y)
        wc = const(m, -420, y + 60, width)
        wire(s, "", d, "A", "%s->div.A" % tag)
        wire(wc, "", d, "B", "%s->div.B" % tag)
        sa = n(m, unreal.MaterialExpressionSaturate, -230, y)
        wire(d, "", sa, "", "%s->sat" % tag)
        return sa

    # LADDER_CLARITY -- the one knob that decides where each colour lands in OUR bathymetry.
    #
    # The stop COLOURS come from the reference and are right; the depths they were keyed at were
    # inferred from how the reference LOOKS, and they do not match the landform this project
    # actually builds. Measured: `IslandConfig.cove.floorDepthM` is -10, so the whole cove pool
    # sits at ~10 m, and the shelf runs 0.8-11 m. Against 0/1.5/3.5/7/14 m rungs that puts every
    # single water pixel at or past the STEEL stop, which is blue -- hence rule 5 failing with
    # 0.00% G>B on both frames while the references measure 6.1% and 18.8%.
    #
    # Proof it was the rungs and not the sky: making the Fresnel physical (block 6, exponent 5.0)
    # took the cove's mean water from rgb(121,156,182) to rgb(102,141,172) -- visibly less sky --
    # and the median G-B went the WRONG way, -23 to -29. Less sky over a blue body is just a
    # darker blue body. The body itself had to change.
    #
    # 2.5x is "clearer water", which is the physically honest reading: a karst lagoon over white
    # limestone sand has a far lower extinction coefficient than the open coastal water these
    # depths were first guessed for. It puts the 10 m pool floor inside the JADE->TEAL rung and
    # leaves open ocean (tens of metres) still resolving to navy.
    LADDER_CLARITY = 2.5
    _c = LADDER_CLARITY
    a1 = subalpha(0.0,      1.5 * _c, 1120, "lad1")   # awash -> jade   over 0 - 3.8 m
    a2 = subalpha(1.5 * _c, 2.0 * _c, 1200, "lad2")   # jade  -> teal   over 3.8 - 8.8 m
    a3 = subalpha(3.5 * _c, 3.5 * _c, 1280, "lad3")   # teal  -> steel  over 8.8 - 17.5 m
    a4 = subalpha(7.0 * _c, 7.0 * _c, 1360, "lad4")   # steel -> navy   over 17.5 - 35 m
    res["ladder_clarity"] = LADDER_CLARITY
    res["ladder_depths_m"] = [0.0, 1.5 * _c, 3.5 * _c, 7.0 * _c, 14.0 * _c]

    L1 = n(m, unreal.MaterialExpressionLinearInterpolate, -120, 700)
    wire(C0, "", L1, "A", "C0->L1.A")
    wire(C1, "", L1, "B", "C1->L1.B")
    wire(a1, "", L1, "Alpha", "a1->L1.Alpha")
    L2 = n(m, unreal.MaterialExpressionLinearInterpolate, -20, 780)
    wire(L1, "", L2, "A", "L1->L2.A")
    wire(C2, "", L2, "B", "C2->L2.B")
    wire(a2, "", L2, "Alpha", "a2->L2.Alpha")
    L3 = n(m, unreal.MaterialExpressionLinearInterpolate, 80, 860)
    wire(L2, "", L3, "A", "L2->L3.A")
    wire(C3, "", L3, "B", "C3->L3.B")
    wire(a3, "", L3, "Alpha", "a3->L3.Alpha")
    ladder = n(m, unreal.MaterialExpressionLinearInterpolate, 180, 940)
    wire(L3, "", ladder, "A", "L3->ladder.A")
    wire(C4, "", ladder, "B", "C4->ladder.B")
    wire(a4, "", ladder, "Alpha", "a4->ladder.Alpha")

    # =====================================================================================
    # 5. OPACITY -- depth-driven, so the beach continues underwater
    # =====================================================================================
    #
    # Ranked failure 3: "the beach must continue underwater through an olive/jade tint for
    # 3-8 m, ours cuts to opaque navy in ~2 px". The old ramp was lerp(0.22, 0.97,
    # saturate(depth/30)): a 0.22 floor at the waterline is already a quarter-opaque sheet
    # over the sand, and a /30 alpha means the shallows never leave the floor anyway.
    #
    # The spec states the curve outright (feature 4 pbr): "opacity near 0 at depth 0, ~0.5 by
    # 2-3 m, ~0.95 by 8-10 m". That is not a straight line, so it is two lerps rather than a
    # Power node -- same shape, and only node types already proven in this graph.
    od1 = n(m, unreal.MaterialExpressionDivide, -420, 1500)
    odc1 = const(m, -540, 1560, 2.5)
    wire(samp, "R", od1, "A", "depth->od1.A")
    wire(odc1, "", od1, "B", "2p5->od1.B")
    oa1 = n(m, unreal.MaterialExpressionSaturate, -300, 1500)
    wire(od1, "", oa1, "", "od1->sat")

    od2s = n(m, unreal.MaterialExpressionSubtract, -420, 1600)
    od2c = const(m, -540, 1660, 2.5)
    wire(samp, "R", od2s, "A", "depth->od2s.A")
    wire(od2c, "", od2s, "B", "2p5->od2s.B")
    od2 = n(m, unreal.MaterialExpressionDivide, -300, 1600)
    od2d = const(m, -420, 1660, 6.5)
    wire(od2s, "", od2, "A", "od2s->od2.A")
    wire(od2d, "", od2, "B", "6p5->od2.B")
    oa2 = n(m, unreal.MaterialExpressionSaturate, -180, 1600)
    wire(od2, "", oa2, "", "od2->sat")

    # 0.04 -> 0.15. MEASURED: at a 4% floor the jade stop cannot tint anything, so the shelf
    # rendered as bare seabed -- a transect across the aerial's shallows read rgb(49,56,66) then
    # rgb(60,62,66), near-neutral grey, with G-B never once positive anywhere in the frame. The
    # spec asks for sand VISIBLE THROUGH a jade tint (3-8 m of legible seabed), not sand with a
    # film of nothing on it. 0.15 keeps the seabed readable while letting the ladder's green
    # stops actually colour it, which is rule 5 of the bible and the loudest single failure.
    oplo = const(m, -180, 1440, 0.15)     # was 0.22, then 0.04. At the waterline the water must be a
                                          # window: reference sand mottling at 0.5 m depth
                                          # still carries ~60% of dry-sand contrast.
    opmid = const(m, -180, 1490, 0.50)    # ~0.5 by 2.5 m, straight from the spec
    ophi = const(m, -180, 1690, 0.97)     # ~0.95-0.97 by 9 m
    opA = n(m, unreal.MaterialExpressionLinearInterpolate, -60, 1500)
    wire(oplo, "", opA, "A", "oplo->opA.A")
    wire(opmid, "", opA, "B", "opmid->opA.B")
    wire(oa1, "", opA, "Alpha", "oa1->opA.Alpha")
    op = n(m, unreal.MaterialExpressionLinearInterpolate, 60, 1600)
    wire(opA, "", op, "A", "opA->op.A")
    wire(ophi, "", op, "B", "ophi->op.B")
    wire(oa2, "", op, "Alpha", "oa2->op.Alpha")

    # =====================================================================================
    # 6. ANALYTIC SKY REFLECTION, weighted by Fresnel -- kept, and depth-gated
    # =====================================================================================
    #
    # The sea has been albedo and nothing else. Forward shading has no screen-space reflection,
    # and a SphereReflectionCapture was added, measured and removed: the open sea came back at
    # rgb(9.4, 28.8, 49.9) with it against rgb(9.3, 28.7, 50.0) without -- identical. So the
    # specular path simply is not delivering, and the sea sat at rgb(9, 29, 50), dark and
    # saturated, against a reference of pale, nearly neutral cells, because a real sea is
    # mostly reflected sky.
    #
    # It does not need a capture. The sky here is a known analytic gradient, so the water can
    # evaluate the SAME gradient along its reflected view direction and blend by Fresnel. That
    # is what makes water read correctly: near-vertical views show the water body, grazing
    # views show the sky, and the aerial camera at 21 degrees above the horizon is looking at
    # the sea almost edge-on across most of the frame -- which is exactly where the reference's
    # sea is palest.
    #
    # RETUNED: the reflection is now gated by depth. It used to apply at full strength over
    # the sand, which is the other half of why the shallows came out blue -- a B-dominant sky
    # colour mixed at 0.5 Fresnel into a jade body is a cyan body. The reference is explicit
    # that at the waterline "the ladder starts at the sand's own colour", so the sky mix runs
    # 0.22 of full at zero depth to 1.0 past 6 m. Open water is untouched.
    refl = n(m, unreal.MaterialExpressionReflectionVectorWS, -1200, 1700)
    rz = n(m, unreal.MaterialExpressionComponentMask, -1060, 1700)
    for prop, val in (("r", False), ("g", False), ("b", True), ("a", False)):
        try:
            rz.set_editor_property(prop, val)
        except Exception as e:
            res["errors"].append("reflmask %s: %s" % (prop, str(e)[:70]))
    wire(refl, "", rz, "", "reflvector->maskZ")
    rzs = n(m, unreal.MaterialExpressionSaturate, -940, 1700)
    wire(rz, "", rzs, "", "reflZ->sat")

    # The same two colours the sky dome is built from, so sea and sky agree by construction.
    # MOVED WITH THE DOME, 2026-09-02. The comment above is the contract -- "the same two
    # colours the sky dome is built from, so sea and sky agree by construction" -- so raising
    # the dome without these would make the sea reflect a sky that no longer exists. Both
    # changed in one edit for that reason; see make_sky.py for the measurement that set them.
    skyhor = col3(m, -940, 1790, 1.055, 1.043, 1.266)
    skyzen = col3(m, -940, 1870, 0.288, 0.572, 1.060)
    skycol = n(m, unreal.MaterialExpressionLinearInterpolate, -760, 1790)
    wire(skyhor, "", skycol, "A", "skyhor->skycol.A")
    wire(skyzen, "", skycol, "B", "skyzen->skycol.B")
    wire(rzs, "", skycol, "Alpha", "reflZ->skycol.Alpha")

    # ---- COVE OCCLUSION: inside the pothole the water mirrors CLIFF, not sky ----------------
    #
    # The reflection above is analytic -- it evaluates the sky gradient along the reflected view
    # vector -- which is the right forward-safe substitute in open water and simply wrong inside
    # an amphitheatre. A 112 m wall around a 53 m pool subtends 61 degrees from the pool centre,
    # so most of what the cove's surface can actually see is rock.
    #
    # MEASURED: against ideal-02 the reference's cove water is DARKER than its rock (luma 71.9
    # vs 90.1, a ratio of 0.80). Ours was 2.17 -- water 145.3, rock 67.1 -- and the excess is not
    # in the depth ladder (dropping the stops' working-space gain darkened the water by only 10%
    # while destroying the green). It is bright sky being reflected where there is no sky.
    #
    # The mask is radial and needs no new inputs beyond world position: inside COVE_R_INNER the
    # reflection is mostly cliff, outside COVE_R_OUTER it is untouched open ocean, and the ramp
    # between them is the pothole's mouth. Radius comes from IslandConfig's own rimRadiusM so
    # this cannot drift from the landform.
    COVE_R_INNER, COVE_R_OUTER = 58.0, 132.0     # metres; rimRadiusM is 62
    COVE_CLIFF_REFLECT = (0.055, 0.049, 0.040)   # shaded limestone, linear -- what the pool sees
    COVE_MIX_MAX = 0.80                          # never a perfect mirror of rock

    wpc = n(m, unreal.MaterialExpressionWorldPosition, -1420, 1600)
    wpc_xy = n(m, unreal.MaterialExpressionComponentMask, -1300, 1600)
    for ch, on in (("r", True), ("g", True), ("b", False), ("a", False)):
        try:
            wpc_xy.set_editor_property(ch, on)
        except Exception as e:
            res["errors"].append("covemask xy %s: %s" % (ch, str(e)[:60]))
    wire(wpc, "", wpc_xy, "", "worldpos->coveXY")
    cove_r_uu = n(m, unreal.MaterialExpressionLength, -1180, 1600)
    wire(wpc_xy, "", cove_r_uu, "", "coveXY->length")
    cove_r_m = n(m, unreal.MaterialExpressionMultiply, -1060, 1600)
    wire(cove_r_uu, "", cove_r_m, "A", "coveR->m.A")
    wire(const(m, -1180, 1660, 0.01), "", cove_r_m, "B", "cm2m->coveR.B")

    # saturate((r - inner) / (outer - inner)) -- 0 deep inside the cove, 1 out at sea.
    cove_sub = n(m, unreal.MaterialExpressionSubtract, -940, 1600)
    wire(cove_r_m, "", cove_sub, "A", "coveR->sub.A")
    wire(const(m, -1060, 1660, COVE_R_INNER), "", cove_sub, "B", "inner->sub.B")
    cove_div = n(m, unreal.MaterialExpressionDivide, -820, 1600)
    wire(cove_sub, "", cove_div, "A", "coveSub->div.A")
    wire(const(m, -940, 1660, max(1e-3, COVE_R_OUTER - COVE_R_INNER)), "", cove_div, "B",
         "span->div.B")
    cove_open = n(m, unreal.MaterialExpressionSaturate, -700, 1600)
    wire(cove_div, "", cove_open, "", "coveDiv->sat")

    # mix = COVE_MIX_MAX * (1 - openness): how much cliff replaces sky.
    cove_closed = n(m, unreal.MaterialExpressionOneMinus, -600, 1600)
    wire(cove_open, "", cove_closed, "", "coveOpen->oneminus")
    cove_mix = n(m, unreal.MaterialExpressionMultiply, -520, 1600)
    wire(cove_closed, "", cove_mix, "A", "coveClosed->mix.A")
    wire(const(m, -600, 1660, COVE_MIX_MAX), "", cove_mix, "B", "mixmax->mix.B")

    cliffcol = col3(m, -700, 1700, *COVE_CLIFF_REFLECT)
    skycol_occ = n(m, unreal.MaterialExpressionLinearInterpolate, -400, 1790)
    wire(skycol, "", skycol_occ, "A", "skycol->occ.A")
    wire(cliffcol, "", skycol_occ, "B", "cliffcol->occ.B")
    wire(cove_mix, "", skycol_occ, "Alpha", "coveMix->occ.Alpha")
    skycol = skycol_occ
    res["cove_reflection_occlusion"] = {
        "r_inner_m": COVE_R_INNER, "r_outer_m": COVE_R_OUTER,
        "cliff_linear": list(COVE_CLIFF_REFLECT), "mix_max": COVE_MIX_MAX}

    # Fresnel: little reflection looking straight down, most of it at a grazing angle.
    # Broadened earlier and kept: the analytic reflection took the aerial's palette match from
    # 43.6% to 50.6% in one change, its biggest colour gain, and a lower exponent spreads it
    # down from grazing angles into the mid-field where the reference's sea is also pale.
    fres = n(m, unreal.MaterialExpressionFresnel, -940, 1960)
    # SCHLICK, not a tuned curve. exponent 3.1 -> 5.0 and base 0.055 -> 0.02.
    #
    # Rule 5 -- "the water ladder reaches green" -- failed on BOTH frames with not one pixel of
    # G>B anywhere, while the references measure 6.1% (ideal-02) and 18.8% (ideal-04). The ladder
    # itself was never the problem: its first three stops are built G>=B from sampled sRGB, and
    # its own result JSON confirms them. The sky reflection was simply drowning the water body.
    #
    # Measured: the cove pool's mean over all water pixels was rgb(121, 156, 182) -- the sky
    # colour diluted -- with median G-B of -23, and the aerial -65.
    #
    # Fresnel for water is F0 + (1-F0)(1-cos0)^5 with F0 = 0.02. At a 70 degree incidence, which
    # is roughly what fills both of these frames, that is 0.14. The old 3.1/0.055 curve gave 0.31
    # there -- more than twice the sky, and about five times the real 0.06 -- so the body colour
    # was outvoted everywhere except straight down. The exponent is the whole fix; the clamp and
    # the depth gate below are left alone so the horizon still goes properly mirror-like.
    for prop, val in (("exponent", 5.0), ("base_reflect_fraction", 0.02)):
        try:
            fres.set_editor_property(prop, val)
        except Exception as e:
            res["errors"].append("fresnel %s: %s" % (prop, str(e)[:70]))
    fclamp = n(m, unreal.MaterialExpressionClamp, -760, 1960)
    fmin = const(m, -940, 2050, 0.03)
    fmax = const(m, -940, 2110, 0.82)
    wire(fres, "", fclamp, "", "fresnel->clamp")
    wire(fmin, "", fclamp, "Min", "fmin->clamp")
    wire(fmax, "", fclamp, "Max", "fmax->clamp")

    skyd = n(m, unreal.MaterialExpressionDivide, -940, 2180)
    skydc = const(m, -1060, 2240, 6.0)
    wire(samp, "R", skyd, "A", "depth->skyd.A")
    wire(skydc, "", skyd, "B", "six->skyd.B")
    skyds = n(m, unreal.MaterialExpressionSaturate, -820, 2180)
    wire(skyd, "", skyds, "", "skyd->sat")
    skygm = n(m, unreal.MaterialExpressionMultiply, -700, 2180)
    skygc = const(m, -820, 2240, 0.78)
    wire(skyds, "", skygm, "A", "skyds->gate.A")
    wire(skygc, "", skygm, "B", "0p78->gate.B")
    skyg = n(m, unreal.MaterialExpressionAdd, -580, 2180)
    skygb = const(m, -700, 2240, 0.22)
    wire(skygm, "", skyg, "A", "skygm->gate.A")
    wire(skygb, "", skyg, "B", "0p22->gate.B")
    skyalpha = n(m, unreal.MaterialExpressionMultiply, -460, 2050)
    wire(fclamp, "", skyalpha, "A", "fresnel->skyalpha.A")
    wire(skyg, "", skyalpha, "B", "depthgate->skyalpha.B")

    # =====================================================================================
    # 7. BAND LIGHTENING -- bands lighter AND less saturated than their troughs
    # =====================================================================================
    #
    # The tonal move the spec measures is small and specific: band #0b5779 vs trough #002d41
    # at (1010,742)/(1010,756); band #2f8886 vs trough #09555f at (480,640)/(480,652). "Band =
    # trough shifted +25-40 luma and -30-50% saturation, hue nudged toward sky grey-blue" --
    # because the band shows reflected pale sky, not a lighter water body. That is a LERP
    # toward a desaturated sky colour, not an add of grey, which is precisely why the old
    # colour-noise-plus-grade produced flat #425961 polygons instead.
    #
    # Target colour is the horizon sky at 0.35 strength: (0.44,0.62,0.86) * 0.35 =
    # (0.154, 0.217, 0.301) -- pale, low-saturation, blue-grey. Weighted by:
    #   * band01 above 0.5 only (troughs must not darken toward it),
    #   * the Fresnel term, since "band brightness grows toward the horizon-facing camera side",
    #   * saturate(depth/3), because the spec measures the bands "nearly vanish inside ~5 m of
    #     sand" where the cove is wind-shadowed and glassy.
    bandsky = col3(m, 180, 700, 0.154, 0.217, 0.301)
    blf = n(m, unreal.MaterialExpressionSubtract, -780, 760)
    blfc = const(m, -900, 820, 0.5)
    wire(band01, "", blf, "A", "band01->lift.A")
    wire(blfc, "", blf, "B", "half->lift.B")
    blfg = n(m, unreal.MaterialExpressionMultiply, -660, 760)
    blfgc = const(m, -780, 820, 2.2)             # +/-0.5 -> 0..1.1, saturated next
    wire(blf, "", blfg, "A", "lift->gain.A")
    wire(blfgc, "", blfg, "B", "liftgain->gain.B")
    blfs = n(m, unreal.MaterialExpressionSaturate, -540, 760)
    wire(blfg, "", blfs, "", "liftgain->sat")

    bdg = n(m, unreal.MaterialExpressionDivide, -780, 880)
    bdgc = const(m, -900, 940, 3.0)
    wire(samp, "R", bdg, "A", "depth->bandgate.A")
    wire(bdgc, "", bdg, "B", "three->bandgate.B")
    bdgs = n(m, unreal.MaterialExpressionSaturate, -660, 880)
    wire(bdg, "", bdgs, "", "bandgate->sat")

    bw1 = n(m, unreal.MaterialExpressionMultiply, -420, 800)
    wire(blfs, "", bw1, "A", "bandlift->bw1.A")
    wire(bdgs, "", bw1, "B", "bandgate->bw1.B")
    bw2 = n(m, unreal.MaterialExpressionMultiply, -300, 800)
    wire(bw1, "", bw2, "A", "bw1->bw2.A")
    wire(fclamp, "", bw2, "B", "fresnel->bw2.B")
    bandw = n(m, unreal.MaterialExpressionMultiply, -180, 800)
    bandwc = const(m, -300, 860, 0.85)
    wire(bw2, "", bandw, "A", "bw2->bandw.A")
    wire(bandwc, "", bandw, "B", "bandamp->bandw.B")

    # GATE THE BAND TERM BY THE SAME COVE OCCLUSION AS THE REFLECTION.
    #
    # `banded` mixes the depth ladder toward `bandsky` -- a blue -- weighted by the FRESNEL,
    # which at the cove camera's grazing view sits near its ceiling. So inside the pothole the
    # bands were painting sky-blue over a ladder whose stops are green: measured, the pool read
    # rgb(0-4, 80-88, 139-150), G/B 0.57, while the teal stop it should be showing is
    # sRGB(8, 171, 161), G/B 1.06. R at zero proves the BODY is the teal stop and the blue is
    # arriving on top of it.
    #
    # The reflection term already knows there is no sky in here (block 6's radial mask). The
    # band term is the same physics -- it is a sky colour on a wave slope -- so it takes the
    # same gate. Open water is untouched, which is where the bands were tuned and where they
    # belong: water-pool.md calls the cove "dead calm at the sand".
    bandw_gated = n(m, unreal.MaterialExpressionMultiply, -100, 800)
    wire(bandw, "", bandw_gated, "A", "bandw->gated.A")
    wire(cove_open, "", bandw_gated, "B", "coveopen->gated.B")
    bandw = bandw_gated
    res["band_cove_gated"] = True

    banded = n(m, unreal.MaterialExpressionLinearInterpolate, 300, 860)
    wire(ladder, "", banded, "A", "ladder->banded.A")
    wire(bandsky, "", banded, "B", "bandsky->banded.B")
    wire(bandw, "", banded, "Alpha", "bandw->banded.Alpha")

    withsky = n(m, unreal.MaterialExpressionLinearInterpolate, 420, 940)
    wire(banded, "", withsky, "A", "banded->withsky.A")
    wire(skycol, "", withsky, "B", "skycol->withsky.B")
    wire(skyalpha, "", withsky, "Alpha", "skyalpha->withsky.Alpha")

    # NULL-TEST SWITCH (look_tunables water_sky_kill). The cove pool renders rgb(4,88,150),
    # G/B 0.59, while the depth ladder's own stop at that depth is sRGB(8,171,161), G/B 1.06 --
    # so blue is arriving on top of a green body. Gating the ripple-band term by the cove
    # occlusion changed the pixels not at all, so rather than propose a third source this
    # removes the WHOLE sky mix for one render: withsky = banded, no reflection at any angle.
    # Teal pool -> the reflection is the source. Still blue -> the body is, and the ladder or
    # the depth it reads is the thing to look at. Set back to 0 after the diagnostic.
    _skykill = 0.0
    try:
        _tp = os.path.join(HERE, "look_tunables.json")
        if os.path.isfile(_tp):
            _skykill = float(json.load(open(_tp)).get("water_sky_kill", 0.0))
    except Exception as _e:
        res["errors"].append("water_sky_kill unreadable: %s" % str(_e)[:80])
    res["water_sky_kill"] = _skykill
    if _skykill > 0.5:
        withsky = banded

    # =====================================================================================
    # 7b. OPEN-SEA PALETTE CELLS (blocker-plan F7)
    # =====================================================================================
    #
    # The reference's open sea is not one gradient: its water region carries a 16px-block
    # luma std of 15.0 (ideal-01) from broad cells and streaks at the 15-50 m scale --
    # lighter and darker fields, wind lanes, depth mottle. Ours measured 3.1 with 53% of the
    # aerial being water: the single largest term in the aerial's rule-9 deficit.
    #
    # Two incommensurate octaves (19 m and 47 m -- no common period inside the frame,
    # TRAPS D1) multiply the post-sky colour by 0.80..1.16. Gated by depth/10 so the cells
    # live on the open sea and the deep pool centre, not on the shelf ladder or the beach
    # shallows, whose colours are speced exactly by the depthocean rungs.
    cell_a = noise(m, 640, 700, "cells19",
                   scale=0.01 / 19.0, levels=3, output_min=0.78, output_max=1.19,
                   turbulence=False)
    cell_b = noise(m, 640, 860, "cells47",
                   scale=0.01 / 47.0, levels=2, output_min=0.85, output_max=1.12,
                   turbulence=False)
    cells = n(m, unreal.MaterialExpressionMultiply, 800, 780)
    wire(cell_a, "", cells, "A", "cells19->mul.A")
    wire(cell_b, "", cells, "B", "cells47->mul.B")
    celled = n(m, unreal.MaterialExpressionMultiply, 900, 900)
    wire(withsky, "", celled, "A", "withsky->celled.A")
    wire(cells, "", celled, "B", "cells->celled.B")
    cgd = n(m, unreal.MaterialExpressionDivide, 640, 1000)
    cgdc = const(m, 560, 1060, 10.0)
    wire(samp, "R", cgd, "A", "depth->cellgate.A")
    wire(cgdc, "", cgd, "B", "ten->cellgate.B")
    cgs = n(m, unreal.MaterialExpressionSaturate, 760, 1000)
    wire(cgd, "", cgs, "", "cellgate->sat")
    withsky_cells = n(m, unreal.MaterialExpressionLinearInterpolate, 1020, 940)
    wire(withsky, "", withsky_cells, "A", "withsky->cells.A")
    wire(celled, "", withsky_cells, "B", "celled->cells.B")
    wire(cgs, "", withsky_cells, "Alpha", "cellgate->cells.Alpha")
    withsky = withsky_cells
    # First bracket (0.88-1.10 x 0.91-1.06) delivered +1 te of the +4.4 needed; the
    # reference's own water blocks swing +/-20% of their luma, so the painterly amplitude IS
    # the reference-accurate one.
    res["sea_cells"] = {"octaves_m": [19.0, 47.0], "range": [0.66, 1.33],
                        "depth_gate_m": 10.0}

    # =====================================================================================
    # 8. SURF, gated on depth -- kept whole, two constants retuned
    # =====================================================================================
    #
    # foam = saturate(1 - depth/12)^2, multiplied by smoothstep(0, 1.1, depth).
    #
    # The gate is the whole point and is a paid-for lesson in this project: `1 - depth/width`
    # is 1 for EVERY width when depth is 0, so an ungated surf term paints every part of the
    # sheet that lies over dry land pure white. That produced a blown white ring round the
    # island that survived a dozen theories. Narrowing the band can never fix it, because at
    # zero depth the term does not depend on the width at all. Surf needs water.
    shore = n(m, unreal.MaterialExpressionDivide, -1860, 2400)
    # SIZED TO THE ACTUAL SHELF, not to an imagined shoreline.
    #
    # The band assumes the water reaches zero depth at the rock. It does not: the shelf fix set
    # the inner shelf to 3.5 m and `shelfMinCover` keeps the whole fringe at 0.8 m or deeper.
    # At 12 m the term reads 0.87 at the 0.8 m fringe, 0.50 at the 3.5 m shoreline and 0.007 at
    # the 11 m shelf edge -- a real gradient across the shelf the island actually has. Kept.
    shorec = const(m, -2000, 2460, 12.0)
    wire(samp, "R", shore, "A", "depth->shore.A")
    wire(shorec, "", shore, "B", "shorewidth->shore.B")

    inv = n(m, unreal.MaterialExpressionOneMinus, -1740, 2400)
    wire(shore, "", inv, "", "shore->oneminus")
    sinv = n(m, unreal.MaterialExpressionSaturate, -1620, 2400)
    wire(inv, "", sinv, "", "oneminus->sat")
    sq = n(m, unreal.MaterialExpressionMultiply, -1500, 2400)
    wire(sinv, "", sq, "A", "sat->sq.A")
    wire(sinv, "", sq, "B", "sat->sq.B")

    # The wet gate. Without this, surf paints dry land.
    wet = n(m, unreal.MaterialExpressionDivide, -1860, 2540)
    wetc = const(m, -2000, 2600, 0.42)
    wire(samp, "R", wet, "A", "depth->wet.A")
    wire(wetc, "", wet, "B", "wetscale->wet.B")
    swet = n(m, unreal.MaterialExpressionSaturate, -1740, 2540)
    wire(wet, "", swet, "", "wet->sat")

    foamdepth = n(m, unreal.MaterialExpressionMultiply, -1380, 2460)
    wire(sq, "", foamdepth, "A", "sq->foamdepth.A")
    wire(swet, "", foamdepth, "B", "wet->foamdepth.B")

    # BROKEN UP, not a ring.
    #
    # A surf band driven by depth alone is a perfectly even collar following the contour, which
    # is the single-frequency tell this project has already paid for twice on the limestone
    # bedding. Two scales again, because one scale is just a smaller ring.
    #
    # RETUNED: fn1's output floor drops 0.35 -> 0.10. water-pool.md is categorical that there
    # is "NO white foam collar anywhere in the pool -- the water is dead calm at the sand", and
    # a floor of 0.35 means the breakup can never reach zero, so the surf term always paints
    # SOMETHING along the pool beach. At 0.10 the wind-shadowed cove stretches go to nearly
    # nothing while the exposed shelf, where the noise runs high, is unchanged.
    fn1 = noise(m, -1620, 2600, "foam noise",
                scale=0.010, levels=3, output_min=0.10, output_max=1.25, turbulence=False)
    fn2 = noise(m, -1620, 2720, "foam noise2",
                scale=0.085, levels=2, output_min=0.70, output_max=1.30, turbulence=True)
    fnmul = n(m, unreal.MaterialExpressionMultiply, -1460, 2660)
    wire(fn1, "", fnmul, "A", "foamnoise1->mul.A")
    wire(fn2, "", fnmul, "B", "foamnoise2->mul.B")

    foamraw = n(m, unreal.MaterialExpressionMultiply, -1300, 2560)
    wire(foamdepth, "", foamraw, "A", "foamdepth->raw.A")
    wire(fnmul, "", foamraw, "B", "foamnoise->raw.B")
    foam = n(m, unreal.MaterialExpressionSaturate, -1180, 2460)
    wire(foamraw, "", foam, "", "foamraw->sat")

    # =====================================================================================
    # 9. THE PLANE IN THE WATER -- plume, shredded smudge, disturbed collar, red glint
    # =====================================================================================
    #
    # Ranked failure 5. The mooring wake existed and was a bright ring plus a bright disc,
    # which is the wrong phenomenon: water-pool.md feature 8 measures the plane's mark on the
    # water as (a) a soft DARK plume 1.5-2 plane-lengths long, 10-20% darker than the water
    # beside it, elongated down-sun, (b) horizontal dark slivers near the floats where the
    # ripples shred the mirror image, (c) a faint BRIGHTER collar immediately at the floats,
    # and (d) one razor-thin red glint at the hull contact line -- rgb(249,94,88) at (740,470)
    # i04 is the only red the water carries anywhere.
    #
    # So the existing ring and disc are retuned down to (c) -- the small disturbed collar --
    # and (a), (b), (d) are added.
    #
    # SUN DIRECTION, derived rather than eyeballed. look_tunables.json holds
    # sun_bearing_override 65 and sun_elevation_override 46, and build_level.py sets the
    # DirectionalLight to pitch = -elev, yaw = bearing + 90 (the +90 is the Unity->Unreal axis
    # mapping that was 90 degrees out for most of this project's life). So:
    #   yaw = 155, pitch = -46
    #   forward (the way light TRAVELS) = (cos(-46)cos155, cos(-46)sin155, sin(-46))
    #                                   = (0.69466*-0.90631, 0.69466*0.42262, -0.71934)
    #                                   = (-0.6296, 0.2936, -0.7193)
    #   sun direction (toward the sun)  = ( 0.6296, -0.2936,  0.7193)   |v| = 1.000
    #   down-sun horizontal, normalised = (-0.9063,  0.4226)  = (cos155, sin155)
    #   its perpendicular               = (-0.4226, -0.9063)
    # DERIVED from the tunables via sun_math (blocker-plan F1), no longer hardcoded -- the
    # constants this block used to carry stayed baked at bearing 65 / elev 46 through three
    # sun moves, which is the staleness sun_math.py exists to prevent. Two different suns on
    # purpose: the WAKE terms (plume, slivers, glint) are cove features and bake the cove
    # shot's sun; the GLITTER corridor exists for the aerial and bakes the aerial's. Both are
    # recorded in the result JSON so a future sun change can see what this material baked.
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import sun_math
    import sun_mpc
    _t = json.load(open(os.path.join(HERE, "look_tunables.json")))         if os.path.isfile(os.path.join(HERE, "look_tunables.json")) else {}
    _cove_sun = sun_math.shot_sun(_t, "ue01-cove-from-water")
    _air_sun = sun_math.shot_sun(_t, "ue02-island-from-sea")
    SUN_DIR = sun_math.sun_dir_ue(_air_sun["bearing"], _air_sun["elevation"])
    DOWNSUN2, PERP2 = sun_math.downsun_2d(_cove_sun["bearing"])
    res["baked_suns"] = {"wake(cove)": _cove_sun, "glitter(aerial)": _air_sun,
                         "sun_dir_glitter": [round(v, 4) for v in SUN_DIR],
                         "downsun_wake": [round(v, 4) for v in DOWNSUN2]}

    # Mooring position comes from the SAME config maths as place_seaplane.py (pool radius
    # minus mooring distance along the beach bearing), converted with bridge_axes:
    # unity (13.9, 38.2) -> UE (1390, -3820) uu.
    MOOR_UU = (1390.0, -3820.0)

    wpw = n(m, unreal.MaterialExpressionWorldPosition, -2600, 2900)
    wxy = n(m, unreal.MaterialExpressionComponentMask, -2440, 2900)
    for prop, val in (("r", True), ("g", True), ("b", False), ("a", False)):
        try:
            wxy.set_editor_property(prop, val)
        except Exception as e:
            res["errors"].append("wakemask %s: %s" % (prop, str(e)[:70]))
    wire(wpw, "", wxy, "", "wp->wakemask")
    moor = n(m, unreal.MaterialExpressionConstant2Vector, -2440, 3000)
    moor.set_editor_property("r", MOOR_UU[0])
    moor.set_editor_property("g", MOOR_UU[1])
    wdist = n(m, unreal.MaterialExpressionDistance, -2300, 2930)
    wire(wxy, "", wdist, "A", "wakexy->dist.A")
    wire(moor, "", wdist, "B", "moor->dist.B")
    wdm = n(m, unreal.MaterialExpressionDivide, -2180, 2930)
    wdc = const(m, -2300, 3040, 100.0)
    wire(wdist, "", wdm, "A", "dist->m.A")
    wire(wdc, "", wdm, "B", "cm->m.B")

    # (c) DISTURBED COLLAR. Was a 6.5 m ring at 0.45 plus a 4.5 m disc at 0.40 -- a foam
    # bullseye 13 m across on a 12 m aeroplane. The reference collar is "faint" and hugs the
    # floats: #247675 against a #005568 surround, a lift of ~20 luma over maybe 2-3 m. Ring
    # pulled to 2.8 m radius / 0.9 m width / 0.10 amplitude, disc to 0.12.
    rc = const(m, -2180, 3040, 2.8)
    rsub = n(m, unreal.MaterialExpressionSubtract, -2060, 2950)
    wire(wdm, "", rsub, "A", "dm->rsub.A")
    wire(rc, "", rsub, "B", "ringr->rsub.B")
    rabs = n(m, unreal.MaterialExpressionAbs, -1960, 2950)
    wire(rsub, "", rabs, "", "rsub->abs")
    rdiv = n(m, unreal.MaterialExpressionDivide, -1860, 2950)
    rw = const(m, -1960, 3050, 0.9)
    wire(rabs, "", rdiv, "A", "rabs->rdiv.A")
    wire(rw, "", rdiv, "B", "ringw->rdiv.B")
    rinv = n(m, unreal.MaterialExpressionOneMinus, -1760, 2950)
    wire(rdiv, "", rinv, "", "rdiv->inv")
    rsat = n(m, unreal.MaterialExpressionSaturate, -1660, 2950)
    wire(rinv, "", rsat, "", "rinv->sat")
    rsq = n(m, unreal.MaterialExpressionMultiply, -1560, 2950)
    wire(rsat, "", rsq, "A", "rsat->sq.A")
    wire(rsat, "", rsq, "B", "rsat->sq.B")
    rsc = n(m, unreal.MaterialExpressionMultiply, -1460, 2950)
    rscc = const(m, -1560, 3050, 0.10)
    wire(rsq, "", rsc, "A", "rsq->rsc.A")
    wire(rscc, "", rsc, "B", "ringamp->rsc.B")

    dcv = n(m, unreal.MaterialExpressionDivide, -2060, 3140)
    dcc = const(m, -2180, 3200, 3.2)
    wire(wdm, "", dcv, "A", "dm->disc.A")
    wire(dcc, "", dcv, "B", "discr->disc.B")
    dinv = n(m, unreal.MaterialExpressionOneMinus, -1960, 3140)
    wire(dcv, "", dinv, "", "disc->inv")
    dsat = n(m, unreal.MaterialExpressionSaturate, -1860, 3140)
    wire(dinv, "", dsat, "", "dinv->sat")
    dsc = n(m, unreal.MaterialExpressionMultiply, -1760, 3140)
    dscc = const(m, -1860, 3200, 0.12)
    wire(dsat, "", dsc, "A", "dsat->dsc.A")
    wire(dscc, "", dsc, "B", "discamp->dsc.B")

    wsum = n(m, unreal.MaterialExpressionAdd, -1340, 3050)
    wire(rsc, "", wsum, "A", "ring->wsum.A")
    wire(dsc, "", wsum, "B", "disc->wsum.B")
    foamw = n(m, unreal.MaterialExpressionAdd, -1180, 2900)
    wire(foam, "", foamw, "A", "foam->foamw.A")
    wire(wsum, "", foamw, "B", "wake->foamw.B")
    foamws = n(m, unreal.MaterialExpressionSaturate, -1060, 2900)
    wire(foamw, "", foamws, "", "foamw->sat")
    foam = foamws

    # 1.35/1.40/1.42 -> 1.00/1.04/1.06. The foam is ADDED to the water colour and at >1.0 it
    # was driving pixels past the clip ceiling: the cove measures 0.522% of the frame with all
    # three channels >= 250 against a 0.2% gate, and ideal-02 itself clips only 0.005%. The
    # light-grade spec does permit foam and sparkle to be the frame's only clipping content --
    # but "some" is 0.005%, not half a percent. Dropping the term to ~1.0 keeps the foam white
    # without letting it add on top of an already-bright waterline.
    # 1.00 TRIED AND REVERTED: dimming the foam to stop it clipping cost more than it bought.
    # The clip gate did NOT clear (still 0.5% against 0.2%) while the cove's frame and water
    # texture both fell below their gates (7.62/7.8 and 6.51/7.0) -- the foam is carrying real
    # block texture at the waterline, so dimming it removes texture without removing the clip.
    # The clip is therefore NOT the foam's brightness; look at its coverage or the wet-sand
    # band under it instead.
    foamcol = col3(m, -1180, 2760, 1.35, 1.40, 1.42)
    foamrgb = n(m, unreal.MaterialExpressionMultiply, -900, 2800)
    wire(foamcol, "", foamrgb, "A", "foamcol->foamrgb.A")
    wire(foam, "", foamrgb, "B", "foam->foamrgb.B")

    # (a) PLUME. An ellipse in a frame aligned with the sun azimuth, stretched 2.2:1 and
    # shifted 6 m down-sun, so it runs ~24 m along the light and ~11 m across -- "1.5-2
    # plane-lengths (~18-25 m), elongated down-sun". Squared distance is compared against a
    # squared radius rather than taking a square root: the falloff is quadratic, which is the
    # soft feather the reference shows, and it saves a node type this graph has not proven.
    wxym = n(m, unreal.MaterialExpressionDivide, -2300, 3300)
    wxymc = const(m, -2440, 3360, 100.0)
    wire(wxy, "", wxym, "A", "wakexy->m.A")
    wire(wxymc, "", wxym, "B", "cm->m.B")
    moorm = n(m, unreal.MaterialExpressionConstant2Vector, -2300, 3400)
    moorm.set_editor_property("r", MOOR_UU[0] / 100.0)
    moorm.set_editor_property("g", MOOR_UU[1] / 100.0)
    poff = n(m, unreal.MaterialExpressionSubtract, -2160, 3320)
    wire(wxym, "", poff, "A", "wxym->poff.A")
    wire(moorm, "", poff, "B", "moorm->poff.B")

    ds2 = n(m, unreal.MaterialExpressionConstant2Vector, -2160, 3440)
    ds2.set_editor_property("r", DOWNSUN2[0])
    ds2.set_editor_property("g", DOWNSUN2[1])
    pp2 = n(m, unreal.MaterialExpressionConstant2Vector, -2160, 3510)
    pp2.set_editor_property("r", PERP2[0])
    pp2.set_editor_property("g", PERP2[1])
    pu = n(m, unreal.MaterialExpressionDotProduct, -2020, 3320)
    wire(poff, "", pu, "A", "poff->u.A")
    wire(ds2, "", pu, "B", "downsun->u.B")
    pv = n(m, unreal.MaterialExpressionDotProduct, -2020, 3440)
    wire(poff, "", pv, "A", "poff->v.A")
    wire(pp2, "", pv, "B", "perp->v.B")

    pus = n(m, unreal.MaterialExpressionSubtract, -1900, 3320)
    pusc = const(m, -2020, 3380, 6.0)            # plume centre sits 6 m down-sun of the hull
    wire(pu, "", pus, "A", "u->shift.A")
    wire(pusc, "", pus, "B", "shift->shift.B")
    pud = n(m, unreal.MaterialExpressionDivide, -1790, 3320)
    pudc = const(m, -1900, 3380, 2.2)            # 2.2:1 elongation along the light
    wire(pus, "", pud, "A", "ushift->stretch.A")
    wire(pudc, "", pud, "B", "stretch->stretch.B")
    pu2 = n(m, unreal.MaterialExpressionMultiply, -1680, 3320)
    wire(pud, "", pu2, "A", "us->sq.A")
    wire(pud, "", pu2, "B", "us->sq.B")
    pv2 = n(m, unreal.MaterialExpressionMultiply, -1680, 3440)
    wire(pv, "", pv2, "A", "v->sq.A")
    wire(pv, "", pv2, "B", "v->sq.B")
    pq = n(m, unreal.MaterialExpressionAdd, -1560, 3380)
    wire(pu2, "", pq, "A", "us2->q.A")
    wire(pv2, "", pq, "B", "v2->q.B")
    pqd = n(m, unreal.MaterialExpressionDivide, -1440, 3380)
    pqdc = const(m, -1560, 3440, 121.0)          # 11 m radius, squared
    wire(pq, "", pqd, "A", "q->norm.A")
    wire(pqdc, "", pqd, "B", "r2->norm.B")
    pqi = n(m, unreal.MaterialExpressionOneMinus, -1330, 3380)
    wire(pqd, "", pqi, "", "qnorm->inv")
    plume = n(m, unreal.MaterialExpressionSaturate, -1220, 3380)
    wire(pqi, "", plume, "", "plume->sat")

    # (b) SMUDGE. The plume is multiplied by the band field so its darkening breaks into the
    # horizontal slivers the reference shows near the floats -- "the mirror image shredded by
    # ripples". 0.55 + 0.9*band01 runs 0.55 in troughs to 1.45 on crests, so the plume never
    # vanishes but is plainly chopped.
    shrm = n(m, unreal.MaterialExpressionMultiply, -1220, 3500)
    shrc = const(m, -1330, 3560, 0.9)
    wire(band01, "", shrm, "A", "band01->shred.A")
    wire(shrc, "", shrm, "B", "shredamp->shred.B")
    shr = n(m, unreal.MaterialExpressionAdd, -1100, 3500)
    shrb = const(m, -1220, 3560, 0.55)
    wire(shrm, "", shr, "A", "shredm->shred.A")
    wire(shrb, "", shr, "B", "shredbase->shred.B")
    plumesh = n(m, unreal.MaterialExpressionMultiply, -980, 3400)
    wire(plume, "", plumesh, "A", "plume->shred.A")
    wire(shr, "", plumesh, "B", "shred->shred.B")

    # 0.17 of full plume, so the darkest plume pixel is 17% below the water beside it --
    # inside the reference's measured 10-20%.
    pdark = n(m, unreal.MaterialExpressionMultiply, -860, 3400)
    pdarkc = const(m, -980, 3460, 0.17)
    wire(plumesh, "", pdark, "A", "plumesh->dark.A")
    wire(pdarkc, "", pdark, "B", "darkamp->dark.B")
    pmul = n(m, unreal.MaterialExpressionOneMinus, -740, 3400)
    wire(pdark, "", pmul, "", "dark->mul")
    withplume = n(m, unreal.MaterialExpressionMultiply, 540, 1000)
    wire(withsky, "", withplume, "A", "withsky->plume.A")
    wire(pmul, "", withplume, "B", "plumemul->plume.B")

    # (d) RED GLINT. "The only red the water carries is a razor-thin glint right at the hull
    # contact line: rgb(249,94,88) at (740,470) in ideal-04." So: a 0.35 m ring at the hull
    # waterline radius, gated to the down-sun semicircle, at (0.9,0.15,0.10)*0.5. It is added
    # to base colour rather than emissive because it is a bounce off a lit hull.
    #   #f95e58 linear check, for the ratio rather than the level:
    #   R 249/255=0.976471 -> (1.031471/1.055)^2.4 = 0.977698^2.4 = 0.9473
    #   G  94/255=0.368627 -> (0.423627/1.055)^2.4 = 0.401542^2.4 = 0.1119
    #   B  88/255=0.345098 -> (0.400098/1.055)^2.4 = 0.379240^2.4 = 0.0975
    #   -> (0.947, 0.112, 0.098); the constant below is that hue at roughly half strength,
    #      which is what a 0.15 m line contributes once it is antialiased across a pixel.
    gsub = n(m, unreal.MaterialExpressionSubtract, -2060, 3700)
    gsubc = const(m, -2180, 3760, 2.6)
    wire(wdm, "", gsub, "A", "dm->glintring.A")
    wire(gsubc, "", gsub, "B", "hullr->glintring.B")
    gabs = n(m, unreal.MaterialExpressionAbs, -1940, 3700)
    wire(gsub, "", gabs, "", "glintring->abs")
    gdiv = n(m, unreal.MaterialExpressionDivide, -1820, 3700)
    gdivc = const(m, -1940, 3760, 0.35)
    wire(gabs, "", gdiv, "A", "gabs->gdiv.A")
    wire(gdivc, "", gdiv, "B", "glintw->gdiv.B")
    ginv = n(m, unreal.MaterialExpressionOneMinus, -1700, 3700)
    wire(gdiv, "", ginv, "", "gdiv->inv")
    gsat = n(m, unreal.MaterialExpressionSaturate, -1580, 3700)
    wire(ginv, "", gsat, "", "ginv->sat")
    # down-sun semicircle: u is metres along the light, so saturate(u/2) is 0 up-sun and 1
    # two metres past the hull.
    ghd = n(m, unreal.MaterialExpressionDivide, -1580, 3800)
    ghdc = const(m, -1700, 3860, 2.0)
    wire(pu, "", ghd, "A", "u->halfplane.A")
    wire(ghdc, "", ghd, "B", "two->halfplane.B")
    ghs = n(m, unreal.MaterialExpressionSaturate, -1460, 3800)
    wire(ghd, "", ghs, "", "halfplane->sat")
    gamt = n(m, unreal.MaterialExpressionMultiply, -1340, 3740)
    wire(gsat, "", gamt, "A", "glintring->amt.A")
    wire(ghs, "", gamt, "B", "halfplane->amt.B")
    gcol = col3(m, -1460, 3880, 0.47, 0.056, 0.049)
    grgb = n(m, unreal.MaterialExpressionMultiply, -1200, 3800)
    wire(gcol, "", grgb, "A", "gcol->grgb.A")
    wire(gamt, "", grgb, "B", "gamt->grgb.B")

    # =====================================================================================
    # 10. SUN SPARKLE -- analytic sun-disc reflection, gated to band crests, clipped white
    # =====================================================================================
    #
    # Ranked failure 4: "clipped-white point sparkles clustered down-sun on band junctions,
    # ours has none". Measured: zero pixels above luma 600 anywhere in our water; the reference
    # has 116 blobs above luma 690 in the i02 foreground alone, median 2 px, "fully clipped
    # white, no tint", clustered hard on the down-sun side and sitting ON bands, never in
    # troughs.
    #
    # There is no SSR and no reflection capture to do this, so it is authored analytically:
    #   glint  = saturate(dot(ReflectionVectorWS, sunDir)) ^ 900
    # which is 1 only where the surface happens to mirror the sun into the camera. The exponent
    # is the sun-disc width: 900 gives a lobe about 2.7 degrees across, a little wider than the
    # sun's 0.5 degrees, because the sheet's normal perturbation is coarser than real water and
    # too tight a lobe simply never fires on any pixel. ReflectionVectorWS already carries the
    # ripple normal map, so the lobe is broken into points by the surface rather than by noise.
    #
    # Then three gates, each one measured off the reference:
    #   * a 0.45 m noise thresholded at 0.93 -- point sources, "median 2 px, effectively point
    #     sources", not a continuous sheen;
    #   * band01 above 0.62 -- "they sit on the bright bands, never in troughs";
    #   * saturate(depth/4) -- "the teal shallows carry almost none".
    # Output is x3.4 into EMISSIVE so it clips white through the grade. The light-grade spec
    # permits sparkle and foam to be the only clipping content in the frame.
    # SUN VECTOR FROM THE MPC, not a bake (blocker-plan F8, pulled forward).
    #
    # This lobe is 2.7 degrees wide and fires only where the surface mirrors the sun into the
    # camera, so it must know THIS SHOT's sun. Three shots now carry two suns; a baked vector
    # can only be right in one of them, and measurably was: rule 4 read 0.04% in the cove and
    # 0.02% in ue03 because both were aimed at the aerial's sun. render_shots.py writes the
    # collection per shot from the same sun_math the light uses. The baked constant stays as
    # the fallback and the path taken is recorded -- a missing MPC and a sun that never fires
    # look identical in the pixels otherwise.
    sund = None
    _mpc = sun_mpc.ensure(res)
    if _mpc is not None:
        sund = n(m, unreal.MaterialExpressionCollectionParameter, -1200, 2200)
        try:
            sund.set_editor_property("collection", _mpc)
            sund.set_editor_property("parameter_name", sun_mpc.P_SUNDIR)
            res["sparkle_sun_source"] = "MPC:" + sun_mpc.P_SUNDIR
        except Exception as _e:
            res["errors"].append("sparkle MPC param: %s" % str(_e)[:120])
            sund = None
    if sund is None:
        sund = col3(m, -1200, 2200, SUN_DIR[0], SUN_DIR[1], SUN_DIR[2])
        res["sparkle_sun_source"] = "BAKED FALLBACK (per-shot sparkle will be wrong)"
    gdot = n(m, unreal.MaterialExpressionDotProduct, -1060, 2260)
    wire(refl, "", gdot, "A", "refl->gdot.A")
    wire(sund, "", gdot, "B", "sundir->gdot.B")
    gdsat = n(m, unreal.MaterialExpressionSaturate, -940, 2260)
    wire(gdot, "", gdsat, "", "gdot->sat")
    # Power, with the exponent set BOTH ways. `const_exponent` is the node's own default and
    # is what the shader uses when nothing is plugged into Exponent; the constant is wired as
    # well so the graph reads honestly in the editor. Setting the default matters: if the
    # named input does not bind on this engine build, an unset Power falls back to exponent 1
    # and the glint lobe becomes a plain dot product -- which would not fail, it would paint
    # a huge soft sheen over half the sea and look like a lighting bug. Input names are tried
    # in order and RECORDED, because a connection that silently does not take is this
    # project's most expensive recurring bug.
    gpow = n(m, unreal.MaterialExpressionPower, -820, 2260)
    try:
        gpow.set_editor_property("const_exponent", 900.0)
        res["glint_exponent_default"] = 900.0
    except Exception as e:
        res["errors"].append("glint const_exponent: %s" % str(e)[:100])
    gpowc = const(m, -940, 2330, 900.0)
    def wire_first(a, ao, b, names, tag):
        """Try each input name in turn; keep only the outcome that matters."""
        for i, nm in enumerate(names):
            if wire(a, ao, b, nm, tag):
                if i:
                    res.setdefault("input_name_fallbacks", []).append("%s via %r" % (tag, nm))
                return True
            res["conns"].pop(tag, None)
        res["conns"][tag] = False
        return False

    wire_first(gdsat, "", gpow, ("Base", ""), "gdsat->pow.Base")
    wire_first(gpowc, "", gpow, ("Exp", "Exponent"), "exp900->pow.Exp")

    spn = noise(m, -1200, 2400, "sparkle",
                scale=0.0222,                    # 0.01/0.45 m -> 0.45 m cells, point sources
                levels=1, output_min=0.0, output_max=1.0, turbulence=True)
    spt = n(m, unreal.MaterialExpressionSubtract, -1060, 2400)
    sptc = const(m, -1200, 2470, 0.93)
    wire(spn, "", spt, "A", "sparklenoise->thr.A")
    wire(sptc, "", spt, "B", "thr->thr.B")
    sptg = n(m, unreal.MaterialExpressionMultiply, -940, 2400)
    sptgc = const(m, -1060, 2470, 14.0)          # 1/(1-0.93) -> a hard 1 px edge, "hard little stars"
    wire(spt, "", sptg, "A", "thr->gain.A")
    wire(sptgc, "", sptg, "B", "sparklegain->gain.B")
    spts = n(m, unreal.MaterialExpressionSaturate, -820, 2400)
    wire(sptg, "", spts, "", "sparklethr->sat")

    spc = n(m, unreal.MaterialExpressionSubtract, -820, 2520)
    spcc = const(m, -940, 2580, 0.62)
    wire(band01, "", spc, "A", "band01->crest.A")
    wire(spcc, "", spc, "B", "crestthr->crest.B")
    spcg = n(m, unreal.MaterialExpressionMultiply, -700, 2520)
    spcgc = const(m, -820, 2580, 4.0)
    wire(spc, "", spcg, "A", "crest->gain.A")
    wire(spcgc, "", spcg, "B", "crestgain->gain.B")
    spcs = n(m, unreal.MaterialExpressionSaturate, -580, 2520)
    wire(spcg, "", spcs, "", "crest->sat")

    spd = n(m, unreal.MaterialExpressionDivide, -820, 2640)
    spdc = const(m, -940, 2700, 4.0)
    wire(samp, "R", spd, "A", "depth->sparkledepth.A")
    wire(spdc, "", spd, "B", "four->sparkledepth.B")
    spds = n(m, unreal.MaterialExpressionSaturate, -700, 2640)
    wire(spd, "", spds, "", "sparkledepth->sat")

    sp1 = n(m, unreal.MaterialExpressionMultiply, -580, 2320)
    wire(gpow, "", sp1, "A", "glint->sp1.A")
    wire(spts, "", sp1, "B", "sparklemask->sp1.B")
    sp2 = n(m, unreal.MaterialExpressionMultiply, -460, 2380)
    wire(sp1, "", sp2, "A", "sp1->sp2.A")
    wire(spcs, "", sp2, "B", "crest->sp2.B")
    sp3 = n(m, unreal.MaterialExpressionMultiply, -340, 2440)
    wire(sp2, "", sp3, "A", "sp2->sp3.A")
    wire(spds, "", sp3, "B", "depthgate->sp3.B")
    spcol = col3(m, -460, 2560, 3.4, 3.4, 3.4)
    sprgb = n(m, unreal.MaterialExpressionMultiply, -220, 2480)
    wire(spcol, "", sprgb, "A", "sparklecol->rgb.A")
    wire(sp3, "", sprgb, "B", "sparkleamt->rgb.B")
    # NULL-TEST SWITCH (look_tunables sparkle_force). Two theories about why rule 4 reads
    # 0.02-0.04% have now failed -- the sun vector was baked wrong (fixed, no change) and the
    # grade was clipping (tested, no change) -- so per the project's anti-stuck rule this
    # removes the subsystem instead of proposing a third cause. sparkle_force > 0 bypasses
    # ALL THREE gates (noise threshold, band crest, depth) and emits a flat value: if the
    # water does not go white, the emissive never reaches the pixels and the gates are
    # innocent. Set back to 0 immediately after the diagnostic render.
    _force = 0.0
    try:
        _tp = os.path.join(HERE, "look_tunables.json")
        if os.path.isfile(_tp):
            _force = float(json.load(open(_tp)).get("sparkle_force", 0.0))
    except Exception as _e:
        res["errors"].append("sparkle_force unreadable: %s" % str(_e)[:80])
    res["sparkle_force"] = _force
    if _force > 1e-6:
        sprgb = col3(m, -220, 2480, _force, _force, _force)
    res["emissive"] = bool(mel.connect_material_property(
        sprgb, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR))

    # =====================================================================================
    # 11. CAUSTIC BAND -- kept, rescaled and recoloured green
    # =====================================================================================
    #
    # The pool's liveliest feature was an artefact: foliage shadow-map aliasing dappled the
    # water, and removing it collapsed the frame (contrast 6.7:1 -> 2.2:1, colour -12) because
    # nothing real replaced it. This is the replacement, and it stays. Foliage shadows are now
    # OFF (place_foliage.py); the dapple that remains is authored and stable.
    #
    # RETUNED three ways, all from water-shallow.md feature 2 and water-pool.md feature 5:
    #   * scale 0.008 -> 0.0182, i.e. 1.25 m cells -> 0.55 m, the measured "cells 0.3-0.7 m";
    #   * colour (0.22,0.46,0.44) pale cyan -> (0.34,0.60,0.42) green-white. The reference web
    #     strand over sand is #61b289 rgb(97,178,137) and the peaks are #d0fdd7 rgb(208,253,215)
    #     -- both G-dominant. A cyan caustic was actively working against ranked failure 1;
    #   * the outer gate 7 m -> 5 m, because the net "dissolved by ~6 m" and is "effectively
    #     gone past ~4-5 m", and the amount is additionally weighted by a bottom-brightness
    #     proxy saturate(1 - depth/6) so it is strongest over shallow sand. That weighting is
    #     also what keeps the caustic from lifting deep water past the reference's foreground
    #     p95 of luma 83.
    cau = noise(m, -1860, 3980, "caustic",
                scale=0.0182, levels=2, output_min=0.0, output_max=1.0, turbulence=True)
    cthr = n(m, unreal.MaterialExpressionSubtract, -1720, 3980)
    cthc = const(m, -1860, 4050, 0.58)
    wire(cau, "", cthr, "A", "caustic->thr.A")
    wire(cthc, "", cthr, "B", "cthr->thr.B")
    cgain = n(m, unreal.MaterialExpressionMultiply, -1600, 3980)
    cgc = const(m, -1720, 4050, 2.6)
    wire(cthr, "", cgain, "A", "thr->gain.A")
    wire(cgc, "", cgain, "B", "cg->gain.B")
    csat = n(m, unreal.MaterialExpressionSaturate, -1480, 3980)
    wire(cgain, "", csat, "", "cgain->sat")

    cin = n(m, unreal.MaterialExpressionDivide, -1860, 4130)
    cinc = const(m, -2000, 4190, 0.5)
    wire(samp, "R", cin, "A", "depth->cin.A")
    wire(cinc, "", cin, "B", "half->cin.B")
    cins = n(m, unreal.MaterialExpressionSaturate, -1720, 4130)
    wire(cin, "", cins, "", "cin->sat")
    cout = n(m, unreal.MaterialExpressionDivide, -1860, 4250)
    coutc = const(m, -2000, 4310, 5.0)
    wire(samp, "R", cout, "A", "depth->cout.A")
    wire(coutc, "", cout, "B", "five->cout.B")
    couts = n(m, unreal.MaterialExpressionSaturate, -1720, 4250)
    wire(cout, "", couts, "", "cout->sat")
    cinv = n(m, unreal.MaterialExpressionOneMinus, -1600, 4250)
    wire(couts, "", cinv, "", "cout->inv")
    cband = n(m, unreal.MaterialExpressionMultiply, -1480, 4190)
    wire(cins, "", cband, "A", "cin->band.A")
    wire(cinv, "", cband, "B", "cinv->band.B")

    cbb = n(m, unreal.MaterialExpressionDivide, -1860, 4370)
    cbbc = const(m, -2000, 4430, 6.0)
    wire(samp, "R", cbb, "A", "depth->bottombright.A")
    wire(cbbc, "", cbb, "B", "six->bottombright.B")
    cbbs = n(m, unreal.MaterialExpressionSaturate, -1720, 4370)
    wire(cbb, "", cbbs, "", "bottombright->sat")
    cbbi = n(m, unreal.MaterialExpressionOneMinus, -1600, 4370)
    wire(cbbs, "", cbbi, "", "bottombright->inv")

    camt = n(m, unreal.MaterialExpressionMultiply, -1340, 4080)
    wire(csat, "", camt, "A", "caustic->amt.A")
    wire(cband, "", camt, "B", "band->amt.B")
    camt2 = n(m, unreal.MaterialExpressionMultiply, -1220, 4150)
    wire(camt, "", camt2, "A", "camt->amt2.A")
    wire(cbbi, "", camt2, "B", "bottombright->amt2.B")
    ccol = col3(m, -1340, 4300, 0.34, 0.60, 0.42)
    crgb = n(m, unreal.MaterialExpressionMultiply, -1080, 4200)
    wire(ccol, "", crgb, "A", "ccol->crgb.A")
    wire(camt2, "", crgb, "B", "camt->crgb.B")

    # =====================================================================================
    # 12. COMPOSITE
    # =====================================================================================
    withcaustic = n(m, unreal.MaterialExpressionAdd, 660, 1100)
    wire(withplume, "", withcaustic, "A", "waterplume->withcaustic.A")
    wire(crgb, "", withcaustic, "B", "caustic->withcaustic.B")

    withglint = n(m, unreal.MaterialExpressionAdd, 780, 1200)
    wire(withcaustic, "", withglint, "A", "watercaustic->withglint.A")
    wire(grgb, "", withglint, "B", "redglint->withglint.B")

    withfoam = n(m, unreal.MaterialExpressionAdd, 900, 1300)
    wire(withglint, "", withfoam, "A", "waterglint->withfoam.A")
    wire(foamrgb, "", withfoam, "B", "foamrgb->withfoam.B")
    # DEPTH DEBUG (look_tunables water_depth_debug = metres per full white). Every link on the
    # colour path has been eliminated individually -- the EXR holds 6.00 m at the pool, the
    # warps are +/-2.3 m, the ladder's arithmetic at 6 m is G/B 1.35 green, the band term is
    # gated to zero inside the cove and verified upstream of its consumer, and a null test
    # removed the sky mix entirely -- yet the pool renders G/B 0.59. The one quantity never
    # SEEN is what the shader actually samples. This writes it to the pixels: emissive =
    # depth / N as greyscale, so a 6 m pool under N=20 must read ~0.30 (sRGB ~150) and an
    # open-ocean fetch would read white. Set back to 0 after the diagnostic render.
    _ddbg = 0.0
    try:
        _tp = os.path.join(HERE, "look_tunables.json")
        if os.path.isfile(_tp):
            _ddbg = float(json.load(open(_tp)).get("water_depth_debug", 0.0))
    except Exception as _e:
        res["errors"].append("water_depth_debug unreadable: %s" % str(_e)[:80])
    res["water_depth_debug"] = _ddbg
    if _ddbg > 1e-6:
        ddiv = n(m, unreal.MaterialExpressionDivide, 700, 1700)
        wire(samp, "R", ddiv, "A", "depth->debug.A")
        wire(const(m, 580, 1760, _ddbg), "", ddiv, "B", "scale->debug.B")
        dsat = n(m, unreal.MaterialExpressionSaturate, 820, 1700)
        wire(ddiv, "", dsat, "", "debugdiv->sat")
        mel.connect_material_property(dsat, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        res["basecolor"] = bool(mel.connect_material_property(
            dsat, "", unreal.MaterialProperty.MP_BASE_COLOR))
    else:
        res["basecolor"] = bool(mel.connect_material_property(
            withfoam, "", unreal.MaterialProperty.MP_BASE_COLOR))

    # Surf is opaque where it is strongest, so the band reads as foam rather than as tint.
    opfoam = n(m, unreal.MaterialExpressionAdd, 900, 1500)
    wire(op, "", opfoam, "A", "op->opfoam.A")
    wire(foam, "", opfoam, "B", "foam->opfoam.B")
    opsat = n(m, unreal.MaterialExpressionSaturate, 1020, 1500)
    wire(opfoam, "", opsat, "", "opfoam->sat")
    res["opacity"] = bool(mel.connect_material_property(
        opsat, "", unreal.MaterialProperty.MP_OPACITY))

    # =====================================================================================
    # 13. NORMAL -- the authored ripple map, if it exists
    # =====================================================================================
    #
    # Two world scales blended, which is what gives the analytic glint above something to
    # break against. FAIL SOFT: skipped entirely when the texture is not on disk, and the
    # result file says so.
    #
    # RISK, stated so it is a one-line revert: the water sheet's faces point DOWN (see
    # two_sided at the top), so its tangent basis may be flipped and the perturbation may
    # tilt the wrong way. That would mirror the glitter corridor rather than remove it, and
    # the band COLOUR above does not depend on this at all -- it reads the texture channel
    # directly. If the corridor lands on the wrong side of the frame, unwire this.
    if riptex is not None:
        nrm = n(m, unreal.MaterialExpressionLinearInterpolate, 660, 300)
        nrmc = const(m, 540, 360, 0.42)
        wire(rsA, "", nrm, "A", "ripfine->normal.A")
        wire(rsB, "", nrm, "B", "ripswell->normal.B")
        wire(nrmc, "", nrm, "Alpha", "normalmix->normal.Alpha")
        res["normal"] = bool(mel.connect_material_property(
            nrm, "", unreal.MaterialProperty.MP_NORMAL))
    else:
        res["normal"] = "skipped: T_Water_Ripple_N not present"

    # =====================================================================================
    # 14. ROUGHNESS -- two noise octaves, plus the band field
    # =====================================================================================
    #
    # The sheet is geometrically flat and was a uniform 0.06 roughness -- a mirror. A mirror
    # this size shows exactly one specular highlight, and if the sun does not happen to reflect
    # into the camera you get no glitter anywhere, which is what the renders showed.
    #
    # Perturbing ROUGHNESS instead of the normal breaks that single highlight into a field of
    # patches at different glossiness. TWO octaves at deliberately different scales, because
    # one frequency is the most reliable tell that something was generated.
    #
    # The `swell` range 0.155..0.265 is a paid-for result and is NOT touched: at 0.012..0.091
    # the open sea rendered rgb(0, 1.6, 22.8), essentially black, because a near-mirror is
    # bright only where it happens to reflect something bright. Rougher is brighter, which is
    # the signature of a surface lit by reflection, and with no SSR and no captures the sky is
    # nearly all there is to reflect and it must be spread to be seen.
    #
    # RETUNED: `chop` narrows from +/-0.014 to +/-0.009. water-deep.md delta 4 measures our
    # cove marbled with pale GREY blotches (#7e827e, #707777, luma ~125) against a reference
    # whose foreground p95 is luma 83 -- the chop octave is what punches those grey highlight
    # patches, and it is at 0.18 m so it cannot be reading as waves at any camera distance.
    # Halving its swing keeps the surface alive without the plastic marbling.
    swell = noise(m, -1860, 1900, "swell",
                  scale=0.0022, levels=4, output_min=0.155, output_max=0.265, turbulence=False)
    chop = noise(m, -1860, 2040, "chop",
                 scale=0.055, levels=3, output_min=-0.009, output_max=0.009, turbulence=False)

    rsum = n(m, unreal.MaterialExpressionAdd, -1700, 1960)
    wire(swell, "", rsum, "A", "swell->rsum.A")
    wire(chop, "", rsum, "B", "chop->rsum.B")

    # Band crests are the sky-facing faces, so they are the GLOSSIER ones -- that is the
    # mechanism behind "band = trough shifted +25-40 luma and -30-50% saturation": a smoother
    # facet gathers the pale horizon sky more tightly. -0.05 * (band01 - 0.5) puts crests
    # 0.025 below the local base and troughs 0.025 above, which is a gentle gloss wander
    # rather than the torn-paper swing of 0.055..0.170 that this file already rejected once.
    rbnd = n(m, unreal.MaterialExpressionSubtract, -1700, 2100)
    rbndc = const(m, -1820, 2160, 0.5)
    wire(band01, "", rbnd, "A", "band01->rough.A")
    wire(rbndc, "", rbnd, "B", "half->rough.B")
    rbndm = n(m, unreal.MaterialExpressionMultiply, -1580, 2100)
    rbndmc = const(m, -1700, 2160, -0.05)
    wire(rbnd, "", rbndm, "A", "roughband->amp.A")
    wire(rbndmc, "", rbndm, "B", "roughbandamp->amp.B")
    rsum2 = n(m, unreal.MaterialExpressionAdd, -1460, 2000)
    wire(rsum, "", rsum2, "A", "rsum->rsum2.A")
    wire(rbndm, "", rsum2, "B", "roughband->rsum2.B")

    # Surf is spray, not glass: force the foam band rough so it does not mirror the sky.
    rfoam = n(m, unreal.MaterialExpressionLinearInterpolate, -1340, 2000)
    rhi = const(m, -1460, 2100, 0.34)
    wire(rsum2, "", rfoam, "A", "rsum2->rfoam.A")
    wire(rhi, "", rfoam, "B", "foamrough->rfoam.B")
    wire(foam, "", rfoam, "Alpha", "foam->rfoam.Alpha")

    rough = n(m, unreal.MaterialExpressionClamp, -1180, 2000)
    rlo = const(m, -1340, 2100, 0.030)
    rmx = const(m, -1340, 2160, 0.55)
    wire(rfoam, "", rough, "", "rfoam->clamp")
    wire(rlo, "", rough, "Min", "min->clamp")
    wire(rmx, "", rough, "Max", "max->clamp")
    res["roughness"] = bool(mel.connect_material_property(
        rough, "", unreal.MaterialProperty.MP_ROUGHNESS))
    spec = const(m, -1180, 2120, 1.0)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)

    # The ladder, written out so the render can be checked against it without reading nodes.
    res["depth_ladder"] = [
        {"depth_m": 0.0, "srgb": "#7fb390", "linear_raw": [0.2122, 0.4508, 0.2789],
         "gain": 1.00, "linear_used": [0.212, 0.451, 0.279], "G_ge_B": True},
        {"depth_m": 1.5, "srgb": "#539076", "linear_raw": [0.0865, 0.2789, 0.1811],
         "gain": 1.20, "linear_used": [0.104, 0.335, 0.217], "G_ge_B": True},
        {"depth_m": 3.5, "srgb": "#0d7775", "linear_raw": [0.0040, 0.1846, 0.1780],
         "gain": 1.50, "linear_used": [0.006, 0.300, 0.262], "G_ge_B": True},
        {"depth_m": 7.0, "srgb": "#044153", "linear_raw": [0.0012, 0.0529, 0.0865],
         "gain": 1.80, "linear_used": [0.002, 0.095, 0.156], "G_ge_B": False},
        {"depth_m": 14.0, "srgb": "#00234f", "linear_raw": [0.0000, 0.0168, 0.0782],
         "gain": 1.80, "linear_used": [0.000, 0.030, 0.141], "G_ge_B": False},
    ]
    res["sun_dir_ue"] = list(SUN_DIR)

    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)

    sm = unreal.EditorAssetLibrary.load_asset(GEO + "/Water")
    sm.set_material(0, m)
    unreal.EditorAssetLibrary.save_asset(GEO + "/Water")
    res["assigned"] = sm.get_material(0).get_name()
    res["failed_conns"] = [k for k, v in res["conns"].items() if not v]
    res["all_wired"] = all(res["conns"].values())
    res["ok"] = (res["all_wired"] and res.get("basecolor")
                 and res.get("opacity") and res.get("roughness"))
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:900])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
