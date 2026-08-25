"""Lagoon water: Beer-Lambert transmission over baked depth, plus surf.

The references treat water as a flat, saturated, banded colour with white surf -
not a physically transmissive medium. A literal glass shader renders near-black and
throws the whole image's tonal range out (the reference aerial has p10 = 0.51; a
dark ocean fills half the frame and drags that to 0.16).

Depth is baked per-vertex from the seabed height field, so the turquoise shallows,
the lagoon and the deep ocean sit exactly where the geometry says they should.
NOT for export - Unreal reconstructs water with its own system.
"""
import bpy, os, sys, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import seabed as SB
import noise as N
from params import P

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
NAME = "NOEXPORT_WaterPreview"

# Absorption per metre per channel, SOLVED against REF_04's measured lagoon colour
# (54/121/129) by scripts/30_water_solve.py rather than taken from a table: the
# rendered result depends on the bed's albedo and the sky as much as on the water,
# so the textbook coefficients land nowhere near. Red attenuates about four times
# faster than green and eight times faster than blue, which is what makes a lagoon
# turquoise over sand and navy over the drop-off.
# v2, re-solved against the PHOTOGRAPHIC targets in references/target_v2. The
# painted references' lagoon sat at 54/121/129; a photograph of the same water
# reads 3/98/103 in the basin and 3/81/134 out at sea - essentially NO red at all.
# Red at 0.22/m leaves 11% of the bed's red showing through seven metres, which is
# where the render's 60-red pedestal came from. Clear coastal water absorbs red
# about five times faster than that.
P_ABSORB = (0.55, 0.107, 0.098)
# In-scatter is a RAMP over depth (see below); these are its two far ends.
P_MID_SCATTER = (0.00020, 0.0240, 0.0530, 1.0)
P_DEEP_SCATTER = (0.00002, 0.0205, 0.1350, 1.0)


