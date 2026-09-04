"""
The warm bounce fill, and a canopy material.

THE PROBLEM THIS SOLVES
    Inside the pothole the only fill light is the sky, and the sky is blue. Shaded limestone
    therefore renders blue-grey however warm its albedo is -- measured at rgb(10, 87, 127),
    R-B = -117, where the reference is warm cream. It cannot be tinted away at the light:
    a real-time-capture skylight IS the sky and ignores its own colour, and switching to a
    specified cubemap removes the fill entirely (the wall went to rgb(2, 3, 4)).

    Unity solves it inside the material, and that is what is ported here:

        ambient += _BounceColour * (1 - skyVisibility) * _BounceAmount

    Light bounced off hot sand and bright water reaches the surfaces that CANNOT see sky --
    which is exactly the set that is going blue. Because it keys off (1 - skyVis) it lifts the
    undercut and the shaded wall while leaving the open crown alone, so it does not flatten the
    frame the way a global ambient raise would.

    It is added through Emissive rather than as a lighting-model change: an unlit additive term
    weighted by the same baked channel produces the same result and stays inside a stock
    material.

    NOTE: Unity's shipped `_BounceColour` is (0.298, 0.337, 0.376) -- a COOL blue-grey. It is
    deliberately warmed here toward sand-and-water bounce, which is what the reference frames
    show and what DECISIONS.md records as the intent.

AND THE TWO VEGETATION MATERIALS
    This file also owns M_Island_Canopy and M_LedgeFoliage, which is why it has grown a graph
    toolkit. Both are authored against the sampled specs in docs/look:

        docs/look/canopy.md     the plateau pine forest
        docs/look/veg-ledge.md  the plants clinging to the cove wall

    Every colour constant in them starts as an sRGB hex sampled off a reference PNG and is
    converted to linear by lin() IN CODE, with the sample quoted next to it. Nothing is a
    hand-typed linear triple, because a hand-typed linear triple cannot be checked against the
    reference without re-doing the arithmetic, and this project has re-done it several times.

    Both are FORWARD shaded for PSVR2: analytic terms only, no screen-space anything, no
    reflection capture, no Lumen. The only textures are the ones that are not there -- the
    mottle and the silhouette break are Noise nodes rather than sampled maps, which keeps the
    sampler count at zero in a forward pass. finish() records the resulting instruction counts
    into bounce_result.json so the cost of that choice is visible in a file.
"""
import unreal, os, json, math, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
RESULT = os.path.join(HERE, "bounce_result.json")
PKG = "/Game/Generated/UnityIsland"
MAT = PKG + "/Materials"
GEO = PKG + "/Geometry/island/StaticMeshes"

res = {"errors": [], "applied": {}}
mel = unreal.MaterialEditingLibrary


def cfg():
    p = os.path.join(EXPORT, "config_echo.json")
    if os.path.isfile(p):
        with open(p) as fh:
            return json.load(fh)
    return {}


def node(m, cls, x, y):
    return mel.create_material_expression(m, cls, x, y)


# --------------------------------------------------------------------------- graph plumbing
#
# `connect_material_expressions` returns a bool and never raises, so a mis-named pin fails
# SILENTLY and the material still compiles -- with a dangling input that defaults to zero.
# add_bounce() below learned that the expensive way and records its connections. The two
# graphs added here are an order of magnitude larger, so they get a link() that tries the
# plausible pin names, records WHICH one took, and records a hard FAILED when none did. Same
# shape of record as make_materials.py writes ("ok(out='',in='')"), so the two result files
# read alike.
IN_1     = ["", "Input", "Value"]
IN_A     = ["A"]
IN_B     = ["B"]
IN_ALPHA = ["Alpha"]
IN_MIN   = ["Min"]
IN_MAX   = ["Max"]


def link(rec, a, aout, b, pins, tag):
    for nm in pins:
        try:
            if bool(mel.connect_material_expressions(a, aout, b, nm)):
                rec[tag] = "ok(out='%s',in='%s')" % (aout, nm)
                return True
        except Exception as exc:
            rec[tag] = "EXC: %s" % str(exc)[:110]
            return False
    rec[tag] = "FAILED (tried %s)" % pins
    return False


def prop(rec, n, tag, **kw):
    """
    set_editor_property with the outcome recorded.

    The other half of the silent-failure family: a Noise node whose `scale` set failed still
    compiles, at the default scale, and looks like noise that is merely tuned wrong.
    """
    for k, v in sorted(kw.items()):
        try:
            n.set_editor_property(k, v)
            rec["%s.%s" % (tag, k)] = "ok"
        except Exception as exc:
            rec["%s.%s" % (tag, k)] = "FAILED: %s" % str(exc)[:110]
    return n


def kf(m, v, x, y):
    n = node(m, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", float(v))
    return n


def kc(m, rgb, x, y):
    n = node(m, unreal.MaterialExpressionConstant3Vector, x, y)
    n.set_editor_property("constant",
                          unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return n


def lin(r255, g255, b255):
    """
    sRGB 0-255 -> LINEAR, which is what a material colour constant actually holds.

        c = s / 255
        linear = c / 12.92                      for c <= 0.04045
        linear = ((c + 0.055) / 1.055) ** 2.4    otherwise

    The look specs in docs/look quote sRGB hex sampled straight off the reference PNGs, so
    every palette constant below starts as one of those samples and is converted HERE rather
    than by hand. Every hand-converted triple in this project so far has had to be re-derived
    to check it, and the computed values are recorded in the result json so they can be
    checked without reading the graph.
    """
    out = []
    for s in (r255, g255, b255):
        c = s / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(round(v, 5) for v in out)


def saturate(m, rec, src, x, y, tag):
    """
    Clamp(src, 0, 1).

    Clamp's Min and Max are INPUT PINS on this node, not editor properties. Setting `min`/`max`
    as properties is the version of this that silently does nothing and leaves the node
    clamping to its defaults, so both are wired from constants and both are recorded.
    """
    c = node(m, unreal.MaterialExpressionClamp, x, y)
    link(rec, src, "", c, IN_1, tag + ".in")
    link(rec, kf(m, 0.0, x - 180, y + 70), "", c, IN_MIN, tag + ".min")
    link(rec, kf(m, 1.0, x - 180, y + 130), "", c, IN_MAX, tag + ".max")
    return c


def mul(m, rec, a, b, x, y, tag):
    n = node(m, unreal.MaterialExpressionMultiply, x, y)
    link(rec, a, "", n, IN_A, tag + ".A")
    link(rec, b, "", n, IN_B, tag + ".B")
    return n


def mulk(m, rec, a, k, x, y, tag):
    return mul(m, rec, a, kf(m, k, x - 180, y + 70), x, y, tag)


def addk(m, rec, a, k, x, y, tag):
    n = node(m, unreal.MaterialExpressionAdd, x, y)
    link(rec, a, "", n, IN_A, tag + ".A")
    link(rec, kf(m, k, x - 180, y + 70), "", n, IN_B, tag + ".B")
    return n


def lerp(m, rec, a, b, alpha, x, y, tag):
    n = node(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    link(rec, a, "", n, IN_A, tag + ".A")
    link(rec, b, "", n, IN_B, tag + ".B")
    link(rec, alpha, "", n, IN_ALPHA, tag + ".Alpha")
    return n


def remap(m, rec, src, k, b, x, y, tag):
    """saturate(src * k + b) -- the ramp that shapes every mask in these two graphs."""
    return saturate(m, rec, addk(m, rec, mulk(m, rec, src, k, x, y, tag + ".mul"),
                                 b, x + 190, y, tag + ".add"),
                    x + 380, y, tag + ".sat")


def frac_of(m, rec, src, k, x, y, tag):
    """
    frac(src * k) -- a decorrelated draw from one PerInstanceRandom.

    3.7 and 7.13 are not multiples of one another, so frac(3.7*r) and frac(7.13*r) do not walk
    together: a crown that draws the yellow-olive palette is no more likely to also draw the
    bright end of the value range. Two correlated draws would read as one variable and put the
    canopy back to a single axis of variation.
    """
    f = node(m, unreal.MaterialExpressionFrac, x + 190, y)
    link(rec, mulk(m, rec, src, k, x, y, tag + ".mul"), "", f, IN_1, tag + ".frac")
    return f


def normal_ws(m, rec, x, y, tag):
    """
    World-space shading normal.

    VertexNormalWS is preferred over PixelNormalWS: TreeProto builds a disc's top fan and its
    bottom fan as SEPARATE front-facing triangles with opposite normals (see Disc(), which
    winds centreTop and centreBot the other way round), so the up/down split these graphs key
    off is already in the vertex normals and does not need the two-sided flip. The class name
    is looked up rather than assumed, and the miss is recorded, because a graph that silently
    loses its normal loses every form term at once and just renders flat.
    """
    for name in ("MaterialExpressionVertexNormalWS", "MaterialExpressionPixelNormalWS"):
        cls = getattr(unreal, name, None)
        if cls is not None:
            rec[tag] = "ok(%s)" % name
            return node(m, cls, x, y)
    rec[tag] = "FAILED: no VertexNormalWS or PixelNormalWS class"
    res["errors"].append("no world-normal expression class - foliage form terms are dead")
    return None


def normal_up(m, rec, nrm, x, y, tag):
    """N.z -- +1 on lobe tops, 0 on flanks, -1 on the flat shelf under a crown."""
    n = node(m, unreal.MaterialExpressionComponentMask, x, y)
    # r/g/b/a are set one at a time. A dict passed as a single property does not bind, and a
    # mask that quietly stayed on its default channels returns N.x, which is a sun-bearing
    # term dressed up as an up-term -- wrong in a way that still looks like shading.
    for ch, on in (("r", False), ("g", False), ("b", True), ("a", False)):
        prop(rec, n, tag, **{ch: on})
    link(rec, nrm, "", n, IN_1, tag + ".in")
    return n


def sun_dot(m, rec, nrm, sunv, x, y, tag):
    """saturate(dot(N, toSun)) -- 1 where a face points straight at the sun, 0 on the shade side."""
    d = node(m, unreal.MaterialExpressionDotProduct, x, y)
    link(rec, nrm, "", d, IN_A, tag + ".A")
    link(rec, sunv, "", d, IN_B, tag + ".B")
    return saturate(m, rec, d, x + 190, y, tag + ".sat")


def trunk_mask(m, rec, vc, x, y, tag):
    """
    1 on wood, 0 on foliage, read out of the vertex colour TreeProto already writes.

    TreeProto.cs paints trunks warm -- pine (0.34, 0.26, 0.19), palm (0.40, 0.33, 0.24), both
    R > G -- and every foliage vertex green: pine leaf (0.24, 0.40, 0.19), palm frond
    (0.26, 0.44, 0.20), ledge shrub (0.28, 0.42, 0.22), all G > R. So saturate((R - G) * 24)
    is 1 on wood and exactly 0 on leaf.

    The x24 is sized to hold whether the importer delivered those bytes as sRGB or as linear:
    sRGB pine trunk (0.340 - 0.260) * 24 = 1.92; linear (0.0953 - 0.0529) * 24 = 1.02. Both
    clamp to 1, and both foliage cases are negative and clamp to 0 either way.

    This is the reason the vertex colour is not simply thrown away. canopy.md's delta item 2
    is right that MULTIPLYING by it is wrong -- leaf (0.24, 0.40, 0.19) has G at 1.67x R and
    was pushing the canopy to hue 120-135 when the reference lit canopy is olive at hue 60-90
    with R ~= G -- but the R-vs-G ORDERING in it is the only per-vertex signal on these meshes
    that says trunk. Discarding the multiply and keeping the ordering gets both.
    """
    r = node(m, unreal.MaterialExpressionComponentMask, x, y)
    for ch, on in (("r", True), ("g", False), ("b", False), ("a", False)):
        prop(rec, r, tag + ".r", **{ch: on})
    link(rec, vc, "", r, IN_1, tag + ".r.in")
    g = node(m, unreal.MaterialExpressionComponentMask, x, y + 130)
    for ch, on in (("r", False), ("g", True), ("b", False), ("a", False)):
        prop(rec, g, tag + ".g", **{ch: on})
    link(rec, vc, "", g, IN_1, tag + ".g.in")
    sub = node(m, unreal.MaterialExpressionSubtract, x + 190, y + 40)
    link(rec, r, "", sub, IN_A, tag + ".sub.A")
    link(rec, g, "", sub, IN_B, tag + ".sub.B")
    return remap(m, rec, sub, 24.0, 0.0, x + 380, y + 40, tag + ".ramp")


def look_tunables():
    """
    The same file build_level.py lights the scene from, read the same way (file wins).

    Defaults here are build_level.py's own code defaults, so the fallback agrees with it if
    the json is ever absent. It is read rather than copied because build_level.py records a
    session lost to exactly this: sun_intensity was edited in code across three render cycles
    while look_tunables.json quietly held the old value, and every conclusion drawn from those
    frames was drawn about a scene nobody had changed.
    """
    d = {"sun_elevation_override": 64.0, "sun_bearing_override": 148.0}
    p = os.path.join(HERE, "look_tunables.json")
    if os.path.isfile(p):
        try:
            with open(p) as fh:
                d.update(json.load(fh))
        except Exception as exc:
            res["errors"].append("look_tunables: %s" % exc)
    return d


def sun_toward_vector():
    """
    Unit vector pointing TOWARD the sun, in Unreal world space.

    Rebuilt from the two numbers build_level.light_rig() actually aims the DirectionalLight
    with, so the rim-flash term below cannot drift away from the light that has to justify it:

        pitch = -elevation
        yaw   = bearing + 90        (the Unity-bearing -> Unreal-yaw mapping build_level.py
                                     documents at length; a Unity bearing B puts the sun at
                                     horizontal (sin B, cos B), and UE_Y = -Unity_z turns that
                                     into a travel vector whose atan2 is B + 90, not B)
        travel = (cos p * cos y, cos p * sin y, sin p)      -- the way light MOVES
        toSun  = -travel

    Worked through with the value the file held while this was written (elevation 56,
    bearing 65 -> pitch -56, yaw 155):
        travel = (0.5592 * -0.9063, 0.5592 * 0.4226, -0.8290) = (-0.5068, 0.2363, -0.8290)
        toSun  = (0.5068, -0.2363, 0.8290),  |toSun| = 1.000

    That number is an EXAMPLE, not the contract. The elevation moved 46 -> 56 between two
    readings of the file during this very change, which is the case for computing it here
    instead of pasting it: the live values and the resulting vector are recorded into
    res["sun_toward"] on every run, so the frame can be checked against the light that lit it.
    """
    t = look_tunables()
    elev = float(t.get("sun_elevation_override") or 64.0)
    bearing = float(t.get("sun_bearing_override") or 148.0)
    p = math.radians(-elev)
    y = math.radians(bearing + 90.0)
    travel = (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))
    to_sun = tuple(round(-v, 5) for v in travel)
    res["sun_toward"] = {"elevation": elev, "bearing": bearing, "vector": list(to_sun),
                         "length": round(sum(v * v for v in to_sun) ** 0.5, 4)}
    return to_sun


def finish(m, path, label, rec):
    """
    Recompile, save, and record the two things that prove the graph is real: whether every
    connection took, and the shader instruction count.

    The instruction count is the gate that belongs with this change (house rule: ship the gate
    with the fix). These are FORWARD-shaded materials on PSVR2 over a canopy that fills half of
    one frame, so the cost of the Noise node and the three analytic terms has to be visible in
    a file rather than discovered on a headset.
    """
    try:
        mel.recompile_material(m)
        rec["recompile"] = "ok"
    except Exception as exc:
        rec["recompile"] = "FAILED: %s" % str(exc)[:140]
    try:
        stats_fn = getattr(mel, "get_statistics", None)
        if stats_fn is not None:
            st = stats_fn(m)
            rec["statistics"] = {
                "pixel_shader_instructions": int(st.get_editor_property("num_pixel_shader_instructions")),
                "vertex_shader_instructions": int(st.get_editor_property("num_vertex_shader_instructions")),
                "samplers": int(st.get_editor_property("num_samplers")),
            }
    except Exception as exc:
        rec["statistics"] = "unavailable: %s" % str(exc)[:120]
    unreal.EditorAssetLibrary.save_asset(path)
    # "notes." keys are deliberate prose (things recorded as NOT done); everything else that
    # is a string is a wiring or property outcome and must read "ok...".
    bad = [k for k, v in rec.items()
           if isinstance(v, str) and not v.startswith("ok") and not k.startswith("notes.")]
    rec["all_wired"] = not bad
    if bad:
        res["errors"].append("%s: %d graph steps did not take: %s" % (label, len(bad), bad[:8]))
    res["applied"][label] = rec
    return m


def add_limestone_emissive(mat_path, colour, amount, label):
    """The ONE owner of the limestone's Emissive: skyVis fill + pool bounce, summed.

    Blocker-plan F3, amended after adversarial review. The first attempt wired the pool
    bounce in make_materials.py and this script's add_bounce() then REPLACED the Emissive
    connection wholesale -- the term built, compiled, and contributed zero pixels, the exact
    generated-but-never-sampled class TRAPS documents three times. Whoever connects a material
    property LAST owns it; this script runs last, so both terms live here.

    Term 1 -- skyVis fill (the pre-existing behaviour, unchanged):
        colour * (1 - vertexAlpha) * amount        vertexAlpha = baked sky visibility

    Term 2 -- pool bounce. The cove wall is ambient-dominated (measured: sun +70% moved it
    +11%; a 76-degree sun strikes the near-vertical, overhanging wall at cos <= 0.24). What
    lights such a wall in the world is bounce off the turquoise pool and white sand, which a
    forward renderer without GI does not have; ideal-02's wall_shade region measures 117.4
    luma and WARM rgb(130,116,95) -- painted bounce. The term MULTIPLIES the material's own
    base-colour chain (fetched via get_material_property_input_node), so bedding, karst and
    hue variance scale UP with the boost -- the exact opposite of the shadowless practical
    that was tried and parked (it washed texture 3.95 -> 0.70 and drove lit R-G to -12).

        base_colour * BOUNCE_TINT * k * radial * height * facing

      radial  saturate((170 - r_m) / 80). Full strength across the whole cove wall
              (r 48-62 m at the waterline; the first draft's (70-r)/30 read 0.27 AT THE WALL
              BASE, weakest exactly where the height term wants it strongest -- caught in
              review). Zero from 170 m out; the aerial's outer cliffs sit at r >= ~200.
      height  lerp(1.0, 0.35, saturate(z_m / 60)) -- strongest near the water.
      facing  0.5 - 0.5 * dot(normal_xy, radial_dir): pool-facing (inward normal) strongest,
              flanks still get diffuse bounce.
      k       cove_bounce_strength in look_tunables.json. The gate value computed at the
              wall base is echoed into the result JSON so a mis-derived constant is visible
              without a render.

    Watch lit:shade (1.25-2.10) when bracketing k: DECISIONS 2026-08-31 records a formless
    wall at 1.04 when emissive supplied 86 percent of the light. Halve k once if it exits
    band, then park.
    """
    m = unreal.EditorAssetLibrary.load_asset(mat_path)
    if m is None:
        res["errors"].append("no material " + mat_path)
        return False

    conns = {}

    def wire(a, aout, b, bin_, tag):
        r_ = bool(mel.connect_material_expressions(a, aout, b, bin_))
        conns[tag] = r_
        return r_

    # ---- term 1: skyVis fill ------------------------------------------------------------
    vc = node(m, unreal.MaterialExpressionVertexColor, -1500, 900)
    inv = node(m, unreal.MaterialExpressionOneMinus, -1300, 940)
    wire(vc, "A", inv, "", "vertexAlpha->oneMinus")
    col = node(m, unreal.MaterialExpressionConstant3Vector, -1300, 1060)
    col.set_editor_property("constant", unreal.LinearColor(colour[0], colour[1], colour[2], 1.0))
    amt = node(m, unreal.MaterialExpressionConstant, -1300, 1160)
    amt.set_editor_property("r", float(amount))
    m1 = node(m, unreal.MaterialExpressionMultiply, -1080, 1000)
    wire(col, "", m1, "A", "colour->mul1.A")
    wire(inv, "", m1, "B", "oneMinus->mul1.B")
    m2 = node(m, unreal.MaterialExpressionMultiply, -880, 1020)
    wire(m1, "", m2, "A", "mul1->mul2.A")
    wire(amt, "", m2, "B", "amount->mul2.B")

    # ---- term 2: pool bounce ------------------------------------------------------------
    BOUNCE_TINT = (1.00, 0.92, 0.78)
    R_FULL_M, R_ZERO_M = 90.0, 170.0
    # TOP_FRACTION 0.35 -> 0.50 and the facing floor 0.5 -> 0.7 (below), calibrated from the
    # k bracket: the shade FLANK rises at roughly half the head wall's rate (facing 0.5 vs
    # ~1.0, plus the height falloff over the tall flank box), so k alone cannot close
    # wall_shade without pushing wall_lit past its band ceiling. Bounce off a whole pool is
    # very diffuse; a high floor is the physical reading too.
    TOP_M, TOP_FRACTION = 60.0, 0.50
    k = 0.0
    try:
        tp = os.path.join(HERE, "look_tunables.json")
        if os.path.isfile(tp):
            with open(tp) as fh:
                k = float(json.load(fh).get("cove_bounce_strength", 0.0))
    except Exception as e:
        res["errors"].append("cove_bounce_strength unreadable: %s" % str(e)[:80])

    pool = None
    if k > 1e-4:
        base = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
        if base is None:
            res["errors"].append("%s: base colour input empty, pool bounce skipped" % label)
        else:
            wp = node(m, unreal.MaterialExpressionWorldPosition, -1500, 1300)
            xy = node(m, unreal.MaterialExpressionComponentMask, -1360, 1300)
            for ch, on in (("r", True), ("g", True), ("b", False), ("a", False)):
                xy.set_editor_property(ch, on)
            wire(wp, "", xy, "", "wp->xy")
            xym = node(m, unreal.MaterialExpressionMultiply, -1240, 1300)
            cmk = node(m, unreal.MaterialExpressionConstant, -1360, 1380)
            cmk.set_editor_property("r", 0.01)
            wire(xy, "", xym, "A", "xy->m.A")
            wire(cmk, "", xym, "B", "cm2m->m.B")
            rlen = node(m, unreal.MaterialExpressionLength, -1120, 1300)
            wire(xym, "", rlen, "", "xy_m->len")
            rsub = node(m, unreal.MaterialExpressionSubtract, -1000, 1300)
            rz = node(m, unreal.MaterialExpressionConstant, -1120, 1380)
            rz.set_editor_property("r", R_ZERO_M)
            wire(rz, "", rsub, "A", "Rzero->sub.A")
            wire(rlen, "", rsub, "B", "r->sub.B")
            rdiv = node(m, unreal.MaterialExpressionDivide, -880, 1300)
            rspan = node(m, unreal.MaterialExpressionConstant, -1000, 1380)
            rspan.set_editor_property("r", max(1e-3, R_ZERO_M - R_FULL_M))
            wire(rsub, "", rdiv, "A", "sub->div.A")
            wire(rspan, "", rdiv, "B", "span->div.B")
            radial = node(m, unreal.MaterialExpressionSaturate, -760, 1300)
            wire(rdiv, "", radial, "", "div->radial")

            wpz = node(m, unreal.MaterialExpressionComponentMask, -1360, 1500)
            for ch, on in (("r", False), ("g", False), ("b", True), ("a", False)):
                wpz.set_editor_property(ch, on)
            wire(wp, "", wpz, "", "wp->z")
            zm = node(m, unreal.MaterialExpressionMultiply, -1240, 1500)
            zk = node(m, unreal.MaterialExpressionConstant, -1360, 1580)
            zk.set_editor_property("r", 0.01 / TOP_M)
            wire(wpz, "", zm, "A", "z->m.A")
            wire(zk, "", zm, "B", "1overtop->m.B")
            zs = node(m, unreal.MaterialExpressionSaturate, -1120, 1500)
            wire(zm, "", zs, "", "znorm->sat")
            hone = node(m, unreal.MaterialExpressionConstant, -1120, 1580)
            hone.set_editor_property("r", 1.0)
            htop = node(m, unreal.MaterialExpressionConstant, -1120, 1640)
            htop.set_editor_property("r", TOP_FRACTION)
            hfall = node(m, unreal.MaterialExpressionLinearInterpolate, -1000, 1520)
            wire(hone, "", hfall, "A", "one->h.A")
            wire(htop, "", hfall, "B", "top->h.B")
            wire(zs, "", hfall, "Alpha", "zsat->h.Alpha")

            nrm = node(m, unreal.MaterialExpressionVertexNormalWS, -1500, 1700)
            nxy = node(m, unreal.MaterialExpressionComponentMask, -1360, 1700)
            for ch, on in (("r", True), ("g", True), ("b", False), ("a", False)):
                nxy.set_editor_property(ch, on)
            wire(nrm, "", nxy, "", "n->xy")
            dout = node(m, unreal.MaterialExpressionNormalize, -1240, 1760)
            wire(xy, "", dout, "", "xy->dir")
            fdot = node(m, unreal.MaterialExpressionDotProduct, -1120, 1720)
            wire(nxy, "", fdot, "A", "nxy->dot.A")
            wire(dout, "", fdot, "B", "dir->dot.B")
            fmul = node(m, unreal.MaterialExpressionMultiply, -1000, 1720)
            fneg = node(m, unreal.MaterialExpressionConstant, -1120, 1800)
            # +0.15 / 0.85: facing = 0.85 + 0.15*dot -- FLANKS (dot ~0) get 0.85, the
            # pool-facing head wall (dot ~-1) gets 0.70. Deliberately inverted from the first
            # draft: the head wall already receives the bearing-200 sun directly, the flanks
            # receive only bounce, and the k=4.5 overshoot proved the closed-form arithmetic
            # (pool = albedo x tint x k x radial x height x facing) now tracks the render, so
            # the two faces can be placed in their bands independently.
            # Third and final facing calibration, from the measured k-response (see the k
            # bracket in breadth-first-state): head 0.70 keeps the sun-facing wall inside the
            # brighter-face band; flank 0.55 puts the side walls in the dimmer band and opens
            # the pair ratio toward ideal-02's 1.55.
            fneg.set_editor_property("r", -0.21)
            wire(fdot, "", fmul, "A", "dot->fm.A")
            wire(fneg, "", fmul, "B", "neghalf->fm.B")
            facing = node(m, unreal.MaterialExpressionAdd, -880, 1720)
            fbias = node(m, unreal.MaterialExpressionConstant, -1000, 1800)
            fbias.set_editor_property("r", 0.53)
            wire(fmul, "", facing, "A", "fm->f.A")
            wire(fbias, "", facing, "B", "half->f.B")

            kc = node(m, unreal.MaterialExpressionConstant, -760, 1440)
            kc.set_editor_property("r", k)
            f1 = node(m, unreal.MaterialExpressionMultiply, -640, 1360)
            wire(radial, "", f1, "A", "radial->f1.A")
            wire(kc, "", f1, "B", "k->f1.B")
            f2 = node(m, unreal.MaterialExpressionMultiply, -520, 1420)
            wire(f1, "", f2, "A", "f1->f2.A")
            wire(hfall, "", f2, "B", "h->f2.B")
            field = node(m, unreal.MaterialExpressionMultiply, -400, 1500)
            wire(f2, "", field, "A", "f2->field.A")
            wire(facing, "", field, "B", "facing->field.B")

            tint = node(m, unreal.MaterialExpressionConstant3Vector, -640, 1600)
            tint.set_editor_property(
                "constant", unreal.LinearColor(BOUNCE_TINT[0], BOUNCE_TINT[1], BOUNCE_TINT[2], 1.0))
            p1 = node(m, unreal.MaterialExpressionMultiply, -400, 1620)
            wire(base, "", p1, "A", "base->p1.A")
            wire(tint, "", p1, "B", "tint->p1.B")
            pool = node(m, unreal.MaterialExpressionMultiply, -280, 1560)
            wire(p1, "", pool, "A", "p1->pool.A")
            wire(field, "", pool, "B", "field->pool.B")

    if pool is not None:
        total = node(m, unreal.MaterialExpressionAdd, -160, 1200)
        wire(m2, "", total, "A", "skyvis->total.A")
        wire(pool, "", total, "B", "pool->total.B")
    else:
        total = m2

    ok = mel.connect_material_property(total, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(mat_path)
    res["applied"][label] = {
        "emissive": bool(ok), "colour": colour, "amount": amount,
        "pool_bounce": {"strength": k, "tint": list(BOUNCE_TINT),
                        "r_full_m": R_FULL_M, "r_zero_m": R_ZERO_M,
                        "top_m": TOP_M, "top_fraction": TOP_FRACTION,
                        "gate_at_wall_base_r62": round(
                            min(1.0, max(0.0, (R_ZERO_M - 62.0) / (R_ZERO_M - R_FULL_M))), 3),
                        "active": pool is not None},
        "connections": conns, "all_wired": all(conns.values())}
    if not all(conns.values()):
        res["errors"].append("%s: some emissive connections failed: %s" % (label, conns))
    return bool(ok)


def add_bounce(mat_path, colour, amount, label):
    """Add `colour * (1 - vertexAlpha) * amount` into the material's Emissive input."""
    m = unreal.EditorAssetLibrary.load_asset(mat_path)
    if m is None:
        res["errors"].append("no material " + mat_path)
        return False

    # Connection results are RECORDED, not assumed. connect_material_expressions returns a
    # bool rather than raising, so a mis-named pin fails silently and the material still
    # compiles -- just with a dangling input that defaults to zero. A Subtract whose "A" input
    # never connected computes 0 - alpha, which clamps to black and looks exactly like a
    # bounce term that is simply too weak.
    conns = {}

    def wire(a, aout, b, bin_, tag):
        r_ = bool(mel.connect_material_expressions(a, aout, b, bin_))
        conns[tag] = r_
        return r_

    vc = node(m, unreal.MaterialExpressionVertexColor, -1500, 900)
    # OneMinus takes a single input, so there is no A/B order to get backwards.
    inv = node(m, unreal.MaterialExpressionOneMinus, -1300, 940)
    wire(vc, "A", inv, "", "vertexAlpha->oneMinus")

    col = node(m, unreal.MaterialExpressionConstant3Vector, -1300, 1060)
    col.set_editor_property("constant", unreal.LinearColor(colour[0], colour[1], colour[2], 1.0))

    amt = node(m, unreal.MaterialExpressionConstant, -1300, 1160)
    amt.set_editor_property("r", float(amount))

    m1 = node(m, unreal.MaterialExpressionMultiply, -1080, 1000)
    wire(col, "", m1, "A", "colour->mul1.A")
    wire(inv, "", m1, "B", "oneMinus->mul1.B")

    m2 = node(m, unreal.MaterialExpressionMultiply, -880, 1020)
    wire(m1, "", m2, "A", "mul1->mul2.A")
    wire(amt, "", m2, "B", "amount->mul2.B")

    ok = mel.connect_material_property(m2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(mat_path)
    res["applied"][label] = {"emissive": bool(ok), "colour": colour, "amount": amount,
                             "connections": conns,
                             "all_wired": all(conns.values())}
    if not all(conns.values()):
        res["errors"].append("%s: some bounce connections failed: %s" % (label, conns))
    return bool(ok)


def floor_ao(mat_path, ao_floor, power, label):
    """
    Re-map the ambient-occlusion input to `lerp(ao_floor, 1, pow(skyVis, power))`.

    Sky visibility inside the pothole measures about 0.048 -- the shaft model working exactly
    as designed, and correct: a point twenty metres under an overhang really can barely see
    the sky. Fed straight into AO as pow(skyVis, 0.5) that is a 78% cut, and the cove interior
    renders near-black.

    The reference frames are not physical renders. Their cove interior is plainly lit, so the
    ambient term needs a FLOOR: the darkest rock still gets `ao_floor` of the fill, and the
    relative ordering -- crown bright, undercut dark -- is preserved above it. This is a
    deliberate departure from the physical model, in the direction the reference shows, and it
    is one number rather than a hand-painted light.
    """
    m = unreal.EditorAssetLibrary.load_asset(mat_path)
    if m is None:
        res["errors"].append("no material " + mat_path)
        return False

    vc = node(m, unreal.MaterialExpressionVertexColor, -1500, 1400)
    pw = node(m, unreal.MaterialExpressionPower, -1280, 1400)
    ex = node(m, unreal.MaterialExpressionConstant, -1500, 1520)
    ex.set_editor_property("r", float(power))
    mel.connect_material_expressions(vc, "A", pw, "Base")
    mel.connect_material_expressions(ex, "", pw, "Exp")

    lo = node(m, unreal.MaterialExpressionConstant, -1280, 1520)
    lo.set_editor_property("r", float(ao_floor))
    hi = node(m, unreal.MaterialExpressionConstant, -1280, 1600)
    hi.set_editor_property("r", 1.0)

    lp = node(m, unreal.MaterialExpressionLinearInterpolate, -1060, 1460)
    mel.connect_material_expressions(lo, "", lp, "A")
    mel.connect_material_expressions(hi, "", lp, "B")
    mel.connect_material_expressions(pw, "", lp, "Alpha")

    ok = mel.connect_material_property(lp, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(mat_path)
    res["applied"][label + "_ao"] = {"connected": bool(ok), "floor": ao_floor, "power": power}
    return bool(ok)


def build_canopy():
    """
    A foliage material.

    The canopy was falling back to the forest-floor material and rendering near-black: a
    ground albedo lit only by blue sky, seen from below. Foliage needs its own treatment --
    lighter, greener, two-sided, and with some backlit translucency, because a leaf mass that
    blocks all light reads as a hole rather than as a tree.

    WHAT THIS GRAPH IS NOW FOR (docs/look/canopy.md)
        The analyst's signature-cue list says the forest fails on four things, and three of
        them are this material's to fix:

          * "Olive, not green". Lit reference canopy is hue 60-90 with R ~= G, sampled
            #4c5225 RGB(76,82,37). Our crowns sample #1b3420 RGB(27,52,32) -- G at 1.9x R,
            hue ~130. The previous graph knew this in a comment and still shipped the wrong
            colour, because colA was multiplied by the vertex colour, and TreeProto's leaf
            vertex colour is (0.24, 0.40, 0.19): a 1.67:1 green that put the hue back.
          * "Per-crown identity steps". Neighbouring reference crowns differ x3 in luma and
            40 degrees in hue, ~40% mid-olive / 25% yellow-olive / 20% grey-sage / 15% dark.
            A two-colour lerp cannot make steps; it makes a continuum, which is why the old
            PerInstanceRandom variation still read as one carpet.
          * "Lobed umbrellas separated by black wedges" -- lit tuft / dark crease alternation
            with the crease at 1/3 to 1/10 of the tuft. The lobed GEOMETRY is a Unity-side
            job (canopy.md item 1), but the shading half of it is here: nothing in the old
            graph varied across a single crown at all, so every instance was lit flat and the
            only structure in the frame came from disc silhouettes.

        Four decorrelated scales of variation are stacked here so no single frequency can be
        read off the frame (TRAPS D1: aperiodic spacing is not sufficient, the EXPRESSION has
        to vary too): a 3-step per-crown palette, a per-crown value draw, a 2-octave world
        mottle at 8 m and 4 m, and a per-face form term.
    """
    path = MAT + "/M_Island_Canopy"
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Island_Canopy", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)

    rec = {}
    for p_, v_ in (("two_sided", True),
                   ("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)):
        prop(rec, m, "material", **{p_: v_})

    # ---------------------------------------------------------------- per-crown palette
    #
    # ONE TRANSFORM takes canopy.md's sampled sRGB crown colours to albedo:
    #
    #     albedo = linear(sample) * K,   K = (1.937, 1.718, 2.432)
    #
    # K is not invented. It is the per-channel ratio that carries the mid-olive sample
    # #4c5225 -> linear (0.07227, 0.08438, 0.01850) onto canopy.md implementation item 2's
    # concrete albedo target (0.140, 0.145, 0.045), and that target is independently
    # reproducible from the render itself:
    #
    #     the current canopy measures rgb(27,52,32) sRGB = linear G 0.0359, off an effective
    #     albedo of colA.g * vc.g * lift = 0.152 * 0.40 * 1.30 = 0.0790, so this scene's
    #     albedo -> pixel transfer on foliage is ~0.45;
    #     the chain below costs another ~0.92 on a median crown (value draw median 0.95 x
    #     mottle mean ~0.97 x form 1.0 on a lobe top);
    #     so palette.g = target.g / (0.45 * 0.92), and for the reference's MEDIAN crown
    #     #3c421a RGB(60,66,26) -> linear g 0.0533 that is 0.129 against the spec's 0.145.
    #
    # Two derivations landing inside 10% of each other is the reason to trust the number.
    #
    # R and B are lifted MORE than G (1.94 and 2.43 against 1.72) and that is the entire hue
    # correction: it drags R up to ~0.97 of G, which is the reference's olive with R ~= G
    # against our render's G >= 2R, and it keeps enough B that a crease in shadow stays
    # green-black rather than going grey (feature 2: "hue stays green (never grey)").
    K = (1.937, 1.718, 2.432)

    def albedo(r255, g255, b255):
        s = lin(r255, g255, b255)
        return tuple(round(s[i] * K[i], 4) for i in range(3))

    P_YELLOW = albedo(92, 98, 35)     # #5c6223 olive-yellow  -> (0.2073, 0.2098, 0.0409)
    P_OLIVE  = albedo(76, 82, 37)     # #4c5225 mid olive     -> (0.1400, 0.1450, 0.0450)
    P_SAGE   = albedo(72, 85, 57)     # #485539 grey-green    -> (0.1255, 0.1561, 0.0995)
    P_TRUNK  = lin(104, 91, 79)       # #685b4f lit trunk     -> (0.1384, 0.1046, 0.0782)
    P_RIM    = lin(126, 130, 44)      # #7e822c rim flash     -> (0.2086, 0.2232, 0.0252)
    rec["palette"] = {"yellow": list(P_YELLOW), "olive": list(P_OLIVE), "sage": list(P_SAGE),
                      "trunk": list(P_TRUNK), "rim": list(P_RIM)}

    pir = node(m, unreal.MaterialExpressionPerInstanceRandom, -2500, -240)

    # THREE STEPS, not a two-colour lerp. canopy.md signature cue 3: "each crown holds ONE
    # identity across its lobes, and neighbouring crowns differ by whole steps in both hue
    # (60-100) and luma (x3 range)". frac(PIR * 3.7) is cut at 0.28 and 0.72 with a hard
    # x30 ramp (a ~3% wide crossover, so almost every crown lands cleanly in one class),
    # giving 28% yellow-olive / 44% mid-olive / 28% grey-sage against the sampled
    # 25 / 40 / 20 (+15% dark, which comes from the value draw below rather than from a
    # fourth colour).
    t = frac_of(m, rec, pir, 3.7, -2320, -240, "pal.t")
    s1 = remap(m, rec, t, 30.0, -8.40, -1940, -320, "pal.step1")   # 30*(t-0.28)
    s2 = remap(m, rec, t, 30.0, -21.60, -1940, -100, "pal.step2")  # 30*(t-0.72)
    crown = lerp(m, rec, lerp(m, rec, kc(m, P_YELLOW, -1500, -420),
                              kc(m, P_OLIVE, -1500, -340), s1, -1320, -400, "pal.mixA"),
                 kc(m, P_SAGE, -1500, -260), s2, -1130, -360, "pal.mixB")

    # VALUE, widened 0.82..1.30 -> 0.55..1.35. The old range could not produce a dark crown,
    # and canopy.md is explicit that the darks carry the read: "The dark crowns matter as much
    # as the bright ones: they are what makes the bright ones read as sunlit." At 0.55 a
    # mid-olive crown lands near #161c14 RGB(22,28,20), which is the sampled near-black crown.
    # 7.13 against the palette's 3.7 keeps the two draws decorrelated, so hue and value step
    # independently rather than as one variable.
    val = lerp(m, rec, kf(m, 0.55, -1940, 120), kf(m, 1.35, -1940, 180),
               frac_of(m, rec, pir, 7.13, -2320, 60, "val.f"), -1750, 140, "val.lerp")
    tone = mul(m, rec, crown, val, -950, -200, "tone")

    # ---------------------------------------------------------------- wood vs foliage
    vc = node(m, unreal.MaterialExpressionVertexColor, -2500, 560)
    trunkm = trunk_mask(m, rec, vc, -2320, 520, "trunk.mask")
    body = lerp(m, rec, tone, kc(m, P_TRUNK, -950, 20), trunkm, -760, -140, "body")

    # ---------------------------------------------------------------- form: the wedge term
    #
    # canopy.md feature 2 -- the black creases BETWEEN lobes and the flat dark shelf UNDER
    # each umbrella -- is "what separates crowns from carpet", and there was nothing standing
    # in for it. Sampled wedge #152111 RGB(21,33,17) against lit top #4c5225 RGB(76,82,37):
    # the crease is 1/3 to 1/10 of the tuft.
    #
    # N.z does it with two nodes and no texture. TreeProto's Disc() builds the top fan and the
    # bottom fan as separate triangles wound opposite ways, so after RecalculateNormals a
    # crown already carries +1 on its lit tops, ~0 on the ragged rim, -1 on the shelf beneath.
    #     saturate(N.z * 0.90 + 0.35)  ->  top 1.00, flank 0.35, underside 0.00
    #     lerp(0.32, 1.0, that)        ->  top 1.00, flank 0.51, underside 0.32
    # so top:crease is 3.1:1 before the mottle, against canopy.md item 4's stated target of
    # 3:1, and 5.8:1 at the mottle's low end -- inside feature 2's 3:1..10:1 band.
    nrm = normal_ws(m, rec, -2500, 300, "normal.class")
    form = kf(m, 1.0, -1130, 300)
    if nrm is not None:
        form = lerp(m, rec, kf(m, 0.32, -1320, 240), kf(m, 1.0, -1320, 300),
                    remap(m, rec, normal_up(m, rec, nrm, -2320, 300, "form.nz"),
                          0.90, 0.35, -2130, 300, "form.ramp"),
                    -1130, 280, "form.lerp")

    # SKY-VISIBILITY HOOK, and it is INERT TODAY -- recorded so nobody reads it as done.
    # The island meshes carry baked sky visibility in vertex alpha and M_Island_Limestone's
    # floor_ao() above uses it. The TREE prototypes do not: TreeProto.cs writes every vertex
    # with a literal alpha of 1 (`new Color(0.24f, 0.40f, 0.19f, 1f)` and its four siblings),
    # so this lerp evaluates to exactly 1.0 and changes nothing. It is wired anyway because
    # canopy.md item 4 asks for the bake and it is a Unity-side change: the day TreeProto
    # writes crown-height or sky visibility into alpha, the under-crown skirt appears here
    # with no material cycle. Floor 0.45 so a fully occluded crown loses just over half.
    rec["notes.vertex_alpha_ao"] = "INERT: TreeProto.cs writes vertex alpha 1.0 on all protos"
    # Built by hand rather than through lerp(): the Alpha pin has to come off VertexColor's
    # "A" OUTPUT, and lerp() wires default outputs. VertexColor exposes "A"; add_bounce()
    # above already depends on that same pin.
    va = node(m, unreal.MaterialExpressionLinearInterpolate, -1130, 440)
    link(rec, kf(m, 0.45, -1320, 420), "", va, IN_A, "skyao.A")
    link(rec, kf(m, 1.0, -1320, 480), "", va, IN_B, "skyao.B")
    link(rec, vc, "A", va, IN_ALPHA, "skyao.Alpha")

    # ---------------------------------------------------------------- mottle
    #
    # Two octaves of world-space noise at 8 m and 4 m, multiplying value only.
    #
    # WHY NOT ONE FREQUENCY: the top item on the grading list is "is any procedural feature
    # running at ONE frequency". The palette steps at crown scale and the form term at face
    # scale; without something between them the canopy has a hole in its frequency spectrum
    # exactly where the reference has its loudest signal (lit tuft / dark crease alternation
    # at a 4-8 m beat).
    #
    # turbulence=True gives |fBm|, whose low tail is a network of thin dark CREASES between
    # rounded bright areas. That is the shape of the thing being faked, not just a value
    # jitter, and it also produces canopy.md feature 3's "darks clump slightly (shaded
    # colonies)" for free because the noise is world-space and crosses crown boundaries.
    #
    # Position is left UNCONNECTED on purpose: the node then reads ABSOLUTE WORLD POSITION in
    # centimetres, and wiring it explicitly is a connection this project has watched fail
    # silently. So `scale` is cycles per CENTIMETRE: 1/800 = 0.00125 puts the base octave at
    # 8 m and levels=2 adds a 4 m octave. levels stops at 2 because this is a FORWARD shaded
    # material on PSVR2 covering half the aerial frame; the instruction count is recorded in
    # bounce_result.json by finish() so the cost is visible without a headset.
    #
    # Range 0.72..1.34 with |fBm|'s mean near 0.4 of its span puts the mean at ~0.97, so it
    # does not quietly re-darken the palette that was just derived against a 0.92 chain.
    noi = node(m, unreal.MaterialExpressionNoise, -1130, 620)
    prop(rec, noi, "mottle", scale=0.00125, levels=2, output_min=0.72, output_max=1.34,
         turbulence=True)

    shade = mul(m, rec, mul(m, rec, form, va, -900, 340, "shade.formsky"), noi,
                -700, 400, "shade.mottle")
    litcol = mul(m, rec, body, shade, -520, 60, "albedo")

    # ---------------------------------------------------------------- sun-side rim flash
    #
    # canopy.md feature 4: rim and skyline crowns flash a saturated yellow-green on the
    # SUN-FACING EDGE ONLY -- #7e822c RGB(126,130,44) against the same trees' shaded cores at
    # #4e4a3d RGB(78,74,61), "2-3x the luma and ~2x the saturation with hue pushed from ~90
    # toward ~60", and explicitly "not an all-over lift".
    #
    # pow(saturate(dot(N, toSun)), 5) * 0.50 is that, and nothing else. At the sun elevation
    # the file currently holds (56) a flat lobe top scores sin(56)^5 = 0.39 -> a 20% push, a
    # face aimed squarely at the sun scores 1.0 -> 50%, and every normal on the shade side
    # scores 0. The narrow band the reference describes ("a 0.5-1.5 m band on the sun side")
    # is the pow doing the work: half strength is reached about 25 degrees off the sun, so it
    # lands on the sun-facing SHOULDER of a crown rather than washing the whole top.
    #
    # It does NOT need the CSV sky_vis gate canopy.md item 5 proposes. This is a BASE COLOUR
    # lerp, so an interior crown whose top happens to face the sun but sits in another crown's
    # shadow gets the yellow albedo and no light to show it with -- it stays dark. Only the
    # emissive could leak, and that is why the emissive share of this term is small.
    sun = kc(m, sun_toward_vector(), -2500, 760)
    flash = kf(m, 0.0, -900, 760)
    if nrm is not None:
        pw = node(m, unreal.MaterialExpressionPower, -1700, 760)
        link(rec, sun_dot(m, rec, nrm, sun, -2130, 760, "flash.dot"), "", pw, ["Base"],
             "flash.pow.Base")
        link(rec, kf(m, 5.0, -1880, 830), "", pw, ["Exp", "Exponent"], "flash.pow.Exp")
        # Wood does not flash: a chartreuse trunk is a wrong the eye finds instantly.
        leaf = node(m, unreal.MaterialExpressionOneMinus, -1500, 900)
        link(rec, trunkm, "", leaf, IN_1, "flash.leafmask")
        flash = mul(m, rec, mulk(m, rec, pw, 0.50, -1500, 760, "flash.amp"), leaf,
                    -1130, 800, "flash.leafgate")
    final = lerp(m, rec, litcol, kc(m, P_RIM, -700, 180), flash, -320, 100, "basecolor")
    rec["basecolor"] = "ok" if mel.connect_material_property(
        final, "", unreal.MaterialProperty.MP_BASE_COLOR) else "FAILED: base colour"

    # ---------------------------------------------------------------- emissive
    #
    # The flat emissive is CUT from (0.030, 0.040, 0.014) to (0.010, 0.013, 0.005) and the
    # difference is moved onto the sun-facing edge.
    #
    # An unlit, position-blind, direction-blind additive term over the whole canopy is exactly
    # the thing add_bounce()'s own comment above indicts for flattening a surface, and it is a
    # third of the reason the forest reads as one mat: it raised the black wedges the reference
    # keeps at luma 0.07-0.14 and it did it identically on every crown. What remains is only
    # enough to keep a fully shaded mass off pure black. The moved part rides `flash`, which is
    # canopy.md feature 4's actual claim -- needle transmission, "coloured light, not sheen" --
    # so it appears on skyline crowns and nowhere else.
    em = node(m, unreal.MaterialExpressionAdd, -320, 340)
    link(rec, kc(m, (0.010, 0.013, 0.005), -700, 300), "", em, IN_A, "emissive.flat")
    link(rec, mul(m, rec, kc(m, (0.030, 0.030, 0.004), -700, 420), flash, -520, 400,
                  "emissive.rim"), "", em, IN_B, "emissive.rim.in")
    rec["emissive"] = "ok" if mel.connect_material_property(
        em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR) else "FAILED: emissive"

    # canopy.md feature 1 pbr: "roughness ~0.85-0.95 -- no specular ping anywhere on the
    # canopy, the 'highlight' is purely diffuse top-lighting". Forward shading still computes
    # a specular lobe, so it is killed at the input rather than hidden behind roughness.
    rough = kf(m, 0.90, -320, 520)
    rec["roughness"] = "ok" if mel.connect_material_property(
        rough, "", unreal.MaterialProperty.MP_ROUGHNESS) else "FAILED: roughness"
    spec = kf(m, 0.02, -320, 600)
    rec["specular"] = "ok" if mel.connect_material_property(
        spec, "", unreal.MaterialProperty.MP_SPECULAR) else "FAILED: specular"

    finish(m, path, "canopy", rec)
    res["canopy_material"] = path
    return m


def build_ledge_foliage():
    """
    M_LedgeFoliage -- the wall plants, which until now shared the canopy material.

    docs/look/veg-ledge.md delta item 1 calls them "the worst single offender": sampled
    #2b381f RGB(43,56,31), #2c3920, #2e3b22 across three widely separated blobs -- "one
    constant olive with no per-instance hue/value spread, no shading gradient inside a blob,
    no silhouette break".

    The spec's signature cue 2 is the shape of the fix: TWO DISJOINT PALETTES BY SUN SIDE.
    The shaded right wall's ledge pines are almost achromatic with a blue-grey skylight lift,
    RGB(39,49,42) with B within 3-8 of G; the sunlit left wall's identical scrub is dry khaki,
    RGB(114,107,55) with B half of G. "The sun side never shows the blue-grey lift of the
    shade side -- the two palettes are disjoint."

    veg-ledge.md item 2 proposes driving that split from the CSV's per-row sky_vis through
    per-instance custom data. It is driven from dot(N, sunDir) instead, and that is a
    deliberate substitution, not a shortcut: sky_vis says how much sky a point can see, and it
    cannot say which way the plant FACES, which is the variable the reference's two palettes
    actually split on. It also needs no new plumbing through InstancedFoliageActor.add_instances
    (which takes transforms only -- custom data would mean reaching into the HISM component
    afterwards and trusting instance order to match row order). PerInstanceRandom jitters the
    crossover +/-0.12 so instances do not all switch together, which is what the spec's
    verification actually measures ("hue/value spread must exceed 20 RGB points between
    instances").
    """
    path = MAT + "/M_LedgeFoliage"
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_LedgeFoliage", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)

    rec = {}
    for p_, v_ in (("two_sided", True),
                   ("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT),
                   ("blend_mode", unreal.BlendMode.BLEND_MASKED),
                   ("opacity_mask_clip_value", 0.42)):
        prop(rec, m, "material", **{p_: v_})

    C_SHADE = lin(39, 49, 42)      # #27312a shaded ledge pine -> (0.02029, 0.03071, 0.02315)
    C_SUN   = lin(114, 107, 55)    # #726b37 sunlit wall scrub  -> (0.16827, 0.14703, 0.03820)
    C_TIP   = lin(183, 177, 58)    # #b7b13a grazed tip         -> (0.47353, 0.43966, 0.04231)
    C_TRUNK = lin(104, 91, 79)     # #685b4f sapling trunk      -> (0.13843, 0.10462, 0.07819)
    # veg-ledge.md item 2 rounds these to (0.024, 0.037, 0.028) and (0.17, 0.15, 0.05); the sun
    # value agrees to three places, and the shade value here is 18% darker than its rounding,
    # which is the direction feature 1 wants -- shaded plants must come out DARKER than the
    # rock behind them (shaded rock samples RGB(56,58,63)), not merely different from it.
    # Item 8's chartreuse target (0.5, 0.47, 0.05) likewise agrees with C_TIP to two places.
    rec["palette"] = {"shade": list(C_SHADE), "sun": list(C_SUN), "tip": list(C_TIP),
                      "trunk": list(C_TRUNK)}

    pir = node(m, unreal.MaterialExpressionPerInstanceRandom, -2500, -200)
    nrm = normal_ws(m, rec, -2500, 200, "normal.class")
    sun = kc(m, sun_toward_vector(), -2500, 380)

    # sun/shade split, with a per-instance crossover jitter of +/-0.12
    if nrm is not None:
        d = sun_dot(m, rec, nrm, sun, -2130, 200, "split.dot")
        jit = addk(m, rec, mulk(m, rec, frac_of(m, rec, pir, 4.91, -2500, -60, "split.j"),
                                0.24, -2130, -60, "split.jscale"),
                   -0.12, -1940, -60, "split.joff")
        dj = node(m, unreal.MaterialExpressionAdd, -1750, 120)
        link(rec, d, "", dj, IN_A, "split.sum.A")
        link(rec, jit, "", dj, IN_B, "split.sum.B")
        # x1.6 sharpens the crossover: a face ~20 degrees off the terminator is already fully
        # one palette or the other, which is what "the two palettes are disjoint" asks for.
        mix = saturate(m, rec, mulk(m, rec, dj, 1.6, -1560, 120, "split.gain"),
                       -1180, 120, "split.sat")
    else:
        mix = kf(m, 0.5, -1180, 120)
    base = lerp(m, rec, kc(m, C_SHADE, -1400, 260), kc(m, C_SUN, -1400, 340), mix,
                -1000, 280, "palette.split")

    # per-instance value, veg-ledge.md item 2's stated 0.7-1.3
    val = lerp(m, rec, kf(m, 0.70, -1750, 440), kf(m, 1.30, -1750, 500),
               frac_of(m, rec, pir, 7.13, -2130, 400, "val.f"), -1560, 460, "val.lerp")
    tone = mul(m, rec, base, val, -820, 300, "tone")

    # 36% of the ledge rows now instance TreeProto_Pine (see place_foliage.py) and a pine
    # sapling is a TRUNK plus tiers -- feature 1's "visible trunk, tiered branch tufts". Same
    # vertex-colour read as the canopy, same warm grey-brown.
    vc = node(m, unreal.MaterialExpressionVertexColor, -2500, 620)
    trunkm = trunk_mask(m, rec, vc, -2320, 580, "trunk.mask")
    body = lerp(m, rec, tone, kc(m, C_TRUNK, -820, 420), trunkm, -640, 340, "body")

    # form term, floor 0.38: feature 2's under-lip mats are "darker than any rock pixel in the
    # same band", sampled #162018 RGB(22,32,24) -> linear (0.00802, 0.01444, 0.00913).
    form = kf(m, 1.0, -1000, 620)
    if nrm is not None:
        form = lerp(m, rec, kf(m, 0.38, -1180, 580), kf(m, 1.0, -1180, 640),
                    remap(m, rec, normal_up(m, rec, nrm, -2320, 760, "form.nz"),
                          0.90, 0.35, -2130, 760, "form.ramp"),
                    -1000, 600, "form.lerp")
    shaded = mul(m, rec, body, form, -460, 400, "albedo")

    # ---------------------------------------------------------------- grazed-tip chartreuse
    #
    # veg-ledge.md feature 5, the one high-chroma vegetation event in the whole system: a bush
    # at the sunlit corner whose lit tips reach #b7b13a RGB(183,177,58) while its core stays
    # #2e2e1a RGB(46,46,26). The spec is emphatic about the mechanism -- "the tip glow is
    # translucency, not specular: it is MORE saturated than the lit core, which specular would
    # wash toward white" -- so it is done in base colour and a coloured emissive, with the
    # specular input pinned near zero.
    #
    # Fresnel picks the thin silhouette edges (item 8's "Fresnel-ish rim term"), the sun dot
    # gates it to sun-grazed instances, and the product is what a leaf edge with light coming
    # through it actually looks like from a forward renderer's point of view.
    tip = kf(m, 0.0, -460, 620)
    if nrm is not None:
        fr = node(m, unreal.MaterialExpressionFresnel, -1180, 900)
        prop(rec, fr, "tip.fresnel", exponent=3.0, base_reflect_fraction=0.04)
        sdot = sun_dot(m, rec, nrm, sun, -2130, 1000, "tip.dot")
        sd2 = mul(m, rec, sdot, sdot, -1560, 1040, "tip.dot.sq")   # squared: tighter to the sun
        tip = mulk(m, rec, mul(m, rec, fr, sd2, -820, 940, "tip.mix"), 0.55, -640, 940, "tip.amp")
    final = lerp(m, rec, shaded, kc(m, C_TIP, -460, 520), tip, -260, 440, "basecolor")
    rec["basecolor"] = "ok" if mel.connect_material_property(
        final, "", unreal.MaterialProperty.MP_BASE_COLOR) else "FAILED: base colour"

    # NO FLAT EMISSIVE. veg-ledge.md item 2 is explicit: "reduce the canopy emissive to near
    # zero for shade-side instances (they must be darker than the rock, not glowing)". The
    # canopy's flat term is what made the old shared material's blobs read as green stickers
    # pasted on a wall. All that is left is the transmission on grazed tips.
    emi = mulk(m, rec, mul(m, rec, kc(m, C_TIP, -460, 700), tip, -260, 680, "emissive.tip"),
               0.06, -80, 680, "emissive.amp")
    rec["emissive"] = "ok" if mel.connect_material_property(
        emi, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR) else "FAILED: emissive"

    # ---------------------------------------------------------------- ragged silhouette
    #
    # veg-ledge.md signature cue 5 and delta item 1: "Ragged, partially transparent
    # silhouettes ... Ours are solid rounded lobes", against a reference whose crowns show
    # "ragged ~0.3-1 m silhouette gaps between branch tiers (sky/rock shows through)".
    #
    # Item 3 asks for a generated T_TuftMask texture. This does it with the Noise node instead:
    # no texture to generate, import and mip, one fewer sampler in a forward pass, and the
    # same masked blend (which is PSVR2-safe -- no translucency sorting). Position unconnected,
    # so scale is cycles per centimetre: 1/28 = 0.0357 gives a 28 cm cell, which at the
    # reference's 5 px/m wall scale is the ~0.3 m gap it describes.
    #
    # Range 0.22..1.22 against opacity_mask_clip_value 0.42 cuts roughly the lowest fifth of
    # the mask, so the silhouette breaks and the mass survives. If the clip-value set fails,
    # the engine default of 0.333 cuts LESS, not more -- the safe direction for a failure on a
    # population of only 161 plants.
    tuft = node(m, unreal.MaterialExpressionNoise, -820, 1300)
    prop(rec, tuft, "tuft", scale=0.0357, levels=2, output_min=0.22, output_max=1.22,
         turbulence=False)
    # ...except on wood. A 28 cm noise cell would eat a sapling trunk, which at radius 0.075
    # of a ~1.6 m instance is about 12 cm through. Max() with the trunk mask keeps it solid.
    mx = node(m, unreal.MaterialExpressionMax, -460, 1300)
    link(rec, tuft, "", mx, IN_A, "opacity.max.A")
    link(rec, trunkm, "", mx, IN_B, "opacity.max.B")
    rec["opacity_mask"] = "ok" if mel.connect_material_property(
        mx, "", unreal.MaterialProperty.MP_OPACITY_MASK) else "FAILED: opacity mask"

    # feature 1/2 pbr: "roughness ~0.85 (no specular ping anywhere on shaded foliage)",
    # "zero specular".
    rec["roughness"] = "ok" if mel.connect_material_property(
        kf(m, 0.85, -260, 1000), "", unreal.MaterialProperty.MP_ROUGHNESS) else "FAILED: roughness"
    rec["specular"] = "ok" if mel.connect_material_property(
        kf(m, 0.02, -260, 1080), "", unreal.MaterialProperty.MP_SPECULAR) else "FAILED: specular"

    finish(m, path, "ledgefoliage", rec)
    res["ledge_material"] = path
    return m


try:
    c = cfg()
    amount = float((c.get("rock") or {}).get("bounceAmount", 0.72))
    # Warm: sand and shallow water bounce, not Unity's cool default.
    # Sized against what it has to lift, not against Unity's number: sky-visibility AO cuts
    # the skylight to about a fifth on the cove wall, so the fill has to carry most of the
    # shaded rock on its own.
    warm = [0.46, 0.35, 0.23]

    # RESIZED, from measurement rather than from feel.
    #
    # This term was originally forced to >= 1.0 to rescue a cove wall rendering at
    # rgb(10, 87, 127). That wall was dark because Unreal was SILENTLY DROPPING the float
    # COLOR_0 attribute, so baked sky visibility arrived as zero and the entire ambient model
    # multiplied by nothing. The bounce was never fixing bounce; it was covering for a broken
    # import, and it kept covering for it after the import was fixed.
    #
    # What that costs: skyVis inside the pothole is 0.048, so the term adds 0.46 * 0.952 =
    # 0.437 linear to every cove surface. The wall measured 0.48 linear, meaning the bounce
    # supplied ~86% of it -- and it is EMISSIVE, so it is unlit, position-blind and
    # direction-blind. The measured consequence was a lit:shade ratio of 1.04 on a wall in
    # direct sun: no form at all, just a flat cream shape. The sun's entire contribution was
    # the remaining 0.03.
    #
    # 0.22 leaves the fill doing what a fill does -- keeping the undercut off black -- and
    # hands the modelling back to the key light.
    # Limestone goes through the combined owner (skyVis fill + pool bounce, F3) -- see
    # add_limestone_emissive for why the two terms must live in one function.
    add_limestone_emissive(MAT + "/M_Island_Limestone", warm, 0.22, "limestone")
    add_bounce(MAT + "/M_Island_ForestFloor", [0.20, 0.19, 0.13], 0.22, "forestfloor")
    # AO FLOOR 0.55 -> 0.30. The rule-9 family (7 of the 12 remaining gates) is a
    # LIGHT-RATIO deficit: the references carry a linear p95/p5 ratio of 7.9-23.6x inside one
    # 16px block on rock and we carry ~1.5x. Every lighting lever has been measured and spent
    # -- sun intensity, per-shot sun bearing, skylight, fill, albedo ceiling, karst contrast,
    # grade -- and each either greys the rock or widens the frame past its tonal gate.
    #
    # But this project is not actually without an occlusion term: `SkyVisibility` is baked
    # per-vertex Unity-side and arrives in vertex alpha. This floor was raised to 0.55 because
    # the physical value inside the pothole is ~0.048 and rendered near-black -- a correct fix
    # at the time, made when the scene had a huge shadowless fill propping everything up. That
    # fill is now 0.5 instead of 3.0, so the floor is doing far more flattening than it needs
    # to: it is holding the darkest rock at 55% of ambient, which caps the in-block ratio at
    # 1/0.55 = 1.8x no matter what else is done. 0.30 doubles the available ratio to 3.3x and
    # is still nowhere near the physical 0.048.
    # 0.30 TRIED AND REVERTED. The reasoning above is sound -- the floor does cap the
    # achievable in-block ratio at 1/floor -- but the measurement says it is not the binding
    # constraint: at 0.30 every texture number went DOWN (cove rule 9 9.15 -> 9.05, cove rock
    # 10.70 -> 9.99, aerial rock 13.66 -> 13.23, ue03 rock 4.84 -> 4.50). Deepening occlusion
    # darkens the rock, and block std is an ABSOLUTE luma measure, so a darker surface carries
    # less of it even at higher relative contrast. Eighth lever spent on this family; see the
    # state file's BLOCKED section.
    floor_ao(MAT + "/M_Island_Limestone", 0.55, 0.50, "limestone")
    floor_ao(MAT + "/M_Island_ForestFloor", 0.60, 0.50, "forestfloor")
    build_canopy()
    build_ledge_foliage()

    # THE GATE SHIPS WITH THE FIX (house rule).
    #
    # The old check -- four entries in `applied` plus a canopy path -- would have passed a
    # canopy material whose every connection failed, because build_canopy() recorded nothing
    # at all. Both graphs now record every connection and every property set, and one silent
    # miss anywhere in either fails this. That is the point: the expensive bug in this project
    # is not a crash, it is a Multiply whose B input never connected and therefore reads 0, in
    # a material that compiles and renders and merely looks mis-tuned.
    graphs = [k for k in ("canopy", "ledgefoliage") if k in res["applied"]]
    res["ok"] = (len(res["applied"]) >= 6
                 and "canopy_material" in res and "ledge_material" in res
                 and len(graphs) == 2
                 and all(res["applied"][k].get("all_wired") for k in graphs))
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc())

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[bounce] wrote " + RESULT)