def build_surface(r_max=7000.0, n_r=300, n_a=1800, near_step=0.7, pw=6.0, collection=None):
    """Polar water surface: fine near the island, coarse to the horizon.

    A square grid big enough to reach the horizon would be millions of vertices, and a
    small one leaves the distant cameras standing outside the water entirely - which is
    what made the long-lens REF_01 view render an empty pale foreground. A polar grid
    with geometrically increasing radius gives ~4 m cells around the island and still
    reaches 7 km.
    """
    ps = P.get("plan_scale", 1.0); hs = P.get("height_scale", 1.0)
    cy = P["outer_centre"][1]*ps
    # A power law spends its resolution wrongly whatever the exponent: projected
    # against the sea-level camera, thirty metres in front of the lens the radial
    # cell was 2.6 m = 135 PIXELS tall. Uniform 0.7 m rings out to 200 m, then a 5%
    # geometric growth to the horizon: 359 rings, and the near field is finally
    # finer than the wave it has to carry.
    r = np.concatenate([np.arange(0.0, 200.0, near_step),
                        200.0*1.05**np.arange(1, 74)])
    th = np.linspace(0.0, 2*math.pi, n_a, endpoint=False)
    R, TH = np.meshgrid(r, th, indexing="ij")
    X = (R*np.cos(TH)).astype(np.float32)
    Y = (R*np.sin(TH) + cy).astype(np.float32)

    bed = np.full(X.shape, P["deep_z"]*hs, np.float32)
    near = R <= 400.0                       # only evaluate the seabed where it matters
    if near.any():
        bed[near] = SB.height(X[near]/ps, Y[near]/ps, P, 74219) * hs
    depth = np.clip(-bed, 0.0, None)

    # Real wave GEOMETRY, not just a shader bump. Blender's Bump node works from
    # screen-space derivatives of the height field, and on a sea surface seen at a
    # grazing angle those derivatives are enormous and essentially random inside one
    # pixel - the perturbation aliases away to nothing. Proving it: raising the bump
    # distance from 0.035 m to 3.0 m changed the rendered high-pass energy from 0.65
    # to 0.47, i.e. not at all. Displacing the mesh gives waves that survive
    # distance because the renderer can anti-alias actual geometry.
    xs = X/ps; ys = Y/ps
    swell = (P["wave_geo_amp"] *
             N.fbm2(xs*1.0, ys*0.45, P["wave_geo_freq"], 4, seed=74219+21))
    chop = (P["wave_geo_amp"]*0.28 *
            N.fbm2(xs*0.55, ys*1.0, P["wave_geo_freq"]*3.7, 3, seed=74219+22))
    wave_z = (swell + chop).astype(np.float32)
    # A third octave at about a metre and a half. This is the scale that produces
    # sun glitter and the fine broken texture the photographs are full of, and it
    # only exists if the mesh can carry it: at the old 4 m polar step a 5 m chop was
    # already below Nyquist and averaged away, which is why the sea rendered as a
    # sheet of flat colour whatever the shader did.
    ripple = (P["wave_ripple_amp"] *
              N.fbm2(xs*1.0, ys*0.8, P["wave_geo_freq"]*6.5, 3, seed=74219+23))
    # ...and the sheltered lagoon is calm: swell that has crossed the ocean does not
    # get in. Fade the displacement out inside the outer coastline.
    d_out0 = SB.IF.outer_plan(xs, ys, P, 74219)
    exposed = N.smoothstep(-2.0, 26.0, d_out0).astype(np.float32)
    wave_z = wave_z * (P["wave_geo_shelter"] + (1.0 - P["wave_geo_shelter"])*exposed)
    # Wind ripple, mostly outside. Carrying it at full amplitude into the lagoon
    # put a metre-scale FACET pattern across the water in the eye-level view: at
    # grazing incidence the reflected image is magnified enormously, so the
    # piecewise-linear normal across each 0.7 m cell reads as a field of flat
    # tiles. Geometry carries the swell where facets are sub-pixel; inside the
    # lagoon the ripple is left to the bump, which is analytic and cannot facet.
    wave_z = wave_z + (ripple*(0.22 + 0.78*exposed)).astype(np.float32)

    verts = np.stack([X.ravel(), Y.ravel(), wave_z.ravel()], 1)
    nr, na = X.shape
    ii = np.arange(nr-1)[:, None]*na + np.arange(na)[None, :]
    jj = np.arange(nr-1)[:, None]*na + (np.arange(na)[None, :]+1) % na
    a = ii.ravel(); b = jj.ravel(); c = a + na; d = b + na
    faces = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)]).astype(np.int32)

    dd = depth.ravel()
    # Depth ramp. 22 m of range rather than 16 keeps the ~6 m lagoon inside the
    # turquoise half of the gradient instead of pushing it into shelf blue.
    R1 = np.clip(dd/22.0, 0, 1)**0.72
    # Surf: a tight band on the shallows, not a wide pale halo.
    # Foam only in the last half-metre. At 1.7 m the band covered the whole shallow
    # shelf, which at eye level rendered as a grey veil lying across the middle of
    # the lagoon - it reads as haze, not as surf.
    # Two different kinds of white water, and they need different rules.
    #
    # The swash line on a beach is a depth thing: the last few centimetres. Keyed on
    # depth alone at any generous threshold it floods the lagoon's broad shallow
    # shelf and renders as a grey veil lying across the middle of the water.
    surf = np.clip(1.0 - np.abs(dd - 0.09)/0.09, 0, 1)**1.5
    edge = np.clip(1.0 - np.abs(dd-0.05)/0.08, 0, 1)
    # Surf breaking on the island's OUTSIDE is a coastline thing: swell arrives from
    # the open sea, trips on the rock and breaks in a ring several metres wide - and
    # it happens against sheer cliff where the water is deep, so no depth threshold
    # finds it. Keying it to the outer coastline distance gives the ring the
    # references show around the island and leaves the sheltered lagoon calm, which
    # is exactly the distinction a lagoon exists to make.
    d_out = SB.IF.outer_plan(verts[:, 0]/ps, verts[:, 1]/ps, P, 74219)
    # Seaward-biased, not symmetric: whitewater runs out from the rock, it does not
    # run into it. A symmetric band put half the foam inside the coastline where
    # there is no water, so the visible surf was a two-pixel hairline.
    ring = (np.clip(1.0 - d_out/P["surf_ring_w"], 0, 1)**1.6
            * np.clip(1.0 + d_out/3.0, 0, 1))
    ring = ring * np.clip(0.35 + 0.9*(0.5 + 0.5*N.fbm2(verts[:, 0]/ps*0.9,
                                                       verts[:, 1]/ps*0.9, 0.10, 3,
                                                       seed=74219+88)), 0, 1.25)
    # (G is assembled below, once the lagoon mask B exists)
    # B = inside the lagoon, from the lagoon ellipse itself, so the enclosed water
    # can be graded warmer and brighter than the open sea at the same depth.
    lagf = SB.IF._ellipse_field(verts[:, 0]/ps, verts[:, 1]/ps,
                                P["lagoon_centre"][0], P["lagoon_centre"][1],
                                P["lagoon_radii"][0]*1.05, P["lagoon_radii"][1]*1.05,
                                P["lagoon_rot_deg"])
    B = np.clip(N.smoothstep(6.0, -10.0, lagf), 0, 1)
    # Swash is gated by the lagoon mask: the cove is sheltered and its waterline is
    # crisp in both references, while a symmetric depth rule had drawn a 4-12 m
    # white collar right round it.
    # Gated on the OUTER coastline, not on the lagoon ellipse: traced through the
    # live field, B is 0.000 across the entire beach and swash zone and only reaches
    # 0.087 eighteen metres out, so the lagoon gate did nothing where the foam was.
    inside = N.smoothstep(-6.0, -20.0, d_out)
    G = np.clip((surf*0.95 + edge*0.15)*(1.0 - P["surf_lagoon_k"]*inside)
                + ring*P["surf_ring_gain"], 0, 1)
    # A carries RAW depth in metres / 40, because Beer-Lambert needs actual metres
    # and R has already been through a 0.72 power curve for the stylised ramp.
    # /70, not /40. At /40 every pixel deeper than forty metres clamps to 1.0, so
    # the whole open ocean - 59% of the exterior frame - is mathematically ONE
    # colour and no wave or depth variation can reach it. The seabed runs to 46 m.
    A4 = np.clip(dd/70.0, 0.0, 1.0)

    old = bpy.data.objects.get(NAME)
    if old:
        me_old = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if me_old and me_old.users == 0: bpy.data.meshes.remove(me_old)
    me = bpy.data.meshes.new(NAME)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", np.ascontiguousarray(verts, np.float32).ravel())
    me.loops.add(len(faces)*3)
    me.loops.foreach_set("vertex_index", np.ascontiguousarray(faces, np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(len(faces), dtype=np.int32)*3)
    me.update(calc_edges=True)
    att = me.color_attributes.new(name="MASKS", type='FLOAT_COLOR', domain='POINT')
    att.data.foreach_set("color", np.stack([R1, G, B, A4], 1).astype(np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(NAME, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    # A multi-kilometre bright plane is an enormous bounce source; left enabled it
    # tints and desaturates the whole island. Keep it out of diffuse bounces.
    for attr in ("visible_diffuse", "visible_transmission", "visible_volume_scatter"):
        if hasattr(ob, attr): setattr(ob, attr, False)
    return ob, dict(verts=len(verts), tris=len(faces), r_max=float(r.max()),
                    depth_max=float(depth.max()), surf_frac=float((G > 0.3).mean()))


def material(palette):
    """Transmissive lagoon water.

    The previous version was an opaque diffuse sheet with a depth-graded colour
    painted on it. It matched the references' AVERAGE colour and still read as
    plastic, because the two things that actually say "water" were missing: you
    could not see the bottom through it, and it reflected nothing.

    This is Beer-Lambert transmission over the baked depth, so shallow water shows
    the sand and deep water goes blue on its own, plus an in-scatter lobe (what
    makes tropical water GLOW rather than merely darken), Fresnel-mixed with a
    glossy lobe that picks up the cliffs and sky.
    """
    KEY = 1.62
    def L(k, m=1.0, s=1.0):
        c = [v*m/KEY for v in palette[k]["linear"]]
        mn = sum(c)/3.0
        c = [max(0.0, mn + (v-mn)*s) for v in c]
        return (c[0], c[1], c[2], 1.0)
    m = bpy.data.materials.get("MAT_Water_Preview") or bpy.data.materials.new("MAT_Water_Preview")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()

    def nd(kind, x, y, **kw):
        n = nt.nodes.new(kind); n.location = (x, y)
        for k, v in kw.items():
            if hasattr(n, k): setattr(n, k, v)
        return n
    def sv(n, k, v):
        try: n.inputs[k].default_value = v
        except Exception: pass

    out = nd("ShaderNodeOutputMaterial", 1500, 0)
    attr = nd("ShaderNodeAttribute", -1200, 200, attribute_name="MASKS")
    sep = nd("ShaderNodeSeparateColor", -1000, 200)
    nt.links.new(attr.outputs["Color"], sep.inputs["Color"])

    # --- depth in metres -----------------------------------------------------
    dm0 = nd("ShaderNodeMath", -800, 340, operation='MULTIPLY')
    sv(dm0, 1, 70.0)
    nt.links.new(attr.outputs["Alpha"], dm0.inputs[0])
    # (wave-modulated below, once the wave field exists)
    dm = nd("ShaderNodeMath", -640, 340, operation='ADD')
    nt.links.new(dm0.outputs[0], dm.inputs[0])

    # --- Beer-Lambert transmission ------------------------------------------
    # Clear tropical water: red is gone in about three metres, green in fifteen,
    # blue barely attenuates at all. Those three numbers are the whole reason a
    # lagoon is turquoise in the shallows and navy over the drop-off, and getting
    # them from a colour ramp instead is what made the old water look painted.
    trans = []
    for i, k in enumerate(P_ABSORB):
        dcl = nd("ShaderNodeMath", -520, 560 - i*140, operation='MAXIMUM'); sv(dcl, 1, 0.0)
        nt.links.new(dm.outputs[0], dcl.inputs[0])
        mul = nd("ShaderNodeMath", -400, 420 - i*140, operation='MULTIPLY')
        sv(mul, 1, -float(k))
        nt.links.new(dcl.outputs[0], mul.inputs[0])
        ex = nd("ShaderNodeMath", -260, 420 - i*140, operation='POWER')
        sv(ex, 0, math.e)
        nt.links.new(mul.outputs[0], ex.inputs[1])
        trans.append(ex)
    tcol0 = nd("ShaderNodeCombineColor", -280, 320)
    for i, nm in enumerate(("Red", "Green", "Blue")):
        nt.links.new(trans[i].outputs[0], tcol0.inputs[nm])
    # Kill transmission in deep water. The seabed mesh only exists near the island,
    # so past its edge the transparent lobe hands the camera the SKY seen through
    # the sea - and blue survives forty metres of Beer-Lambert almost intact, so the
    # open ocean rendered a bright violet-blue that no amount of tuning the scatter
    # or the reflection could bring down. Nothing returns from that depth anyway.
    dfade = nd("ShaderNodeMapRange", -280, 140, label="deep cutoff")
    sv(dfade, "From Min", P["water_opaque_lo"]); sv(dfade, "From Max", P["water_opaque_hi"])
    sv(dfade, "To Min", 1.0); sv(dfade, "To Max", 0.0)
    dfade.clamp = True
    nt.links.new(dm0.outputs[0], dfade.inputs["Value"])
    dfc = nd("ShaderNodeCombineColor", -120, 140)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(dfade.outputs["Result"], dfc.inputs[nm])
    tcol = nd("ShaderNodeMix", -60, 320, data_type='RGBA', blend_type='MULTIPLY')
    sv(tcol, "Factor", 1.0)
    nt.links.new(tcol0.outputs["Color"], tcol.inputs[6])
    nt.links.new(dfc.outputs["Color"], tcol.inputs[7])

    # --- in-scatter: the glow, not just the tint ----------------------------
    tavg = nd("ShaderNodeMath", -280, 100, operation='ADD')
    nt.links.new(trans[1].outputs[0], tavg.inputs[0])
    nt.links.new(trans[2].outputs[0], tavg.inputs[1])
    thalf = nd("ShaderNodeMath", -120, 100, operation='MULTIPLY'); sv(thalf, 1, 0.5)
    nt.links.new(tavg.outputs[0], thalf.inputs[0])
    sinv = nd("ShaderNodeMath", 40, 100, operation='SUBTRACT'); sv(sinv, 0, 1.0)
    nt.links.new(thalf.outputs[0], sinv.inputs[1])
    # The in-scatter colour has to vary with DEPTH, not sit at one value. A single
    # bright turquoise saturates as (1 - T) approaches one, so forty metres of open
    # ocean came out the same cyan as two metres of lagoon - REF_06 showed the whole
    # sea around the island glowing like a swimming pool where the reference has
    # navy. Shallow water over sand scatters bright turquoise; deep water scatters
    # only the blue that is left after everything else has been absorbed.
    scat = nd("ShaderNodeValToRGB", -180, -80, label="in-scatter by depth")
    # LINEAR, not B-spline: a B-spline does not pass through its control points, so
    # the value at a given depth is not the value written there and the ramp cannot
    # be solved against a measurement.
    scat.color_ramp.interpolation = 'LINEAR'
    se = scat.color_ramp.elements
    se[0].position = 0.00; se[0].color = (0.0008, 0.0300, 0.0300, 1.0)
    # Deep-sea scatter set explicitly rather than by palette lookup: ocean_deep's
    # own ratios are B/G = 3.1, and pushed further by saturation the open sea came
    # out violet. Measured on REF_01 the reference's sea sits at B/G = 1.38 with
    # very little red - navy, not indigo.
    se[1].position = 1.00; se[1].color = P_DEEP_SCATTER
    # Fac is depth/70, so these positions are 4.9 m, 14 m and 26 m. Blue has to stay
    # low through the lagoon's depth band and only climb out at sea: one blue value
    # that satisfies the 40 m ocean turns the 13 m basin into a swimming pool.
    s1 = scat.color_ramp.elements.new(0.07); s1.color = (0.0005, 0.0260, 0.0300, 1.0)
    s2 = scat.color_ramp.elements.new(0.20); s2.color = P_MID_SCATTER
    s3 = scat.color_ramp.elements.new(0.37); s3.color = (0.00003, 0.0150, 0.0260, 1.0)
    nt.links.new(attr.outputs["Alpha"], scat.inputs["Fac"])
    smul = nd("ShaderNodeMix", 220, -20, data_type='RGBA', blend_type='MULTIPLY')
    sv(smul, "Factor", 1.0)
    nt.links.new(scat.outputs["Color"], smul.inputs[6])
    sfac = nd("ShaderNodeCombineColor", 40, -80)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(sinv.outputs[0], sfac.inputs[nm])
    nt.links.new(sfac.outputs[0], smul.inputs[7])

    # --- waves: three scales, stretched so they are not isotropic blobs ------
    tex = nd("ShaderNodeTexCoord", -1200, -600)
    def wave(scale, detail, rough, sx, sy, x, y):
        mp = nd("ShaderNodeMapping", x, y)
        sv(mp, "Scale", (sx, sy, 1.0))
        nt.links.new(tex.outputs["Object"], mp.inputs["Vector"])
        n = nd("ShaderNodeTexNoise", x+180, y, noise_dimensions='3D')
        sv(n, "Scale", scale); sv(n, "Detail", detail); sv(n, "Roughness", rough)
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n
    # Scale is cycles per METRE. At 0.35/2.6/11 these were periods of 2.9 m, 38 cm
    # and 9 cm, and every exterior camera's pixel footprint on the sea is 0.4-4 m -
    # so two of the three octaves were pure aliasing. They did not add texture; they
    # biased the Fresnel term upward, which is where the open sea's pale pedestal
    # came from. 8.3 m / 2.5 m / 0.83 m all sit above the footprint.
    w1 = wave(0.12, 4.0, 0.50, 1.0, 0.42, -1000, -600)   # long swell
    w2 = wave(0.40, 6.0, 0.55, 0.65, 1.0, -1000, -800)   # chop
    w3 = wave(1.20, 7.0, 0.60, 1.0, 1.0, -1000, -1000)   # ripple
    mixa = nd("ShaderNodeMix", -600, -700, data_type='FLOAT'); sv(mixa, "Factor", 0.45)
    nt.links.new(w1.outputs["Fac"], mixa.inputs[2])
    nt.links.new(w2.outputs["Fac"], mixa.inputs[3])
    mixb = nd("ShaderNodeMix", -440, -700, data_type='FLOAT'); sv(mixb, "Factor", 0.22)
    nt.links.new(mixa.outputs[0], mixb.inputs[2])
    nt.links.new(w3.outputs["Fac"], mixb.inputs[3])
    # feed the wave field back into the effective depth: fake refraction wobble
    wcen = nd("ShaderNodeMath", -440, -560, operation='SUBTRACT'); sv(wcen, 1, 0.5)
    nt.links.new(mixb.outputs[0], wcen.inputs[0])
    # This is the term that actually makes ripples VISIBLE from the air. At a 45
    # degree view the surface is mostly transmission and in-scatter, neither of
    # which uses the normal, so the bump only perturbs the four percent of the
    # signal that is reflection - the sea rendered as a sheet of flat colour no
    # matter how hard the bump was driven. Modulating the effective DEPTH puts the
    # wave field into the colour itself, which is what the eye reads as texture on
    # water seen from above.
    wamp = nd("ShaderNodeMath", -300, -560, operation='MULTIPLY'); sv(wamp, 1, 3.2)
    nt.links.new(wcen.outputs[0], wamp.inputs[0])
    # ...but not in the shallows, where a 1.6 m wobble would swing the bed through
    # the surface and strobe the waterline.
    wgate = nd("ShaderNodeMapRange", -300, -420, label="wobble depth gate")
    sv(wgate, "From Min", 0.0); sv(wgate, "From Max", 5.0)
    sv(wgate, "To Min", 0.10); sv(wgate, "To Max", 1.0)
    wgate.clamp = True
    nt.links.new(dm0.outputs[0], wgate.inputs["Value"])
    wgm = nd("ShaderNodeMath", -160, -560, operation='MULTIPLY')
    nt.links.new(wamp.outputs[0], wgm.inputs[0])
    nt.links.new(wgate.outputs["Result"], wgm.inputs[1])
    nt.links.new(wgm.outputs[0], dm.inputs[1])

    # Chop scales with exposure. One wave amplitude for the whole disc is wrong in
    # both directions at once: sized for the sheltered lagoon the open sea comes out
    # a polished mirror, and sized for the open sea the lagoon is covered in white
    # speckle. B is the inside-the-lagoon mask, so drive it from that.
    bump = nd("ShaderNodeBump", -260, -700)
    bstr = nd("ShaderNodeMix", -440, -900, data_type='FLOAT')
    nt.links.new(sep.outputs["Blue"], bstr.inputs["Factor"])
    sv(bstr, 2, P["wave_str_open"]); sv(bstr, 3, P["wave_str_lagoon"])
    nt.links.new(bstr.outputs[0], bump.inputs["Strength"])
    bdst = nd("ShaderNodeMix", -440, -1040, data_type='FLOAT')
    nt.links.new(sep.outputs["Blue"], bdst.inputs["Factor"])
    sv(bdst, 2, P["wave_dist_open"]); sv(bdst, 3, P["wave_dist_lagoon"])
    nt.links.new(bdst.outputs[0], bump.inputs["Distance"])
    nt.links.new(mixb.outputs[0], bump.inputs["Height"])

    fres = nd("ShaderNodeFresnel", 300, 620); sv(fres, "IOR", 1.333)
    nt.links.new(bump.outputs["Normal"], fres.inputs["Normal"])

    # --- surface lobes -------------------------------------------------------
    # TRANSPARENT, not refraction. A Refraction BSDF is a specular interface, and
    # Cycles cannot direct-light-sample through one: the sun's path to the lagoon
    # floor becomes a caustic, which at any sane sample count contributes almost
    # nothing. The floor renders unlit and the water above it comes back as an
    # opaque teal sheet - which is exactly what happened, and no amount of tuning
    # the transmission fixed it. A transparent lobe tinted by the same
    # Beer-Lambert colour lets light through normally, so the floor is lit and
    # visible; the ray does not bend, but the waves are carried by the REFLECTION,
    # which is what the eye reads as a water surface at almost every angle anyway.
    refr = nd("ShaderNodeBsdfTransparent", 620, 220)
    nt.links.new(tcol.outputs[2], refr.inputs["Color"])
    # In-scatter as a DIFFUSE lobe, not translucent. Translucent transmits light
    # from BEHIND the surface, which for a water plane means from the dark bed
    # below - so the term contributed almost nothing and the lagoon stayed dim
    # however far it was pushed. What is being modelled here is sunlight scattered
    # back OUT of the water column before it ever reaches the bottom, and that is
    # driven by the light above; a diffuse lobe responds to exactly that, and still
    # goes dark where the cliffs shade the water.
    glow = nd("ShaderNodeBsdfDiffuse", 620, 60)
    sv(glow, "Roughness", 0.9)
    # Water-leaving radiance is refracted OUT through the surface, and near grazing
    # most of it is turned back down by total internal reflection - the same Fresnel
    # term that makes the surface a mirror there. Without it the in-scatter is
    # view-independent, and the same ocean that measured 24/97/120 from the air came
    # back 18/94/183 from a boat: proven by zeroing the deep scatter, which took the
    # low view from 183 blue to 25. Multiplying by (1 - Fresnel) darkens the grazing
    # view and leaves the steep one alone.
    fginv = nd("ShaderNodeMath", 400, 20, operation='SUBTRACT'); sv(fginv, 0, 1.0)
    nt.links.new(fres.outputs[0], fginv.inputs[1])
    # A power on the transmittance, because the surface is rough: a wave field
    # presents a spread of local incidence angles, so the water-leaving radiance
    # falls off faster with view angle than a flat Fresnel term predicts.
    fgpow = nd("ShaderNodeMath", 440, 20, operation='POWER'); sv(fgpow, 1, 1.3)
    nt.links.new(fginv.outputs[0], fgpow.inputs[0])
    fgcol = nd("ShaderNodeCombineColor", 440, -120)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(fgpow.outputs[0], fgcol.inputs[nm])
    gmul = nd("ShaderNodeMix", 520, 60, data_type='RGBA', blend_type='MULTIPLY')
    sv(gmul, "Factor", 1.0)
    nt.links.new(smul.outputs[2], gmul.inputs[6])
    nt.links.new(fgcol.outputs["Color"], gmul.inputs[7])
    nt.links.new(gmul.outputs[2], glow.inputs["Color"])
    body = nd("ShaderNodeAddShader", 820, 140)
    nt.links.new(refr.outputs[0], body.inputs[0])
    nt.links.new(glow.outputs[0], body.inputs[1])

    gl = nd("ShaderNodeBsdfGlossy", 620, 440)
        # Tinted, not white. A white mirror under a 40%-cloud sky lays an even pale
    # wash over the whole sea - that pedestal is where the open ocean's red 38 came
    # from, against a reference red of 3. Blue-tinting the reflection keeps the sun
    # glints (which the references DO have, up to 123 red in the glitter path) and
    # removes the broad cloud wash.
    sv(gl, "Roughness", 0.008); sv(gl, "Color", (0.42, 0.78, 1.00, 1))
    nt.links.new(bump.outputs["Normal"], gl.inputs["Normal"])

    # --- foam ----------------------------------------------------------------
    # Lacy, not lumpy. An isotropic noise at one scale renders as cottage cheese;
    # real swash foam is drawn out along the shore into thin streaks and holes.
    fo_m = nd("ShaderNodeMapping", -980, -260)
    sv(fo_m, "Scale", (1.0, 0.30, 1.0))
    nt.links.new(tex.outputs["Object"], fo_m.inputs["Vector"])
    fo0 = nd("ShaderNodeTexNoise", -800, -260, noise_dimensions='3D')
    # Scale is in cycles per METRE of object space. At 95 the foam texture had a
    # one-centimetre period: far below a pixel at any camera in the build, so it
    # averaged to a flat grey and the surf rendered as fog. Real surf lace is
    # half a metre to two metres across.
    sv(fo0, "Scale", 2.2); sv(fo0, "Detail", 7.0); sv(fo0, "Roughness", 0.72)
    nt.links.new(fo_m.outputs["Vector"], fo0.inputs["Vector"])
    fo = nd("ShaderNodeMapRange", -640, -400)
    # A tight window on the noise turns a soft wash into lace. At 0.42-0.60 the
    # surf rendered as a band of fog lying against the cliff; real surf is white
    # where it breaks and clear water two metres away.
    sv(fo, "From Min", 0.44); sv(fo, "From Max", 0.58)
    sv(fo, "To Min", 0.0); sv(fo, "To Max", 1.0)
    fo.clamp = True
    nt.links.new(fo0.outputs["Fac"], fo.inputs["Value"])
    # ...and it must break ALONG the shore too, or the ring is a continuous collar.
    fbrk0 = nd("ShaderNodeTexNoise", -800, -520, noise_dimensions='3D')
    sv(fbrk0, "Scale", 0.30); sv(fbrk0, "Detail", 3.0); sv(fbrk0, "Roughness", 0.6)
    nt.links.new(tex.outputs["Object"], fbrk0.inputs["Vector"])
    fbrk = nd("ShaderNodeMapRange", -640, -520)
    sv(fbrk, "From Min", 0.42); sv(fbrk, "From Max", 0.62)
    sv(fbrk, "To Min", 0.15); sv(fbrk, "To Max", 1.35)
    fbrk.clamp = True
    nt.links.new(fbrk0.outputs["Fac"], fbrk.inputs["Value"])
    fo_b = nd("ShaderNodeMath", -500, -400, operation='MULTIPLY')
    nt.links.new(fo.outputs["Result"], fo_b.inputs[0])
    nt.links.new(fbrk.outputs["Result"], fo_b.inputs[1])
    fmul = nd("ShaderNodeMath", -600, -260, operation='MULTIPLY')
    nt.links.new(sep.outputs["Green"], fmul.inputs[0])
    nt.links.new(fo_b.outputs[0], fmul.inputs[1])
    fgain = nd("ShaderNodeMath", -440, -260, operation='MULTIPLY'); sv(fgain, 1, 1.30)
    nt.links.new(fmul.outputs[0], fgain.inputs[0])
    fcl = nd("ShaderNodeClamp", -280, -260)
    nt.links.new(fgain.outputs[0], fcl.inputs["Value"])
    foamsh = nd("ShaderNodeBsdfDiffuse", 620, -160)
    sv(foamsh, "Color", (0.45, 0.47, 0.49, 1)); sv(foamsh, "Roughness", 0.85)

    # reflection share falls to nothing under foam - broken water is not a mirror
    finv = nd("ShaderNodeMath", 820, 620, operation='SUBTRACT'); sv(finv, 0, 1.0)
    nt.links.new(fcl.outputs[0], finv.inputs[1])
    # Cap the grazing reflection. Physically a water surface goes to a full mirror
    # at grazing incidence, and under a 40% cloud sky that renders as a milky grey
    # wash lying across the far half of the lagoon - correct, and it reads as fog.
    # Holding it to 0.55 keeps the cliffs and sky legible in the reflection without
    # the milk.
    fcap = nd("ShaderNodeMath", 820, 760, operation='MULTIPLY'); sv(fcap, 1, 0.45)
    nt.links.new(fres.outputs[0], fcap.inputs[0])
    fmix = nd("ShaderNodeMath", 980, 620, operation='MULTIPLY')
    nt.links.new(fcap.outputs[0], fmix.inputs[0])
    nt.links.new(finv.outputs[0], fmix.inputs[1])

    surf = nd("ShaderNodeMixShader", 1120, 300)
    nt.links.new(fmix.outputs[0], surf.inputs["Fac"])
    nt.links.new(body.outputs[0], surf.inputs[1])
    nt.links.new(gl.outputs[0], surf.inputs[2])
    final = nd("ShaderNodeMixShader", 1320, 60)
    nt.links.new(fcl.outputs[0], final.inputs["Fac"])
    nt.links.new(surf.outputs[0], final.inputs[1])
    nt.links.new(foamsh.outputs[0], final.inputs[2])
    nt.links.new(final.outputs[0], out.inputs["Surface"])
    return m
