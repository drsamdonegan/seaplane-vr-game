"""Phase 8: stylised limestone / sand / seabed / water materials.

Object-space procedural shading (no UVs needed on the marching-cubes mesh) driven by
the same strata maths as the geometry, blended with the RGBA vertex-colour masks:
  R geological / bed variation   G moss & plant hold   B wetness   A sand & sediment

Run: blender -b blender/Island_Master.blend --python scripts/07_materials.py -- [--apply]
"""
import bpy, os, sys, json, math, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import P

ROOT = BC.ROOT
PAL = json.load(open(os.path.join(ROOT, "references/analysis/palette.json")))


# The palette records how a surface LOOKS in the reference, i.e. albedo x lighting.
# Dividing back out by an approximate key gives an albedo that renders to the
# sampled colour instead of blowing past it.
KEY = 1.62

# Art-directed albedos. Derived-from-palette values kept drifting toward grey-green
# once ambient and translucency were in play, so the surfaces that carry the
# island's identity are pinned explicitly here and the palette is used for the rest.
# Measured off the reference masks (sunlit 80th percentile, converted to linear):
#   rock  1.00 : 1.15 : 0.92    almost neutral, a faint cool-green cast
#   veg   1.00 : 1.65 : 0.40    (REF_06)   1.00 : 2.03 : 0.85 (REF_04)
#   sand  1.00 : 0.92 : 0.65
# The earlier albedos were far too orange for the rock (1.00 : 0.80 : 0.44), which
# is what made the cliffs read as sandstone rather than limestone.
ALBEDO = {
    "limestone_lit":   (0.630, 0.545, 0.336),   # warm ivory, measured off REF_03/REF_06
    "limestone_bed":   (0.068, 0.069, 0.054),   # recessed darker bed
    "limestone_band":  (0.430, 0.398, 0.312),   # warm grey course
    "limestone_warm":  (0.648, 0.572, 0.367),   # warm drift, still not orange
    "limestone_alt":   (0.300, 0.296, 0.240),
    "limestone_mottle":(0.470, 0.452, 0.372),   # grey-green blotching on the pale rock
    # Measured against the reference masks on REF_01/04/06: the canopy was
    # rendering p50 104-118 where the references sit at 81-89, i.e. about 1.8x too
    # bright in linear. Tropical broadleaf in full sun is a much darker green than
    # an untuned albedo suggests.
    # Preserve the measured midtone but widen the source-material endpoints.  The
    # references have both near-black crown gaps and sharply sunlit yellow-green
    # crowns; the previous compressed set rendered p05 too bright and p90 too dim.
    "canopy_light":    (0.485, 0.690, 0.225),
    "canopy_mid":      (0.190, 0.296, 0.110),
    "canopy_dark":     (0.038, 0.080, 0.043),
    "palm_leaf":       (0.080, 0.120, 0.034),
    "sand":            (0.335, 0.348, 0.327),
    "sand_damp":       (0.315, 0.327, 0.306),
}

def AL(name, mul=1.0):   # "A" collides with the argparse Namespace at module scope
    c = ALBEDO[name]
    return (c[0]*mul, c[1]*mul, c[2]*mul, 1.0)


def C(name, mul=1.0, key=True):
    c = PAL[name]["linear"]
    k = (1.0/KEY) if key else 1.0
    return (c[0]*mul*k, c[1]*mul*k, c[2]*mul*k, 1.0)


def sat(rgba, s=1.0, v=1.0):
    """Push a colour's saturation; the painted references are more saturated
    than a physically-plausible albedo estimate suggests."""
    r, g, b, a = rgba
    m = (r+g+b)/3.0
    return (max(0.0, m + (r-m)*s)*v, max(0.0, m + (g-m)*s)*v, max(0.0, m + (b-m)*s)*v, a)


def _nt(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return nt


def _n(nt, kind, x, y, **kw):
    n = nt.nodes.new(kind); n.location = (x, y)
    for k, v in kw.items():
        if k == "label": n.label = v
        elif hasattr(n, k): setattr(n, k, v)
    return n


def _in(node, key, value):
    try: node.inputs[key].default_value = value
    except Exception: pass


def mask_nodes(nt, x=-1500, y=0):
    """Split the MASKS colour attribute. R/G/B come off Separate Color;
    the A channel comes off the Attribute node's own Alpha output."""
    attr = _n(nt, "ShaderNodeAttribute", x, y, attribute_name="MASKS", label="vertex masks")
    sep = _n(nt, "ShaderNodeSeparateColor", x+200, y)
    nt.links.new(attr.outputs["Color"], sep.inputs["Color"])
    return attr, sep


def strata_nodes(nt, x=-1500, y=-400):
    """Horizontal limestone bedding, in object space, matching the geometry's strata."""
    tex = _n(nt, "ShaderNodeTexCoord", x, y)
    sep = _n(nt, "ShaderNodeSeparateXYZ", x+180, y)
    nt.links.new(tex.outputs["Object"], sep.inputs["Vector"])
    # bed phase = z / period, with the same slight dip as the geometry
    mad = _n(nt, "ShaderNodeMath", x+360, y, operation='MULTIPLY')
    _in(mad, 1, 1.0/P["strata_period"])
    nt.links.new(sep.outputs["Z"], mad.inputs[0])
    # break up the bands so they never read as a machined stripe
    jit = _n(nt, "ShaderNodeTexNoise", x+360, y-220, noise_dimensions='3D', label="bed jitter")
    _in(jit, "Scale", 0.9); _in(jit, "Detail", 3.0); _in(jit, "Roughness", 0.55)
    nt.links.new(tex.outputs["Object"], jit.inputs["Vector"])
    jsc = _n(nt, "ShaderNodeMath", x+560, y-220, operation='MULTIPLY')
    _in(jsc, 1, 0.55)
    nt.links.new(jit.outputs["Fac"], jsc.inputs[0])
    add = _n(nt, "ShaderNodeMath", x+560, y, operation='ADD')
    nt.links.new(mad.outputs[0], add.inputs[0])
    nt.links.new(jsc.outputs[0], add.inputs[1])
    frac = _n(nt, "ShaderNodeMath", x+740, y, operation='FRACT')
    nt.links.new(add.outputs[0], frac.inputs[0])
    return tex, frac


def _bed_phase_remap(nt, add, period, x=300, y=2100):
    """z -> bed phase, with the same non-linear wobble island_field.strata() uses."""
    d0 = _n(nt, "ShaderNodeMath", x, y, operation='DIVIDE'); _in(d0, 1, period)
    nt.links.new(add.outputs[0], d0.inputs[0])
    def wob(k, phase, xx, yy):
        m = _n(nt, "ShaderNodeMath", xx, yy, operation='MULTIPLY')
        _in(m, 1, 2.0*math.pi/k)
        nt.links.new(d0.outputs[0], m.inputs[0])
        a = _n(nt, "ShaderNodeMath", xx+150, yy, operation='ADD'); _in(a, 1, phase)
        nt.links.new(m.outputs[0], a.inputs[0])
        sn = _n(nt, "ShaderNodeMath", xx+300, yy, operation='SINE')
        nt.links.new(a.outputs[0], sn.inputs[0])
        return sn
    s1 = wob(P["bed_wobble_k1"], 0.0, x+160, y+160)
    s2 = wob(P["bed_wobble_k2"], 1.1, x+160, y+320)
    m1 = _n(nt, "ShaderNodeMath", x+620, y+160, operation='MULTIPLY'); _in(m1, 1, P["bed_wobble_a"])
    nt.links.new(s1.outputs[0], m1.inputs[0])
    m2 = _n(nt, "ShaderNodeMath", x+620, y+320, operation='MULTIPLY'); _in(m2, 1, P["bed_wobble_b"])
    nt.links.new(s2.outputs[0], m2.inputs[0])
    a1 = _n(nt, "ShaderNodeMath", x+780, y+80, operation='ADD')
    nt.links.new(d0.outputs[0], a1.inputs[0]); nt.links.new(m1.outputs[0], a1.inputs[1])
    a2 = _n(nt, "ShaderNodeMath", x+940, y+80, operation='ADD')
    nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(m2.outputs[0], a2.inputs[1])
    return a2          # bed phase, in beds


def _bed_tone(nt, tex, ph, div):
    """Per-bed tone, hashed off the bed INDEX at pixel resolution.

    The vertex R mask can only carry bedding as a value interpolated across
    ~0.6 m triangles, which smears every course into its neighbour - the render
    came out as a soft grey gradient where the reference has hard-edged bands of
    ivory, warm grey and charcoal. Taking floor((z + zoff)/period) in the shader
    and hashing it gives one flat tone per bed with a crisp contact, and hashing
    floor(bed/4) as well groups them into thicker units the way real bedding does.
    """
    flo = _n(nt, "ShaderNodeMath", 620, 1700, operation='FLOOR')
    nt.links.new(ph.outputs[0], flo.inputs[0])
    wn = _n(nt, "ShaderNodeTexWhiteNoise", 780, 1700, noise_dimensions='1D')
    nt.links.new(flo.outputs[0], wn.inputs["W"])
    # coarser grouping -> massive units
    grp = _n(nt, "ShaderNodeMath", 620, 1560, operation='MULTIPLY'); _in(grp, 1, 0.50)
    nt.links.new(flo.outputs[0], grp.inputs[0])
    gfl = _n(nt, "ShaderNodeMath", 780, 1560, operation='FLOOR')
    nt.links.new(grp.outputs[0], gfl.inputs[0])
    wn2 = _n(nt, "ShaderNodeTexWhiteNoise", 940, 1560, noise_dimensions='1D')
    nt.links.new(gfl.outputs[0], wn2.inputs["W"])
    # laminae inside the bed
    divf = _n(nt, "ShaderNodeMath", 460, 1420, operation='MULTIPLY')
    _in(divf, 1, div)
    nt.links.new(ph.outputs[0], divf.inputs[0])
    ffl = _n(nt, "ShaderNodeMath", 620, 1420, operation='FLOOR')
    nt.links.new(divf.outputs[0], ffl.inputs[0])
    wn3 = _n(nt, "ShaderNodeTexWhiteNoise", 780, 1420, noise_dimensions='1D')
    nt.links.new(ffl.outputs[0], wn3.inputs["W"])

    # Per-bed-per-PANEL tone. Up to here the tone was a pure function of the bed
    # index, so a bed that is dark is dark for its entire length and the wall reads
    # as a layer cake of parallel stripes running edge to edge. Real bedding
    # changes along strike: the same course is grey here, buff fifteen metres on,
    # and pinches out altogether further round. Hashing the bed index TOGETHER with
    # a plan cell gives that, and keeps the courses continuous enough to still read
    # as courses.
    pxyz = _n(nt, "ShaderNodeSeparateXYZ", 300, 2000)
    nt.links.new(tex.outputs["Object"], pxyz.inputs["Vector"])
    def cell(sock, xx, yy):
        d = _n(nt, "ShaderNodeMath", xx, yy, operation='DIVIDE')
        _in(d, 1, P["bed_panel_cell"])
        nt.links.new(sock, d.inputs[0])
        f = _n(nt, "ShaderNodeMath", xx+160, yy, operation='FLOOR')
        nt.links.new(d.outputs[0], f.inputs[0])
        return f
    cx = cell(pxyz.outputs["X"], 460, 2060)
    cy = cell(pxyz.outputs["Y"], 460, 1920)
    pv = _n(nt, "ShaderNodeCombineXYZ", 800, 2000)
    nt.links.new(flo.outputs[0], pv.inputs["X"])
    nt.links.new(cx.outputs[0], pv.inputs["Y"])
    nt.links.new(cy.outputs[0], pv.inputs["Z"])
    wnp = _n(nt, "ShaderNodeTexWhiteNoise", 960, 2000, noise_dimensions='3D')
    nt.links.new(pv.outputs["Vector"], wnp.inputs["Vector"])
    mp = _n(nt, "ShaderNodeMix", 960, 1840, data_type='FLOAT')
    _in(mp, "Factor", P["bed_panel_mix"])
    nt.links.new(wn.outputs["Value"], mp.inputs[2])
    nt.links.new(wnp.outputs["Value"], mp.inputs[3])

    m1 = _n(nt, "ShaderNodeMix", 1120, 1700, data_type='FLOAT'); _in(m1, "Factor", 0.58)
    nt.links.new(mp.outputs[0], m1.inputs[2])
    nt.links.new(wn2.outputs["Value"], m1.inputs[3])
    m2 = _n(nt, "ShaderNodeMix", 1280, 1700, data_type='FLOAT'); _in(m2, "Factor", 0.24)
    nt.links.new(m1.outputs[0], m2.inputs[2])
    nt.links.new(wn3.outputs["Value"], m2.inputs[3])
    # Averaging two uniform hashes gives a triangular distribution clustered around
    # 0.5, so the dark and bright ends of the colour ramp were never reached and
    # every bed came out mid-grey. Re-expand before the ramp sees it.
    ex = _n(nt, "ShaderNodeMapRange", 1400, 1560)
    _in(ex, "From Min", 0.30); _in(ex, "From Max", 0.70)
    _in(ex, "To Min", 0.0); _in(ex, "To Max", 1.0)
    ex.clamp = True
    nt.links.new(m2.outputs[0], ex.inputs["Value"])
    return ex


def _bed_lines(nt, tex, csep, ramp):
    """Per-pixel bedding contact lines, phase-locked to the geometry.

    csep.Green carries the vertex bed-phase offset in metres (see
    IslandField.vertex_bed_phase). Adding it to object-space Z and taking the
    fractional part of z/period reproduces exactly the bed index the displacement
    used, at pixel resolution instead of vertex resolution.
    """
    xyz = _n(nt, "ShaderNodeSeparateXYZ", 130, 900)
    nt.links.new(tex.outputs["Object"], xyz.inputs["Vector"])
    add = _n(nt, "ShaderNodeMath", 300, 900, operation='ADD')
    nt.links.new(xyz.outputs["Z"], add.inputs[0])
    nt.links.new(csep.outputs["Green"], add.inputs[1])
    ph = _bed_phase_remap(nt, add, P["strata_period"])

    tone = _bed_tone(nt, tex, ph, P["strata_fine_div"])
    # Lateral break-up: a real bed thins and dies out along its length instead of
    # running as a uniform stripe all the way round the cliff.
    lat = _n(nt, "ShaderNodeTexNoise", 1400, 1900, noise_dimensions='3D')
    _in(lat, "Scale", 0.055); _in(lat, "Detail", 3.0); _in(lat, "Roughness", 0.55)
    nt.links.new(tex.outputs["Object"], lat.inputs["Vector"])
    latmix = _n(nt, "ShaderNodeMix", 1580, 1900, data_type='FLOAT'); _in(latmix, "Factor", 0.12)
    nt.links.new(tone.outputs["Result"], latmix.inputs[2])
    nt.links.new(lat.outputs["Fac"], latmix.inputs[3])
    # bias the tone with the vertex mask so the cliff drifts over tens of metres
    bias = _n(nt, "ShaderNodeMix", 1440, 1700, data_type='FLOAT', label="dbg_biasout"); _in(bias, "Factor", 0.10)
    nt.links.new(latmix.outputs[0], bias.inputs[2])
    nt.links.new(csep.outputs["Red"], bias.inputs[3])
    # The tone chain's output spans roughly 0.36..0.98 on the wall, not 0..1, so
    # every colour stop below 0.36 was dead - the same failure that made the first
    # version of this ramp render a uniform mid-grey. Measure it with
    # scripts/24_debug_fac.py and re-expand here rather than moving the stops.
    fnorm = _n(nt, "ShaderNodeMapRange", 1600, 1700, label="dbg_fac")
    _in(fnorm, "From Min", P["bed_fac_lo"]); _in(fnorm, "From Max", P["bed_fac_hi"])
    _in(fnorm, "To Min", 0.0); _in(fnorm, "To Max", 1.0)
    fnorm.clamp = True
    nt.links.new(bias.outputs[0], fnorm.inputs["Value"])
    nt.links.new(fnorm.outputs["Result"], ramp.inputs["Fac"])
    fr = _n(nt, "ShaderNodeMath", 620, 900, operation='FRACT')
    nt.links.new(ph.outputs[0], fr.inputs[0])
    inv = _n(nt, "ShaderNodeMath", 620, 760, operation='SUBTRACT'); _in(inv, 0, 1.0)
    nt.links.new(fr.outputs[0], inv.inputs[1])
    mn = _n(nt, "ShaderNodeMath", 780, 860, operation='MINIMUM')
    nt.links.new(fr.outputs[0], mn.inputs[0])
    nt.links.new(inv.outputs[0], mn.inputs[1])
    # Seam width varies contact to contact. A single width for every contact is
    # the tell that separates ruled paper from rock: on the reference wall a few
    # partings are thick dark bands and most are hairlines.
    wfl = _n(nt, "ShaderNodeMath", 780, 700, operation='FLOOR')
    nt.links.new(ph.outputs[0], wfl.inputs[0])
    wnw = _n(nt, "ShaderNodeTexWhiteNoise", 940, 700, noise_dimensions='1D')
    nt.links.new(wfl.outputs[0], wnw.inputs["W"])
    wpow = _n(nt, "ShaderNodeMath", 1100, 700, operation='POWER'); _in(wpow, 1, 2.6)
    nt.links.new(wnw.outputs["Value"], wpow.inputs[0])
    wmul = _n(nt, "ShaderNodeMath", 1260, 700, operation='MULTIPLY')
    _in(wmul, 1, P["strata_line_w"]*P["strata_line_w_var"])
    nt.links.new(wpow.outputs[0], wmul.inputs[0])
    wadd = _n(nt, "ShaderNodeMath", 1420, 700, operation='ADD')
    _in(wadd, 1, P["strata_line_w"])
    nt.links.new(wmul.outputs[0], wadd.inputs[0])
    line = _n(nt, "ShaderNodeMapRange", 940, 860)
    _in(line, "From Min", 0.0); _in(line, "From Max", P["strata_line_w"])
    nt.links.new(wadd.outputs[0], line.inputs["From Max"])
    _in(line, "To Min", 1.0); _in(line, "To Max", 0.0)
    line.clamp = True
    nt.links.new(mn.outputs[0], line.inputs["Value"])
    # A second contact set at the laminae spacing, so the face carries fine ruling
    # inside the massive beds the way the reference wall does.
    div2 = _n(nt, "ShaderNodeMath", 460, 1200, operation='MULTIPLY')
    _in(div2, 1, P["strata_fine_div"])
    nt.links.new(ph.outputs[0], div2.inputs[0])
    fr2 = _n(nt, "ShaderNodeMath", 620, 1200, operation='FRACT')
    nt.links.new(div2.outputs[0], fr2.inputs[0])
    inv2 = _n(nt, "ShaderNodeMath", 620, 1320, operation='SUBTRACT'); _in(inv2, 0, 1.0)
    nt.links.new(fr2.outputs[0], inv2.inputs[1])
    mn2 = _n(nt, "ShaderNodeMath", 780, 1260, operation='MINIMUM')
    nt.links.new(fr2.outputs[0], mn2.inputs[0])
    nt.links.new(inv2.outputs[0], mn2.inputs[1])
    line2 = _n(nt, "ShaderNodeMapRange", 940, 1260)
    _in(line2, "From Min", 0.0); _in(line2, "From Max", P["strata_line_w"]*1.15)
    _in(line2, "To Min", 1.0); _in(line2, "To Max", 0.0)
    line2.clamp = True
    nt.links.new(mn2.outputs[0], line2.inputs["Value"])
    l2s = _n(nt, "ShaderNodeMath", 1100, 1260, operation='MULTIPLY')
    _in(l2s, 1, P["strata_line_fine_gain"])
    nt.links.new(line2.outputs["Result"], l2s.inputs[0])

    # Vertical joints: limestone is cut by near-vertical fractures every few metres.
    # Without them the face reads as a layer cake instead of as blocks.
    jv = _n(nt, "ShaderNodeTexVoronoi", 460, 1500, feature='DISTANCE_TO_EDGE',
            voronoi_dimensions='2D')
    _in(jv, "Scale", P["joint_scale"])
    jxy = _n(nt, "ShaderNodeCombineXYZ", 300, 1500)
    nt.links.new(xyz.outputs["X"], jxy.inputs["X"])
    nt.links.new(xyz.outputs["Y"], jxy.inputs["Y"])
    nt.links.new(jxy.outputs["Vector"], jv.inputs["Vector"])
    jm = _n(nt, "ShaderNodeMapRange", 620, 1500)
    _in(jm, "From Min", 0.0); _in(jm, "From Max", P["joint_width"])
    _in(jm, "To Min", 1.0); _in(jm, "To Max", 0.0)
    jm.clamp = True
    nt.links.new(jv.outputs["Distance"], jm.inputs["Value"])
    jg = _n(nt, "ShaderNodeMath", 780, 1500, operation='MULTIPLY')
    _in(jg, 1, P["joint_gain"])
    nt.links.new(jm.outputs["Result"], jg.inputs[0])

    tot = _n(nt, "ShaderNodeMath", 1260, 1100, operation='MAXIMUM')
    nt.links.new(l2s.outputs[0], tot.inputs[1])
    tot2 = _n(nt, "ShaderNodeMath", 1260, 1260, operation='MAXIMUM')
    nt.links.new(jg.outputs[0], tot2.inputs[0])
    nt.links.new(tot.outputs[0], tot2.inputs[1])

    # darken the bedding colour on the contact
    dark = _n(nt, "ShaderNodeMix", 1100, 860, data_type='RGBA', blend_type='MIX', label="dbg_dark")
    lscale = _n(nt, "ShaderNodeMath", 1100, 1020, operation='MULTIPLY')
    _in(lscale, 1, P["strata_line_gain"])
    nt.links.new(line.outputs["Result"], lscale.inputs[0])
    nt.links.new(lscale.outputs[0], tot.inputs[0])
    nt.links.new(tot2.outputs[0], dark.inputs["Factor"])
    linec = _n(nt, "ShaderNodeRGB", 940, 1080)
    linec.outputs[0].default_value = AL("limestone_bed", 0.28)
    # Rewire: whatever consumed the ramp now consumes the darkened version.
    # Compare by NAME, not identity - bpy hands out a fresh Python wrapper on every
    # RNA access, so `l.from_node is ramp` is always False and the rewire silently
    # did nothing, leaving every bedding line computed and then thrown away.
    consumers = [(l.to_node, l.to_socket) for l in nt.links
                 if l.from_node.name == ramp.name]
    nt.links.new(ramp.outputs["Color"], dark.inputs[6])
    nt.links.new(linec.outputs[0], dark.inputs[7])
    for node, sock in consumers:
        nt.links.new(dark.outputs[2], sock)
    return dark


def _rock_detail(nt, tex, x=1900, y=-1400):
    """The high-frequency rock surface: laminae, staggered joints, fluting, pitting.

    Geometry is sampled on a 0.62 m voxel grid, so nothing finer than about 1.5 m
    survives marching cubes. Everything that makes limestone read AS limestone at
    arm's length - the thin ruling on each bed, the joints that break a course into
    blocks, the vertical rain runnels, the pitted rugosity - has to live here, in
    the normal, or the rock renders as smooth clay with stripes painted on it.

    Returns (coarse_height, fine_height, rugosity) sockets.
    """
    xyz = _n(nt, "ShaderNodeSeparateXYZ", x, y)
    nt.links.new(tex.outputs["Object"], xyz.inputs["Vector"])

    # --- L1 laminae: thin horizontal ruling every ~14 cm ---------------------
    # Each bed in the reference is itself ruled by finer partings. A sawtooth on z
    # folded to a groove profile gives a crisp dark line; jittering the phase with
    # a low-frequency noise stops it from looking machined.
    lz = _n(nt, "ShaderNodeMath", x+180, y, operation='MULTIPLY')
    _in(lz, 1, 1.0/P["lamina_period"])
    nt.links.new(xyz.outputs["Z"], lz.inputs[0])
    ljn = _n(nt, "ShaderNodeTexNoise", x+180, y-200, noise_dimensions='3D')
    _in(ljn, "Scale", 0.5); _in(ljn, "Detail", 3.0)
    nt.links.new(tex.outputs["Object"], ljn.inputs["Vector"])
    ljs = _n(nt, "ShaderNodeMath", x+360, y-200, operation='MULTIPLY'); _in(ljs, 1, 1.6)
    nt.links.new(ljn.outputs["Fac"], ljs.inputs[0])
    ladd = _n(nt, "ShaderNodeMath", x+540, y, operation='ADD')
    nt.links.new(lz.outputs[0], ladd.inputs[0])
    nt.links.new(ljs.outputs[0], ladd.inputs[1])
    lf = _n(nt, "ShaderNodeMath", x+720, y, operation='FRACT')
    nt.links.new(ladd.outputs[0], lf.inputs[0])
    # fold to distance-from-contact, then a narrow groove
    lsub = _n(nt, "ShaderNodeMath", x+900, y-160, operation='SUBTRACT'); _in(lsub, 0, 1.0)
    nt.links.new(lf.outputs[0], lsub.inputs[1])
    lmin = _n(nt, "ShaderNodeMath", x+1080, y, operation='MINIMUM')
    nt.links.new(lf.outputs[0], lmin.inputs[0])
    nt.links.new(lsub.outputs[0], lmin.inputs[1])
    lam = _n(nt, "ShaderNodeMapRange", x+1260, y)
    _in(lam, "From Min", 0.0); _in(lam, "From Max", P["lamina_width"])
    _in(lam, "To Min", 1.0); _in(lam, "To Max", 0.0)
    lam.clamp = True
    nt.links.new(lmin.outputs[0], lam.inputs["Value"])

    # --- L2 staggered joints: a course broken into blocks --------------------
    # A Voronoi taken straight in world XY produces columns that run unbroken up
    # the whole face. Offsetting the cell space by a hash of the bed ROW staggers
    # the blocks course to course, which is the masonry read the reference has.
    rowz = _n(nt, "ShaderNodeMath", x+180, y-420, operation='DIVIDE')
    _in(rowz, 1, P["joint_row_h"])
    nt.links.new(xyz.outputs["Z"], rowz.inputs[0])
    rowf = _n(nt, "ShaderNodeMath", x+360, y-420, operation='FLOOR')
    nt.links.new(rowz.outputs[0], rowf.inputs[0])
    rowv = _n(nt, "ShaderNodeCombineXYZ", x+540, y-420)
    nt.links.new(rowf.outputs[0], rowv.inputs["X"])
    rown = _n(nt, "ShaderNodeTexWhiteNoise", x+720, y-420, noise_dimensions='1D')
    nt.links.new(rowf.outputs[0], rown.inputs["W"])
    rsh = _n(nt, "ShaderNodeMath", x+900, y-420, operation='MULTIPLY'); _in(rsh, 1, 6.0)
    nt.links.new(rown.outputs["Value"], rsh.inputs[0])
    jx = _n(nt, "ShaderNodeMath", x+1080, y-420, operation='ADD')
    nt.links.new(xyz.outputs["X"], jx.inputs[0])
    nt.links.new(rsh.outputs[0], jx.inputs[1])
    jy = _n(nt, "ShaderNodeMath", x+1080, y-560, operation='ADD')
    nt.links.new(xyz.outputs["Y"], jy.inputs[0])
    nt.links.new(rsh.outputs[0], jy.inputs[1])
    # The third coordinate is the QUANTISED course index, not z. Feeding continuous
    # z in makes the cell walls drift as they rise, which renders as a net of
    # squiggly polygons - cracked mud, not jointed rock. Holding it constant across
    # a course makes every joint dead vertical within that course and makes the
    # whole pattern jump at the bed contact, which is exactly where real joints
    # terminate.
    jz = _n(nt, "ShaderNodeMath", x+1080, y-700, operation='MULTIPLY')
    _in(jz, 1, P["joint_z_squash"])
    nt.links.new(rowf.outputs[0], jz.inputs[0])
    jvec = _n(nt, "ShaderNodeCombineXYZ", x+1260, y-500)
    nt.links.new(jx.outputs[0], jvec.inputs["X"])
    nt.links.new(jy.outputs[0], jvec.inputs["Y"])
    nt.links.new(jz.outputs[0], jvec.inputs["Z"])
    jv = _n(nt, "ShaderNodeTexVoronoi", x+1440, y-500, feature='DISTANCE_TO_EDGE',
            voronoi_dimensions='3D', label="block joints")
    _in(jv, "Scale", P["joint_det_scale"]); _in(jv, "Randomness", 0.92)
    nt.links.new(jvec.outputs["Vector"], jv.inputs["Vector"])
    jm = _n(nt, "ShaderNodeMapRange", x+1620, y-500)
    _in(jm, "From Min", 0.0); _in(jm, "From Max", P["joint_det_width"])
    _in(jm, "To Min", 1.0); _in(jm, "To Max", 0.0)
    jm.clamp = True
    nt.links.new(jv.outputs["Distance"], jm.inputs["Value"])

    # --- L3 rillenkarren: vertical solution runnels --------------------------
    # Rain dissolves limestone into near-vertical flutes. Squashing z to almost
    # nothing turns an ordinary 3D noise into channels that run straight down.
    fz = _n(nt, "ShaderNodeMath", x+180, y-900, operation='MULTIPLY'); _in(fz, 1, 0.05)
    nt.links.new(xyz.outputs["Z"], fz.inputs[0])
    fvec = _n(nt, "ShaderNodeCombineXYZ", x+360, y-900)
    nt.links.new(xyz.outputs["X"], fvec.inputs["X"])
    nt.links.new(xyz.outputs["Y"], fvec.inputs["Y"])
    nt.links.new(fz.outputs[0], fvec.inputs["Z"])
    flu = _n(nt, "ShaderNodeTexNoise", x+540, y-900, noise_dimensions='3D', label="rillenkarren")
    _in(flu, "Scale", P["flute_det_scale"]); _in(flu, "Detail", 4.0); _in(flu, "Roughness", 0.5)
    nt.links.new(fvec.outputs["Vector"], flu.inputs["Vector"])
    # ridged: |f - 0.5| turns smooth lumps into creases
    fsub = _n(nt, "ShaderNodeMath", x+720, y-900, operation='SUBTRACT'); _in(fsub, 1, 0.5)
    nt.links.new(flu.outputs["Fac"], fsub.inputs[0])
    fabs = _n(nt, "ShaderNodeMath", x+900, y-900, operation='ABSOLUTE')
    nt.links.new(fsub.outputs[0], fabs.inputs[0])
    fmap = _n(nt, "ShaderNodeMapRange", x+1080, y-900)
    _in(fmap, "From Min", 0.0); _in(fmap, "From Max", 0.30)
    _in(fmap, "To Min", 1.0); _in(fmap, "To Max", 0.0)
    fmap.clamp = True
    nt.links.new(fabs.outputs[0], fmap.inputs["Value"])

    # --- L3b stacked plates: the bedding the voxel grid cannot carry ---------
    # A sawtooth on z, so each bed is a ramp that ends in a hard step. That step is
    # the lip, and the lip is what casts the shadow line the reference wall is
    # built out of. Amplitude is hashed per COURSE so some beds stand proud and
    # others are recessive, which is what stops it reading as corrugated iron.
    pz = _n(nt, "ShaderNodeMath", x+180, y-1000, operation='DIVIDE')
    _in(pz, 1, P["plate_period"])
    nt.links.new(xyz.outputs["Z"], pz.inputs[0])
    pjn = _n(nt, "ShaderNodeTexNoise", x, y-1060, noise_dimensions='3D')
    _in(pjn, "Scale", 0.22); _in(pjn, "Detail", 3.0)
    nt.links.new(tex.outputs["Object"], pjn.inputs["Vector"])
    pjs = _n(nt, "ShaderNodeMath", x+180, y-1120, operation='MULTIPLY')
    _in(pjs, 1, P["plate_jitter"])
    nt.links.new(pjn.outputs["Fac"], pjs.inputs[0])
    padd = _n(nt, "ShaderNodeMath", x+360, y-1000, operation='ADD')
    nt.links.new(pz.outputs[0], padd.inputs[0])
    nt.links.new(pjs.outputs[0], padd.inputs[1])
    pfr = _n(nt, "ShaderNodeMath", x+540, y-1000, operation='FRACT')
    nt.links.new(padd.outputs[0], pfr.inputs[0])
    # A flat SHELF with a riser, not a sawtooth ramp. A sawtooth tilts the whole bed
    # face, so the light falls off gradually across it and the contact reads as a
    # soft gradient; the reference's beds are flat plates whose front edge stands
    # proud and drops in one step, and it is that step - a hard, narrow shadow line
    # - that the eye reads as bedding. Measured on the reference the bed-line
    # transition is 3 px against the render's 6-7.
    pcen = _n(nt, "ShaderNodeMapRange", x+720, y-1000, label="plate shelf")
    _in(pcen, "From Min", 0.70); _in(pcen, "From Max", 0.94)
    _in(pcen, "To Min", 0.0); _in(pcen, "To Max", -1.0)
    pcen.clamp = True
    nt.links.new(pfr.outputs[0], pcen.inputs["Value"])
    pflo = _n(nt, "ShaderNodeMath", x+540, y-1140, operation='FLOOR')
    nt.links.new(padd.outputs[0], pflo.inputs[0])
    pwn = _n(nt, "ShaderNodeTexWhiteNoise", x+720, y-1140, noise_dimensions='1D')
    nt.links.new(pflo.outputs[0], pwn.inputs["W"])
    pamp = _n(nt, "ShaderNodeMapRange", x+900, y-1140)
    _in(pamp, "From Min", 0.0); _in(pamp, "From Max", 1.0)
    _in(pamp, "To Min", 0.45); _in(pamp, "To Max", 1.20)
    nt.links.new(pwn.outputs["Value"], pamp.inputs["Value"])
    plate = _n(nt, "ShaderNodeMath", x+1080, y-1000, operation='MULTIPLY',
               label="plate step")
    nt.links.new(pcen.outputs["Result"], plate.inputs[0])
    nt.links.new(pamp.outputs["Result"], plate.inputs[1])

    # --- L4 rugosity: pitting and grain --------------------------------------
    rug0 = _n(nt, "ShaderNodeTexNoise", x, y-1200, noise_dimensions='3D', label="rugosity")
    _in(rug0, "Scale", P["rug_scale"]); _in(rug0, "Detail", 9.0); _in(rug0, "Roughness", 0.70)
    nt.links.new(tex.outputs["Object"], rug0.inputs["Vector"])
    # Blender's noise Fac is roughly gaussian about 0.5: raw, it spans about
    # 0.36..0.64 and reads as a flat wash rather than as grain. Re-expand it, or the
    # rock stays smooth however much gain is applied downstream.
    rug = _n(nt, "ShaderNodeMapRange", x+180, y-1200)
    _in(rug, "From Min", 0.36); _in(rug, "From Max", 0.64)
    _in(rug, "To Min", 0.0); _in(rug, "To Max", 1.0)
    rug.clamp = True
    nt.links.new(rug0.outputs["Fac"], rug.inputs["Value"])
    pit = _n(nt, "ShaderNodeTexVoronoi", x+180, y-1420, feature='F1',
             voronoi_dimensions='3D', label="pitting")
    _in(pit, "Scale", 24.0); _in(pit, "Randomness", 1.0)
    nt.links.new(tex.outputs["Object"], pit.inputs["Vector"])
    pmap = _n(nt, "ShaderNodeMapRange", x+360, y-1420)
    _in(pmap, "From Min", 0.0); _in(pmap, "From Max", 0.30)
    _in(pmap, "To Min", 0.0); _in(pmap, "To Max", 1.0)
    pmap.clamp = True
    nt.links.new(pit.outputs["Distance"], pmap.inputs["Value"])

    # --- combine -------------------------------------------------------------
    # Coarse: joints and flutes carry real relief. Fine: laminae, grain, pitting.
    cj = _n(nt, "ShaderNodeMath", x+1800, y-500, operation='MULTIPLY')
    _in(cj, 1, P["det_joint_gain"])
    nt.links.new(jm.outputs["Result"], cj.inputs[0])
    cf = _n(nt, "ShaderNodeMath", x+1260, y-1000, operation='MULTIPLY')
    _in(cf, 1, P["det_flute_gain"])
    nt.links.new(fmap.outputs["Result"], cf.inputs[0])
    coarse = _n(nt, "ShaderNodeMath", x+1980, y-700, operation='ADD')
    nt.links.new(cj.outputs[0], coarse.inputs[0])
    nt.links.new(cf.outputs[0], coarse.inputs[1])
    cneg = _n(nt, "ShaderNodeMath", x+2160, y-700, operation='MULTIPLY'); _in(cneg, 1, -1.0)
    nt.links.new(coarse.outputs[0], cneg.inputs[0])

    fl = _n(nt, "ShaderNodeMath", x+1440, y, operation='MULTIPLY')
    _in(fl, 1, P["det_lamina_gain"])
    nt.links.new(lam.outputs["Result"], fl.inputs[0])
    fr = _n(nt, "ShaderNodeMath", x+360, y-1200, operation='MULTIPLY')
    _in(fr, 1, P["det_rug_gain"])
    nt.links.new(rug.outputs["Result"], fr.inputs[0])
    fp = _n(nt, "ShaderNodeMath", x+540, y-1420, operation='MULTIPLY')
    _in(fp, 1, P["det_pit_gain"])
    nt.links.new(pmap.outputs["Result"], fp.inputs[0])
    f1 = _n(nt, "ShaderNodeMath", x+720, y-1300, operation='ADD')
    nt.links.new(fr.outputs[0], f1.inputs[0])
    nt.links.new(fp.outputs[0], f1.inputs[1])
    fine = _n(nt, "ShaderNodeMath", x+1620, y-160, operation='SUBTRACT')
    nt.links.new(f1.outputs[0], fine.inputs[0])
    nt.links.new(fl.outputs[0], fine.inputs[1])

    # Darkening mask for the BASE COLOUR, not just the normal. Under a sky-dominated
    # rig - which is what matching the reference's flat histogram demands - a normal
    # map barely shades: light arrives from every direction at once, so perturbing
    # the normal changes almost nothing and the rock renders as smooth plaster. The
    # texture has to live in the albedo. Every crack, pit and hollow on real rock is
    # darker than the face beside it anyway, so this is not a cheat.
    ginv_r = _n(nt, "ShaderNodeMath", x+540, y-1200, operation='SUBTRACT'); _in(ginv_r, 0, 1.0)
    nt.links.new(rug.outputs["Result"], ginv_r.inputs[1])
    grs = _n(nt, "ShaderNodeMath", x+720, y-1200, operation='MULTIPLY'); _in(grs, 1, 0.85)
    nt.links.new(ginv_r.outputs[0], grs.inputs[0])
    ginv_p = _n(nt, "ShaderNodeMath", x+720, y-1500, operation='SUBTRACT'); _in(ginv_p, 0, 1.0)
    nt.links.new(pmap.outputs["Result"], ginv_p.inputs[1])
    gps = _n(nt, "ShaderNodeMath", x+900, y-1500, operation='MULTIPLY'); _in(gps, 1, 0.65)
    nt.links.new(ginv_p.outputs[0], gps.inputs[0])
    # The FLUTES have to be in here too. They were feeding the normal only, and a
    # normal barely shades under a sky-dominated rig - so the cliff carried the
    # horizontal bedding in its albedo and nothing vertical at all, which is why it
    # read as smooth banded plaster where the photographs show a face cut into
    # vertical channels several metres deep.
    # the recess under each lip is darker, like every other hollow on the rock
    pdk = _n(nt, "ShaderNodeMapRange", x+1260, y-1000)
    _in(pdk, "From Min", -1.00); _in(pdk, "From Max", -0.25)
    _in(pdk, "To Min", 0.38); _in(pdk, "To Max", 0.0)
    pdk.clamp = True
    nt.links.new(plate.outputs[0], pdk.inputs["Value"])
    g0 = _n(nt, "ShaderNodeMath", x+1800, y-260, operation='MAXIMUM')
    nt.links.new(fl.outputs[0], g0.inputs[0])
    nt.links.new(cf.outputs[0], g0.inputs[1])
    g0b = _n(nt, "ShaderNodeMath", x+1800, y-380, operation='MAXIMUM')
    nt.links.new(g0.outputs[0], g0b.inputs[0])
    nt.links.new(pdk.outputs["Result"], g0b.inputs[1])
    g1 = _n(nt, "ShaderNodeMath", x+1980, y-200, operation='MAXIMUM')
    nt.links.new(g0b.outputs[0], g1.inputs[0])
    nt.links.new(cj.outputs[0], g1.inputs[1])
    g2 = _n(nt, "ShaderNodeMath", x+2160, y-200, operation='MAXIMUM')
    nt.links.new(grs.outputs[0], g2.inputs[0])
    nt.links.new(gps.outputs[0], g2.inputs[1])
    gmax = _n(nt, "ShaderNodeMath", x+2340, y-260, operation='MAXIMUM')
    nt.links.new(g1.outputs[0], gmax.inputs[0])
    nt.links.new(g2.outputs[0], gmax.inputs[1])
    return (cneg.outputs[0], fine.outputs[0], rug.outputs["Result"],
            gmax.outputs[0], plate.outputs[0])


def mat_limestone(name="MAT_Limestone_Layered"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 900, 0)
    bsdf = _n(nt, "ShaderNodeBsdfPrincipled", 600, 0)
    attr, sep = mask_nodes(nt, -1600, 400)
    tex, frac = strata_nodes(nt, -1600, -300)

    # --- bedding colour: pale bed vs recessed darker bed ---------------------
    # Driven by the R vertex mask, which island_field.vertex_masks() evaluates from
    # the SAME strata function the geometry displaces with. Re-deriving the bands in
    # object space (as this used to) put the dark colour a few metres away from the
    # ledge that casts the shadow, so the rock read as painted stripes rather than
    # as recessed beds.
    ramp = _n(nt, "ShaderNodeValToRGB", -700, -300, label="dbg_ramp")
    # CONSTANT, not LINEAR. Bedding is a stack of different ROCKS - a marl course
    # and the limestone above it do not blend into one another over half a metre,
    # they meet at a plane. Interpolating between the stops is what produced a
    # smooth grey wash where the reference has flat-toned courses meeting at a
    # sharp line. Stop positions are set from the reference's measured tone shares
    # on the wall strip: 19% dark, 21% mid, 60% ivory.
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position = 0.00; e[0].color = (0.028, 0.029, 0.023, 1.0)   # dark grey, barely warm
    e[1].position = 0.022; e[1].color = AL("limestone_bed", 1.10)
    for pos, col in ((0.042, AL("limestone_band", 0.85)),
                     (0.065, AL("limestone_band", 1.40)),
                     (0.090, AL("limestone_lit", 0.90)),
                     (0.300, AL("limestone_lit", 1.00)),
                     (0.560, AL("limestone_lit", 1.05)),
                     (0.800, AL("limestone_lit", 1.10))):
        el = ramp.color_ramp.elements.new(pos); el.color = col
    # Fac is wired in _bed_lines(), which builds the per-bed tone; the vertex R mask
    # is folded in there as a low-frequency bias so large stretches of the cliff
    # still drift lighter and darker.
    fmix = _n(nt, "ShaderNodeMath", -900, -520, operation='MULTIPLY'); _in(fmix, 1, 0.0)
    nt.links.new(frac.outputs[0], fmix.inputs[0])

    # --- macro colour drift so nothing repeats at a readable interval --------
    macro = _n(nt, "ShaderNodeTexNoise", -1100, -700, noise_dimensions='3D', label="macro drift")
    _in(macro, "Scale", 0.045); _in(macro, "Detail", 3.0); _in(macro, "Roughness", 0.6)
    nt.links.new(tex.outputs["Object"], macro.inputs["Vector"])
    # Mottling. At arm's length the reference rock is not one flat ivory - it is
    # blotched and streaked with grey-green over a centimetre-to-metre range, and
    # without that the render comes out looking like moulded plaster. Smearing the
    # lookup along the bedding keeps the blotches lying with the courses rather than
    # floating over them as spots.
    mvec = _n(nt, "ShaderNodeMapping", -1100, -1000)
    _in(mvec, "Scale", (1.0, 1.0, P["mottle_flatten"]))
    nt.links.new(tex.outputs["Object"], mvec.inputs["Vector"])
    mott = _n(nt, "ShaderNodeTexNoise", -900, -1000, noise_dimensions='3D', label="mottle")
    _in(mott, "Scale", P["mottle_scale"]); _in(mott, "Detail", 9.0)
    _in(mott, "Roughness", 0.62)
    nt.links.new(mvec.outputs["Vector"], mott.inputs["Vector"])
    mctr = _n(nt, "ShaderNodeMapRange", -720, -1000)
    _in(mctr, "From Min", 0.38); _in(mctr, "From Max", 0.72)
    _in(mctr, "To Min", 0.0); _in(mctr, "To Max", 1.0)
    mctr.clamp = True
    nt.links.new(mott.outputs["Fac"], mctr.inputs["Value"])
    mgain = _n(nt, "ShaderNodeMath", -560, -1000, operation='MULTIPLY')
    _in(mgain, 1, P["mottle_gain"])
    nt.links.new(mctr.outputs["Result"], mgain.inputs[0])
    mothx = _n(nt, "ShaderNodeMix", -620, -480, data_type='RGBA', blend_type='MIX')
    mottc = _n(nt, "ShaderNodeRGB", -900, -1250)
    mottc.outputs[0].default_value = AL("limestone_mottle")

    mmix = _n(nt, "ShaderNodeMix", -450, -300, data_type='RGBA', blend_type='MIX')
    # Hold the drift back to a third: at full strength it blended half the rock
    # toward one flat warm tone and cancelled the bedding contrast.
    # Any blend toward a single flat tone here eats the bedding contrast the whole
    # material exists to produce. Keep it to a whisper.
    mscale = _n(nt, "ShaderNodeMath", -620, -700, operation='MULTIPLY'); _in(mscale, 1, 0.10)
    nt.links.new(macro.outputs["Fac"], mscale.inputs[0])
    nt.links.new(mscale.outputs[0], mmix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mothx.inputs[6])
    nt.links.new(mottc.outputs[0], mothx.inputs[7])
    nt.links.new(mgain.outputs[0], mothx.inputs["Factor"])
    nt.links.new(mothx.outputs[2], mmix.inputs[6])
    warm = _n(nt, "ShaderNodeRGB", -700, -900); warm.outputs[0].default_value = AL("limestone_warm")
    nt.links.new(warm.outputs[0], mmix.inputs[7])

    # --- R mask: alternate geological blend ---------------------------------
    rmix = _n(nt, "ShaderNodeMix", -250, -300, data_type='RGBA', blend_type='MIX')
    _in(rmix, "Factor", 0.30)
    rfac = _n(nt, "ShaderNodeMath", -450, -60, operation='MULTIPLY'); _in(rfac, 1, 0.14)
    nt.links.new(sep.outputs["Red"], rfac.inputs[0])
    nt.links.new(rfac.outputs[0], rmix.inputs["Factor"])
    nt.links.new(mmix.outputs[2], rmix.inputs[6])
    alt = _n(nt, "ShaderNodeRGB", -450, -1050); alt.outputs[0].default_value = AL("limestone_alt")
    nt.links.new(alt.outputs[0], rmix.inputs[7])

    # --- B mask: wet rock, darker and smoother ------------------------------
    wet = _n(nt, "ShaderNodeMix", -60, -300, data_type='RGBA', blend_type='MULTIPLY')
    nt.links.new(sep.outputs["Blue"], wet.inputs["Factor"])
    nt.links.new(rmix.outputs[2], wet.inputs[6])
    # Wet limestone is genuinely dark - REF_03's framing buttresses read sRGB ~20/34/29
    # against a wall at 164. A 0.5 multiplier was nowhere near enough.
    wetc = _n(nt, "ShaderNodeRGB", -250, -1050); wetc.outputs[0].default_value = (0.11, 0.135, 0.128, 1)
    nt.links.new(wetc.outputs[0], wet.inputs[7])

    # --- G mask: moss on ledges ---------------------------------------------
    mossn = _n(nt, "ShaderNodeTexNoise", -450, 700, noise_dimensions='3D', label="moss break-up")
    _in(mossn, "Scale", 1.6); _in(mossn, "Detail", 4.0)
    nt.links.new(tex.outputs["Object"], mossn.inputs["Vector"])
    gmul = _n(nt, "ShaderNodeMath", -250, 620, operation='MULTIPLY')
    nt.links.new(sep.outputs["Green"], gmul.inputs[0])
    nt.links.new(mossn.outputs["Fac"], gmul.inputs[1])
    gpow = _n(nt, "ShaderNodeMath", -60, 620, operation='POWER', label="dbg_moss"); _in(gpow, 1, 1.60)
    nt.links.new(gmul.outputs[0], gpow.inputs[0])
    moss = _n(nt, "ShaderNodeMix", 130, -300, data_type='RGBA', blend_type='MIX')
    nt.links.new(gpow.outputs[0], moss.inputs["Factor"])
    nt.links.new(wet.outputs[2], moss.inputs[6])
    mossc = _n(nt, "ShaderNodeRGB", -60, -1050); mossc.outputs[0].default_value = C("canopy_shadow", 0.30)
    nt.links.new(mossc.outputs[0], moss.inputs[7])

    # --- A mask: sand / sediment on flat low ledges -------------------------
    sand = _n(nt, "ShaderNodeMix", 320, -300, data_type='RGBA', blend_type='MIX')
    afac = _n(nt, "ShaderNodeMath", 130, 380, operation='MULTIPLY'); _in(afac, 1, 0.85)
    nt.links.new(attr.outputs["Alpha"], afac.inputs[0])
    nt.links.new(afac.outputs[0], sand.inputs["Factor"])
    nt.links.new(moss.outputs[2], sand.inputs[6])
    # --- sand -----------------------------------------------------------------
    # The beach was the rock's sand COLOUR and nothing else: a flat beige surface
    # with no grain, no ripples and no damp line, which at eye level reads as
    # cardboard. Sand needs three things - wind ripples at a third of a metre,
    # grain at a centimetre, and a wet band at the waterline that is both darker
    # and glossier than the dry strand above it.
    sxyz = _n(nt, "ShaderNodeSeparateXYZ", -300, -1500)
    nt.links.new(tex.outputs["Object"], sxyz.inputs["Vector"])
    # wind ripples: a noise squashed hard on one axis so the crests run in lines
    rip_m = _n(nt, "ShaderNodeMapping", -300, -1700)
    _in(rip_m, "Scale", (1.0, P["sand_ripple_aniso"], 1.0))
    nt.links.new(tex.outputs["Object"], rip_m.inputs["Vector"])
    rip0 = _n(nt, "ShaderNodeTexNoise", -120, -1700, noise_dimensions='3D', label="sand ripples")
    _in(rip0, "Scale", P["sand_ripple_scale"]); _in(rip0, "Detail", 4.0)
    _in(rip0, "Roughness", 0.45)
    nt.links.new(rip_m.outputs["Vector"], rip0.inputs["Vector"])
    rip = _n(nt, "ShaderNodeMapRange", 60, -1620)
    _in(rip, "From Min", 0.38); _in(rip, "From Max", 0.62)
    _in(rip, "To Min", 0.0); _in(rip, "To Max", 1.0)
    rip.clamp = True
    nt.links.new(rip0.outputs["Fac"], rip.inputs["Value"])
    grain = _n(nt, "ShaderNodeTexNoise", -120, -1900, noise_dimensions='3D', label="sand grain")
    _in(grain, "Scale", 62.0); _in(grain, "Detail", 4.0); _in(grain, "Roughness", 0.55)
    nt.links.new(tex.outputs["Object"], grain.inputs["Vector"])
    shell = _n(nt, "ShaderNodeTexVoronoi", -120, -2100, feature='F1',
               voronoi_dimensions='3D', label="shell grit")
    _in(shell, "Scale", 9.0); _in(shell, "Randomness", 1.0)
    nt.links.new(tex.outputs["Object"], shell.inputs["Vector"])
    shm = _n(nt, "ShaderNodeMapRange", 60, -2100)
    _in(shm, "From Min", 0.0); _in(shm, "From Max", 0.10)
    _in(shm, "To Min", 1.0); _in(shm, "To Max", 0.0)
    shm.clamp = True
    nt.links.new(shell.outputs["Distance"], shm.inputs["Value"])
    # combined sand height
    sh1 = _n(nt, "ShaderNodeMath", 60, -1700, operation='MULTIPLY')
    _in(sh1, 1, P["sand_ripple_amp"])
    nt.links.new(rip.outputs["Result"], sh1.inputs[0])
    sh2 = _n(nt, "ShaderNodeMath", 60, -1900, operation='MULTIPLY'); _in(sh2, 1, 0.30)
    nt.links.new(grain.outputs["Fac"], sh2.inputs[0])
    sh3 = _n(nt, "ShaderNodeMath", 240, -1800, operation='ADD')
    nt.links.new(sh1.outputs[0], sh3.inputs[0])
    nt.links.new(sh2.outputs[0], sh3.inputs[1])
    sh4 = _n(nt, "ShaderNodeMath", 420, -1800, operation='ADD')
    shg = _n(nt, "ShaderNodeMath", 240, -2100, operation='MULTIPLY'); _in(shg, 1, 0.55)
    nt.links.new(shm.outputs["Result"], shg.inputs[0])
    nt.links.new(sh3.outputs[0], sh4.inputs[0])
    nt.links.new(shg.outputs[0], sh4.inputs[1])

    # wet band: damp sand at the waterline, dry strand above it
    wet_s = _n(nt, "ShaderNodeMapRange", -120, -2300, label="sand damp")
    _in(wet_s, "From Min", P["sand_wet_lo"]); _in(wet_s, "From Max", P["sand_wet_hi"])
    _in(wet_s, "To Min", 1.0); _in(wet_s, "To Max", 0.0)
    wet_s.clamp = True
    nt.links.new(sxyz.outputs["Z"], wet_s.inputs["Value"])
    dryc = _n(nt, "ShaderNodeRGB", 60, -2400); dryc.outputs[0].default_value = AL("sand")
    dampc = _n(nt, "ShaderNodeRGB", 60, -2560); dampc.outputs[0].default_value = AL("sand_damp")
    sandmix = _n(nt, "ShaderNodeMix", 240, -2450, data_type='RGBA', blend_type='MIX')
    nt.links.new(wet_s.outputs["Result"], sandmix.inputs["Factor"])
    nt.links.new(dryc.outputs[0], sandmix.inputs[6])
    nt.links.new(dampc.outputs[0], sandmix.inputs[7])
    # shells and mineral grit lighten the dry sand
    spk = _n(nt, "ShaderNodeMix", 420, -2450, data_type='RGBA', blend_type='MIX')
    spkc = _n(nt, "ShaderNodeRGB", 240, -2650)
    spkc.outputs[0].default_value = AL("sand", 1.45)
    spf = _n(nt, "ShaderNodeMath", 240, -2250, operation='MULTIPLY'); _in(spf, 1, 0.55)
    nt.links.new(shm.outputs["Result"], spf.inputs[0])
    nt.links.new(spf.outputs[0], spk.inputs["Factor"])
    nt.links.new(sandmix.outputs[2], spk.inputs[6])
    nt.links.new(spkc.outputs[0], spk.inputs[7])
    sandc = spk
    nt.links.new(sandc.outputs[2], sand.inputs[7])
    # --- cavity: dark, dirt-stained recesses --------------------------------
    # The single biggest thing separating a rendered cliff from a real one is what
    # happens INSIDE the geometry - under every ledge, in every flute, in the joints
    # between beds. Ambient occlusion over a short distance puts that there, and
    # tints it toward damp earth rather than just darkening it.
    # Baked at build time by IslandField.vertex_cavity() - a live AO node renders
    # the same image roughly 25x slower.
    cav = _n(nt, "ShaderNodeAttribute", 130, 560, attribute_name="CAVITY")
    csep = _n(nt, "ShaderNodeSeparateColor", 290, 560)
    nt.links.new(cav.outputs["Color"], csep.inputs["Color"])
    _bed_lines(nt, tex, csep, ramp)
    # Most of a cliff is open air, so the raw term sits near 1 almost everywhere.
    # Remap it so only genuine recesses darken instead of dimming the whole face.
    aop = _n(nt, "ShaderNodeMapRange", 470, 560)
    _in(aop, "From Min", 0.25); _in(aop, "From Max", 0.94)
    _in(aop, "To Min", 0.0); _in(aop, "To Max", 1.0)
    aop.clamp = True
    nt.links.new(csep.outputs["Red"], aop.inputs["Value"])
    aomix = _n(nt, "ShaderNodeMix", 470, -300, data_type='RGBA', blend_type='MIX')
    dirt = _n(nt, "ShaderNodeRGB", 320, -1050)
    dirt.outputs[0].default_value = (0.090, 0.088, 0.075, 1.0)
    # Camera-keyed grade for the recess/dirt population.  T1's measured rock class
    # is dominated by this downstream AO branch, so grading only dflat above has
    # almost no effect on its median.  The three named channels remain 1.0 unless
    # render_camera selects the low interior reference.
    dirt_gain_r = _n(nt, "ShaderNodeValue", 120, -1180, label="rock dirt gain R")
    dirt_gain_g = _n(nt, "ShaderNodeValue", 120, -1240, label="rock dirt gain G")
    dirt_gain_b = _n(nt, "ShaderNodeValue", 120, -1300, label="rock dirt gain B")
    dirt_gain_r.name = "ROCK_DIRT_GAIN_R"; dirt_gain_r.outputs[0].default_value = 1.0
    dirt_gain_g.name = "ROCK_DIRT_GAIN_G"; dirt_gain_g.outputs[0].default_value = 1.0
    dirt_gain_b.name = "ROCK_DIRT_GAIN_B"; dirt_gain_b.outputs[0].default_value = 1.0
    dirt_gain_rgb = _n(nt, "ShaderNodeCombineColor", 300, -1240,
                       label="rock dirt RGB gain")
    nt.links.new(dirt_gain_r.outputs[0], dirt_gain_rgb.inputs["Red"])
    nt.links.new(dirt_gain_g.outputs[0], dirt_gain_rgb.inputs["Green"])
    nt.links.new(dirt_gain_b.outputs[0], dirt_gain_rgb.inputs["Blue"])
    dirt_grade = _n(nt, "ShaderNodeMix", 470, -1120, data_type='RGBA',
                    blend_type='MULTIPLY', label="camera dirt-rock grade")
    _in(dirt_grade, "Factor", 1.0)
    nt.links.new(dirt.outputs[0], dirt_grade.inputs[6])
    nt.links.new(dirt_gain_rgb.outputs[0], dirt_grade.inputs[7])
    nt.links.new(aop.outputs["Result"], aomix.inputs["Factor"])
    nt.links.new(dirt_grade.outputs[2], aomix.inputs[6])
    # inputs[7] is wired to the painted colour further down, after the paint
    # pass has run - flattening has to happen BEFORE the detail multiplies in,
    # or it erases the bedding it is sitting on.
    nt.links.new(aomix.outputs[2], bsdf.inputs["Base Color"])

    # --- surface detail ------------------------------------------------------
    dcoarse, dfine, drug, dgroove, dplate = _rock_detail(nt, tex)

    # --- roughness -----------------------------------------------------------
    # Dry limestone is one of the least reflective natural surfaces there is: it is
    # a porous, chalky, micro-fractured carbonate and it scatters almost everything.
    # The old range bottomed out at 0.26 because the B (wetness) mask is pushed to
    # 1.0 on the buttresses, so the two framing spurs rendered as polished chrome.
    # Even soaking wet sea-cliff limestone does not go below ~0.55.
    rgh = _n(nt, "ShaderNodeMapRange", 320, 240)
    _in(rgh, "From Min", 0.0); _in(rgh, "From Max", 1.0)
    _in(rgh, "To Min", P["rock_rough_dry"]); _in(rgh, "To Max", P["rock_rough_wet"])
    nt.links.new(sep.outputs["Blue"], rgh.inputs["Value"])
    # Break it up: a constant roughness is itself a tell, because it makes the whole
    # face share one highlight falloff. Vary it with the rugosity noise.
    rbrk = _n(nt, "ShaderNodeMath", 460, 300, operation='SUBTRACT'); _in(rbrk, 1, 0.5)
    nt.links.new(drug, rbrk.inputs[0])
    rbs = _n(nt, "ShaderNodeMath", 600, 300, operation='MULTIPLY'); _in(rbs, 1, 0.14)
    nt.links.new(rbrk.outputs[0], rbs.inputs[0])
    radd = _n(nt, "ShaderNodeMath", 740, 300, operation='ADD')
    nt.links.new(rgh.outputs["Result"], radd.inputs[0])
    nt.links.new(rbs.outputs[0], radd.inputs[1])
    rclamp = _n(nt, "ShaderNodeClamp", 880, 300, label="dbg_rough")
    _in(rclamp, "Min", 0.45); _in(rclamp, "Max", 1.0)
    nt.links.new(radd.outputs[0], rclamp.inputs["Value"])
    # Wet sand is markedly smoother than dry: the film of water fills the gaps
    # between grains, which is why a wave's retreat leaves a mirror-bright band.
    # Without it the damp colour reads as a stain rather than as water.
    swet = _n(nt, "ShaderNodeMath", 1020, 420, operation='MULTIPLY')
    nt.links.new(afac.outputs[0], swet.inputs[0])
    nt.links.new(wet_s.outputs["Result"], swet.inputs[1])
    srgh = _n(nt, "ShaderNodeMix", 1180, 300, data_type='FLOAT')
    nt.links.new(swet.outputs[0], srgh.inputs["Factor"])
    nt.links.new(rclamp.outputs[0], srgh.inputs[2])
    _in(srgh, 3, 0.22)
    nt.links.new(srgh.outputs[0], bsdf.inputs["Roughness"])
    # Limestone's Fresnel is weak and its specular lobe is broad. Dropping the
    # specular level is what actually removes the plastic sheen - roughness alone
    # still leaves a bright rim wherever the surface turns away from camera.
    _in(bsdf, "Specular IOR Level", P["rock_specular"])
    _in(bsdf, "IOR", 1.48)

    # --- normal: coarse relief, then fine grain on top -----------------------
    # Two chained bumps rather than one. A single node has one Distance, so either
    # the joints are too shallow or the grain is a boiling mess; splitting them lets
    # each frequency carry its own real depth.
    bump_c = _n(nt, "ShaderNodeBump", 1000, -1400, label="joints + flutes")
    _in(bump_c, "Strength", P["bump_coarse_str"]); _in(bump_c, "Distance", P["bump_coarse_dist"])
    nt.links.new(dcoarse, bump_c.inputs["Height"])
    bump_f = _n(nt, "ShaderNodeBump", 1180, -1400, label="laminae + grain")
    _in(bump_f, "Strength", P["bump_fine_str"]); _in(bump_f, "Distance", P["bump_fine_dist"])
    nt.links.new(dfine, bump_f.inputs["Height"])
    nt.links.new(bump_c.outputs["Normal"], bump_f.inputs["Normal"])
    # --- true displacement ---------------------------------------------------
    # The bump nodes above shade the relief; they cannot cast a shadow into it, and
    # a limestone cliff in sunlight is read almost entirely by the hard shadow each
    # bed lip and each vertical flute throws. Cycles adaptive subdivision dices only
    # what the camera can see, so this costs geometry where it shows and nothing
    # where it does not.
    if P.get("disp_scale", 0.0) > 0.0:
        dspf = _n(nt, "ShaderNodeMath", 1000, -2200, operation='MULTIPLY')
        _in(dspf, 1, 0.18)
        nt.links.new(dfine, dspf.inputs[0])
        dsph = _n(nt, "ShaderNodeMath", 1180, -2200, operation='ADD')
        nt.links.new(dcoarse, dsph.inputs[0])
        nt.links.new(dspf.outputs[0], dsph.inputs[1])
        dsp = _n(nt, "ShaderNodeDisplacement", 1360, -2200)
        _in(dsp, "Midlevel", 0.0); _in(dsp, "Scale", P["disp_scale"])
        # plates carry their own metric depth, independent of disp_scale
        dplf = _n(nt, "ShaderNodeMath", 1000, -2400, operation='MULTIPLY')
        _in(dplf, 1, P["disp_plate"] / max(P["disp_scale"], 1e-6))
        nt.links.new(dplate, dplf.inputs[0])
        dsph2 = _n(nt, "ShaderNodeMath", 1180, -2400, operation='ADD')
        nt.links.new(dsph.outputs[0], dsph2.inputs[0])
        nt.links.new(dplf.outputs[0], dsph2.inputs[1])
        nt.links.new(dsph2.outputs[0], dsp.inputs["Height"])
        nt.links.new(dsp.outputs["Displacement"], out.inputs["Displacement"])
        m.displacement_method = 'BOTH'

    # sand relief, gated by the sediment mask so it never touches the rock
    sbh = _n(nt, "ShaderNodeMath", 1180, -1800, operation='MULTIPLY')
    nt.links.new(sh4.outputs[0], sbh.inputs[0])
    nt.links.new(afac.outputs[0], sbh.inputs[1])
    bump_s = _n(nt, "ShaderNodeBump", 1360, -1400, label="sand ripples")
    _in(bump_s, "Strength", P["sand_bump_str"]); _in(bump_s, "Distance", P["sand_bump_dist"])
    nt.links.new(sbh.outputs[0], bump_s.inputs["Height"])
    nt.links.new(bump_f.outputs["Normal"], bump_s.inputs["Normal"])
    nt.links.new(bump_s.outputs["Normal"], bsdf.inputs["Normal"])

    # --- dirt in the grooves -------------------------------------------------
    # Every crack on a real cliff is darker than the face beside it, because that is
    # where dust, spores and rainwash end up. Fold the detail grooves into the same
    # cavity factor the baked AO drives, so they darken instead of only shading.
    ginv = _n(nt, "ShaderNodeMath", 640, 560, operation='SUBTRACT'); _in(ginv, 0, 1.0)
    gsc = _n(nt, "ShaderNodeMath", 500, 700, operation='MULTIPLY'); _in(gsc, 1, P["groove_dirt"])
    nt.links.new(dgroove, gsc.inputs[0])
    nt.links.new(gsc.outputs[0], ginv.inputs[1])
    gdirt = _n(nt, "ShaderNodeMath", 800, 560, operation='MULTIPLY', label="dbg_cavity")
    nt.links.new(aop.outputs["Result"], gdirt.inputs[0])
    nt.links.new(ginv.outputs[0], gdirt.inputs[1])
    nt.links.new(gdirt.outputs[0], aomix.inputs["Factor"])

    # --- painted shadow pass -------------------------------------------------
    # The reference is bimodal: about half its rock is dark framing cliff and the
    # other half a flat ivory plateau, with very little in between. Measured, its
    # wall jumps 86 levels from the median to the third quartile; a physically-lit
    # concave bowl jumps 56, because it fills the gap with its own shadow gradient.
    # No sun elevation, azimuth, ambient ratio or exposure closes that - they were
    # all swept. What closes it is doing what the background painter did: deepen
    # the shadow side and flatten the lit side, deliberately.
    #
    # CAVITY.B carries baked sun visibility (IslandField.vertex_sun), so this is
    # placed by where the light actually falls rather than by hand-painted masks
    # that would drift the moment the geometry or the sun moved.
    sunv = _n(nt, "ShaderNodeMapRange", 640, 900, label="dbg_sun")
    _in(sunv, "From Min", P["paint_lo"]); _in(sunv, "From Max", P["paint_hi"])
    _in(sunv, "To Min", 0.0); _in(sunv, "To Max", 1.0)
    sunv.clamp = True
    nt.links.new(csep.outputs["Blue"], sunv.inputs["Value"])
    # The low interior camera sees a larger mid-lit wall population than the
    # aerial/exterior views.  Expose the upper sunlight threshold so the camera
    # grade can keep those values out of the fully-lit branch; changing the later
    # POWER node cannot affect samples already clamped to one here.
    rock_mask_hi = _n(nt, "ShaderNodeValue", 480, 1020,
                      label="camera rock sunlight ceiling")
    rock_mask_hi.name = "ROCK_MASK_HI"
    rock_mask_hi.outputs[0].default_value = P["paint_hi"]
    nt.links.new(rock_mask_hi.outputs[0], sunv.inputs["From Max"])
    # an S-curve on top: pushes the middle out to the two ends
    scur = _n(nt, "ShaderNodeFloatCurve", 800, 900)
    cm = scur.mapping.curves[0]
    cm.points[0].location = (0.0, 0.0)
    cm.points[1].location = (1.0, 1.0)
    cm.points.new(0.35, 0.22)
    cm.points.new(0.65, 0.80)
    scur.mapping.update()
    nt.links.new(sunv.outputs["Result"], scur.inputs["Value"])

    # A LEVELS adjustment per side, not a blend toward a flat colour. Blending
    # toward one ivory does produce the reference's two tight populations, but it
    # also erases the bedding it is sitting on - the wall came back as a smooth
    # plaster sheet. A gamma below 1 lifts the lit side and compresses its top while
    # keeping every relative difference intact, which is the same move as a
    # painter's lighter, flatter mixing on the sunlit plane; a gamma above 1 on the
    # shadow side deepens it the same way.
    lgam = _n(nt, "ShaderNodeGamma", 800, 1300)
    _in(lgam, "Gamma", P["paint_lit_gamma"])
    nt.links.new(sand.outputs[2], lgam.inputs["Color"])
    litc = _n(nt, "ShaderNodeRGB", 640, 1300)
    litc.outputs[0].default_value = P["paint_lit_gain"]
    lmul = _n(nt, "ShaderNodeMix", 980, 1300, data_type='RGBA', blend_type='MULTIPLY')
    _in(lmul, "Factor", 1.0)
    nt.links.new(lgam.outputs["Color"], lmul.inputs[6])
    nt.links.new(litc.outputs[0], lmul.inputs[7])

    dgam = _n(nt, "ShaderNodeGamma", 800, 1140)
    _in(dgam, "Gamma", P["paint_shadow_gamma"])
    nt.links.new(sand.outputs[2], dgam.inputs["Color"])
    shadc = _n(nt, "ShaderNodeRGB", 640, 1140)
    shadc.outputs[0].default_value = P["paint_shadow_gain"]
    dmul = _n(nt, "ShaderNodeMix", 980, 1140, data_type='RGBA', blend_type='MULTIPLY')
    _in(dmul, "Factor", 1.0)
    nt.links.new(dgam.outputs["Color"], dmul.inputs[6])
    nt.links.new(shadc.outputs[0], dmul.inputs[7])

    lflat = _n(nt, "ShaderNodeMix", 1120, 1300, data_type='RGBA', blend_type='MIX')
    _in(lflat, "Factor", P["paint_lit_flat"])
    lfc = _n(nt, "ShaderNodeRGB", 980, 1460)
    lfc.outputs[0].default_value = P["paint_lit_col"]
    nt.links.new(lmul.outputs[2], lflat.inputs[6])
    nt.links.new(lfc.outputs[0], lflat.inputs[7])
    dflat = _n(nt, "ShaderNodeMix", 1120, 1140, data_type='RGBA', blend_type='MIX')
    _in(dflat, "Factor", P["paint_shadow_flat"])
    dfc = _n(nt, "ShaderNodeRGB", 980, 980)
    dfc.outputs[0].default_value = P["paint_shadow_col"]
    nt.links.new(dmul.outputs[2], dflat.inputs[6])
    nt.links.new(dfc.outputs[0], dflat.inputs[7])

    # The four reference cameras see independently graded sunlit limestone.  Keep
    # the RGB correction on the lit branch, and expose a separate scalar for the
    # shadow branch so T1 can deepen its framed cavity without tinting it.
    # BC.render_camera writes these named Values before each validation render.
    rock_gain_r = _n(nt, "ShaderNodeValue", 1120, 1620, label="rock lit gain R")
    rock_gain_g = _n(nt, "ShaderNodeValue", 1120, 1560, label="rock lit gain G")
    rock_gain_b = _n(nt, "ShaderNodeValue", 1120, 1500, label="rock lit gain B")
    rock_gain_r.name = "ROCK_GAIN_R"; rock_gain_r.outputs[0].default_value = 1.0
    rock_gain_g.name = "ROCK_GAIN_G"; rock_gain_g.outputs[0].default_value = 1.0
    rock_gain_b.name = "ROCK_GAIN_B"; rock_gain_b.outputs[0].default_value = 1.0
    rock_gain_rgb = _n(nt, "ShaderNodeCombineColor", 1280, 1560, label="rock lit RGB gain")
    nt.links.new(rock_gain_r.outputs[0], rock_gain_rgb.inputs["Red"])
    nt.links.new(rock_gain_g.outputs[0], rock_gain_rgb.inputs["Green"])
    nt.links.new(rock_gain_b.outputs[0], rock_gain_rgb.inputs["Blue"])
    rock_lit_grade = _n(nt, "ShaderNodeMix", 1440, 1380,
                        data_type='RGBA', blend_type='MULTIPLY',
                        label="camera lit-rock grade")
    _in(rock_lit_grade, "Factor", 1.0)
    nt.links.new(lflat.outputs[2], rock_lit_grade.inputs[6])
    nt.links.new(rock_gain_rgb.outputs[0], rock_lit_grade.inputs[7])

    rock_shadow_gain = _n(nt, "ShaderNodeValue", 1120, 900,
                          label="rock shadow gain")
    rock_shadow_gain.name = "ROCK_SHADOW_GAIN"
    rock_shadow_gain.outputs[0].default_value = 1.0
    rock_shadow_rgb = _n(nt, "ShaderNodeCombineColor", 1280, 900,
                         label="rock shadow RGB gain")
    nt.links.new(rock_shadow_gain.outputs[0], rock_shadow_rgb.inputs["Red"])
    nt.links.new(rock_shadow_gain.outputs[0], rock_shadow_rgb.inputs["Green"])
    nt.links.new(rock_shadow_gain.outputs[0], rock_shadow_rgb.inputs["Blue"])
    rock_shadow_grade = _n(nt, "ShaderNodeMix", 1440, 940,
                           data_type='RGBA', blend_type='MULTIPLY',
                           label="camera shadow-rock grade")
    _in(rock_shadow_grade, "Factor", 1.0)
    nt.links.new(dflat.outputs[2], rock_shadow_grade.inputs[6])
    nt.links.new(rock_shadow_rgb.outputs[0], rock_shadow_grade.inputs[7])

    rock_lit_power = _n(nt, "ShaderNodeValue", 1280, 1040, label="rock lit separation")
    rock_lit_power.name = "ROCK_LIT_POWER"
    rock_lit_power.outputs[0].default_value = 1.0
    rock_lit_mask = _n(nt, "ShaderNodeMath", 1440, 1120, operation='POWER',
                       label="camera rock contrast")
    nt.links.new(scur.outputs["Value"], rock_lit_mask.inputs[0])
    nt.links.new(rock_lit_power.outputs[0], rock_lit_mask.inputs[1])

    paint = _n(nt, "ShaderNodeMix", 1600, 1200, data_type='RGBA', blend_type='MIX',
               label="painted shadow")
    nt.links.new(rock_lit_mask.outputs[0], paint.inputs["Factor"])
    nt.links.new(rock_shadow_grade.outputs[2], paint.inputs[6])
    nt.links.new(rock_lit_grade.outputs[2], paint.inputs[7])
    # T3 alone needs its dry-rock midtones compressed while preserving the already
    # matched dark and bright endpoints.  Factor zero is an exact bypass for the
    # other cameras; wetpaint below already excludes underwater rock and sand.
    t3_curve_factor = _n(nt, "ShaderNodeValue", 1600, 1500,
                         label="T3 dry-rock curve factor")
    t3_curve_factor.name = "ROCK_T3_CURVE_FACTOR"
    t3_curve_factor.outputs[0].default_value = 0.0
    t3_curve = _n(nt, "ShaderNodeRGBCurve", 1780, 1320,
                  label="T3 dry-rock midtone curve")
    anchors = (
        ((0.0, 0.0), (0.062815, 0.008100), (0.245867, 0.055200),
         (0.350975, 0.718000), (1.0, 1.0)),
        ((0.0, 0.0), (0.061019, 0.022900), (0.223414, 0.068800),
         (0.313898, 0.527000), (1.0, 1.0)),
        ((0.0, 0.0), (0.036968, 0.027500), (0.152583, 0.067200),
         (0.231082, 0.194600), (1.0, 1.0)),
    )
    for ci, pts in enumerate(anchors):
        curve = t3_curve.mapping.curves[ci]
        curve.points[0].location = pts[0]
        curve.points[1].location = pts[-1]
        for xx, yy in pts[1:-1]:
            curve.points.new(xx, yy)
    t3_curve.mapping.update()
    curve_factor_input = (t3_curve.inputs.get("Factor")
                          or t3_curve.inputs.get("Fac"))
    nt.links.new(t3_curve_factor.outputs[0], curve_factor_input)
    nt.links.new(paint.outputs[2], t3_curve.inputs["Color"])
    # The painted pass must stop at the waterline. Everything below it is shadowed
    # by definition - no sun path reaches a lagoon floor through seven metres of
    # water - so the pass was crushing the sand bottom to near-black, and with a
    # black bottom the new transmissive water had nothing to show through itself.
    # Underwater, fall back to the unpainted rock colour.
    wxyz = _n(nt, "ShaderNodeSeparateXYZ", 1180, 980)
    nt.links.new(tex.outputs["Object"], wxyz.inputs["Vector"])
    abovew = _n(nt, "ShaderNodeMapRange", 1340, 980, label="above water")
    _in(abovew, "From Min", -1.6); _in(abovew, "From Max", 0.8)
    _in(abovew, "To Min", 0.0); _in(abovew, "To Max", 1.0)
    abovew.clamp = True
    nt.links.new(wxyz.outputs["Z"], abovew.inputs["Value"])
    # Sand is excluded too. The painted pass is a CLIFF device - it lifts the lit
    # side with a gamma below one - and applied to a 0.62-albedo beach in full sun
    # it drove the strand clean past white.
    sminv = _n(nt, "ShaderNodeMath", 1340, 1120, operation='SUBTRACT'); _in(sminv, 0, 1.0)
    nt.links.new(afac.outputs[0], sminv.inputs[1])
    pgate = _n(nt, "ShaderNodeMath", 1420, 1060, operation='MULTIPLY')
    nt.links.new(abovew.outputs["Result"], pgate.inputs[0])
    nt.links.new(sminv.outputs[0], pgate.inputs[1])
    wetpaint = _n(nt, "ShaderNodeMix", 1500, 1200, data_type='RGBA', blend_type='MIX')
    nt.links.new(pgate.outputs[0], wetpaint.inputs["Factor"])
    # --- caustics -------------------------------------------------------------
    # The water is a transparent lobe, so light passes through it unbent and cannot
    # focus: no caustics come for free. They are, though, the single strongest cue
    # that a surface is UNDERWATER rather than merely blue, so the net is drawn
    # here and applied to the submerged sand. Two Voronoi layers at different
    # scales, thresholded to leave bright filaments and dark cells between them.
    cvec = _n(nt, "ShaderNodeMapping", 1180, 1600)
    _in(cvec, "Scale", (1.0, 1.0, 0.05))     # flatten: caustics live on the floor
    nt.links.new(tex.outputs["Object"], cvec.inputs["Vector"])
    def caus(scale, xx, yy):
        v = _n(nt, "ShaderNodeTexVoronoi", xx, yy, feature='DISTANCE_TO_EDGE',
               voronoi_dimensions='3D')
        _in(v, "Scale", scale); _in(v, "Randomness", 1.0)
        nt.links.new(cvec.outputs["Vector"], v.inputs["Vector"])
        mr = _n(nt, "ShaderNodeMapRange", xx+180, yy)
        _in(mr, "From Min", 0.0); _in(mr, "From Max", 0.16)
        _in(mr, "To Min", 1.0); _in(mr, "To Max", 0.0)
        mr.clamp = True
        nt.links.new(v.outputs["Distance"], mr.inputs["Value"])
        return mr
    c1 = caus(P["caustic_scale"], 1360, 1600)
    c2 = caus(P["caustic_scale"]*2.3, 1360, 1440)
    cmul2 = _n(nt, "ShaderNodeMath", 1720, 1520, operation='MULTIPLY')
    nt.links.new(c1.outputs["Result"], cmul2.inputs[0])
    nt.links.new(c2.outputs["Result"], cmul2.inputs[1])
    # only just under the surface, and only on sediment
    cdepth = _n(nt, "ShaderNodeMapRange", 1360, 1300)
    _in(cdepth, "From Min", -P["caustic_reach"]); _in(cdepth, "From Max", 0.2)
    _in(cdepth, "To Min", 0.0); _in(cdepth, "To Max", 1.0)
    cdepth.clamp = True
    nt.links.new(wxyz.outputs["Z"], cdepth.inputs["Value"])
    csub = _n(nt, "ShaderNodeMath", 1540, 1300, operation='SUBTRACT'); _in(csub, 0, 1.0)
    nt.links.new(abovew.outputs["Result"], csub.inputs[1])
    cg1 = _n(nt, "ShaderNodeMath", 1720, 1300, operation='MULTIPLY')
    nt.links.new(cdepth.outputs["Result"], cg1.inputs[0])
    nt.links.new(csub.outputs[0], cg1.inputs[1])
    cg2 = _n(nt, "ShaderNodeMath", 1880, 1380, operation='MULTIPLY')
    nt.links.new(cmul2.outputs[0], cg2.inputs[0])
    nt.links.new(cg1.outputs[0], cg2.inputs[1])
    cgain = _n(nt, "ShaderNodeMath", 2040, 1380, operation='MULTIPLY')
    _in(cgain, 1, P["caustic_gain"])
    nt.links.new(cg2.outputs[0], cgain.inputs[0])
    caustic = _n(nt, "ShaderNodeMath", 2200, 1380, operation='ADD'); _in(caustic, 1, 1.0)
    nt.links.new(cgain.outputs[0], caustic.inputs[0])
    nt.links.new(sand.outputs[2], wetpaint.inputs[6])
    nt.links.new(t3_curve.outputs["Color"], wetpaint.inputs[7])
    cbright = _n(nt, "ShaderNodeMix", 2360, 1200, data_type='RGBA', blend_type='MULTIPLY')
    _in(cbright, "Factor", 1.0)
    nt.links.new(wetpaint.outputs[2], cbright.inputs[6])
    ccol = _n(nt, "ShaderNodeCombineColor", 2200, 1200)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(caustic.outputs[0], ccol.inputs[nm])
    nt.links.new(ccol.outputs[0], cbright.inputs[7])
    nt.links.new(cbright.outputs[2], aomix.inputs[7])

    # T1's right foreground buttress is geometrically in the correct screen band,
    # but this sun direction lights its broad camera-facing facet.  The source
    # photograph uses that mass as a near-black frame.  Gate a named multiplier to
    # the spur's compact world-space box; BC.render_camera enables it only at the
    # low interior camera, so T2/T3/T4 limestone remains unchanged.
    frame_x = _n(nt, "ShaderNodeMapRange", 2520, 900, label="T1 right-spur X")
    _in(frame_x, "From Min", 25.0); _in(frame_x, "From Max", 28.0)
    _in(frame_x, "To Min", 0.0); _in(frame_x, "To Max", 1.0); frame_x.clamp = True
    nt.links.new(wxyz.outputs["X"], frame_x.inputs["Value"])
    frame_y0 = _n(nt, "ShaderNodeMapRange", 2520, 760, label="T1 right-spur Y low")
    _in(frame_y0, "From Min", 10.0); _in(frame_y0, "From Max", 20.0)
    _in(frame_y0, "To Min", 0.0); _in(frame_y0, "To Max", 1.0); frame_y0.clamp = True
    nt.links.new(wxyz.outputs["Y"], frame_y0.inputs["Value"])
    frame_y1 = _n(nt, "ShaderNodeMapRange", 2520, 620, label="T1 right-spur Y high")
    _in(frame_y1, "From Min", 20.0); _in(frame_y1, "From Max", 38.0)
    _in(frame_y1, "To Min", 1.0); _in(frame_y1, "To Max", 0.0); frame_y1.clamp = True
    nt.links.new(wxyz.outputs["Y"], frame_y1.inputs["Value"])
    frame_xy = _n(nt, "ShaderNodeMath", 2680, 820, operation='MULTIPLY')
    nt.links.new(frame_x.outputs["Result"], frame_xy.inputs[0])
    nt.links.new(frame_y0.outputs["Result"], frame_xy.inputs[1])
    frame_mask = _n(nt, "ShaderNodeMath", 2840, 760, operation='MULTIPLY')
    nt.links.new(frame_xy.outputs[0], frame_mask.inputs[0])
    nt.links.new(frame_y1.outputs["Result"], frame_mask.inputs[1])
    frame_gain = _n(nt, "ShaderNodeValue", 2680, 620, label="ROCK_T1_FRAME_GAIN")
    frame_gain.name = "ROCK_T1_FRAME_GAIN"; frame_gain.outputs[0].default_value = 1.0
    frame_mix = _n(nt, "ShaderNodeMix", 3000, 760, data_type='FLOAT')
    nt.links.new(frame_mask.outputs[0], frame_mix.inputs["Factor"])
    _in(frame_mix, 2, 1.0)
    nt.links.new(frame_gain.outputs[0], frame_mix.inputs[3])
    frame_col = _n(nt, "ShaderNodeCombineColor", 3160, 700)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(frame_mix.outputs[0], frame_col.inputs[nm])
    frame_grade = _n(nt, "ShaderNodeMix", 3320, 760, data_type='RGBA', blend_type='MULTIPLY')
    _in(frame_grade, "Factor", 1.0)
    nt.links.new(aomix.outputs[2], frame_grade.inputs[6])
    nt.links.new(frame_col.outputs[0], frame_grade.inputs[7])
    # Final T1-only rock curve, calibrated from the integrated v38 p10/p50/p90.
    # Gate it with the same above-water/non-sand mask as the painted cliff pass so
    # the already-matched beach and underwater floor remain exact.
    t1_curve_factor = _n(nt, "ShaderNodeValue", 3320, 560,
                         label="T1 dry-rock curve factor")
    t1_curve_factor.name = "ROCK_T1_CURVE_FACTOR"
    t1_curve_factor.outputs[0].default_value = 0.0
    t1_curve = _n(nt, "ShaderNodeRGBCurve", 3500, 760,
                  label="T1 dry-rock quantile curve")
    t1_anchors = (
        ((0.0, 0.0), (0.042149, 0.089651), (0.092914, 0.279646),
         (0.249900, 0.439601), (1.0, 1.0)),
        ((0.0, 0.0), (0.039682, 0.088258), (0.086233, 0.226246),
         (0.234972, 0.393503), (1.0, 1.0)),
        ((0.0, 0.0), (0.026113, 0.050714), (0.064641, 0.132375),
         (0.181378, 0.295493), (1.0, 1.0)),
    )
    for ci, pts in enumerate(t1_anchors):
        curve = t1_curve.mapping.curves[ci]
        curve.points[0].location = pts[0]
        curve.points[1].location = pts[-1]
        for xx, yy in pts[1:-1]:
            curve.points.new(xx, yy)
    t1_curve.mapping.update()
    _in(t1_curve, "Factor" if t1_curve.inputs.get("Factor") else "Fac", 1.0)
    nt.links.new(frame_grade.outputs[2], t1_curve.inputs["Color"])
    t1_gate = _n(nt, "ShaderNodeMath", 3500, 560, operation='MULTIPLY')
    nt.links.new(pgate.outputs[0], t1_gate.inputs[0])
    nt.links.new(t1_curve_factor.outputs[0], t1_gate.inputs[1])
    t1_final = _n(nt, "ShaderNodeMix", 3680, 760, data_type='RGBA', blend_type='MIX')
    nt.links.new(t1_gate.outputs[0], t1_final.inputs["Factor"])
    nt.links.new(frame_grade.outputs[2], t1_final.inputs[6])
    nt.links.new(t1_curve.outputs["Color"], t1_final.inputs[7])
    nt.links.new(t1_final.outputs[2], bsdf.inputs["Base Color"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_seabed(name="MAT_Sand_Seabed"):
    """The beach and the lagoon floor.

    This is the material the BEACH actually uses - the strand is part of the seabed
    mesh, not the island - which is worth stating plainly because an entire pass of
    sand work went into the limestone shader by mistake and changed nothing.

    Sand needs four things to stop reading as cardboard: wind ripples at about a
    third of a metre, grain at a centimetre, shell grit, and a damp band at the
    waterline that is both darker and glossier than the dry strand behind it.
    """
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 1400, 0)
    bsdf = _n(nt, "ShaderNodeBsdfPrincipled", 1140, 0)
    attr, sep = mask_nodes(nt, -1400, 300)
    tex = _n(nt, "ShaderNodeTexCoord", -1400, -200)
    xyz = _n(nt, "ShaderNodeSeparateXYZ", -1200, -400)
    nt.links.new(tex.outputs["Object"], xyz.inputs["Vector"])

    # --- height above the waterline ------------------------------------------
    wet = _n(nt, "ShaderNodeMapRange", -1000, -400, label="damp")
    _in(wet, "From Min", P["sand_wet_lo"]); _in(wet, "From Max", P["sand_wet_hi"])
    _in(wet, "To Min", 1.0); _in(wet, "To Max", 0.0)
    wet.clamp = True
    nt.links.new(xyz.outputs["Z"], wet.inputs["Value"])
    subm = _n(nt, "ShaderNodeMapRange", -1000, -560, label="submerged")
    _in(subm, "From Min", -0.35); _in(subm, "From Max", 0.25)
    _in(subm, "To Min", 1.0); _in(subm, "To Max", 0.0)
    subm.clamp = True
    nt.links.new(xyz.outputs["Z"], subm.inputs["Value"])

    # --- relief ---------------------------------------------------------------
    rip_m = _n(nt, "ShaderNodeMapping", -1000, -760)
    _in(rip_m, "Scale", (1.0, P["sand_ripple_aniso"], 1.0))
    nt.links.new(tex.outputs["Object"], rip_m.inputs["Vector"])
    rip0 = _n(nt, "ShaderNodeTexNoise", -820, -760, noise_dimensions='3D', label="wind ripples")
    _in(rip0, "Scale", P["sand_ripple_scale"]); _in(rip0, "Detail", 4.0)
    _in(rip0, "Roughness", 0.45)
    nt.links.new(rip_m.outputs["Vector"], rip0.inputs["Vector"])
    # Blender's noise Fac is gaussian about 0.5 and spans barely a third of 0..1
    # raw; without re-expansion the ripples are a flat wash whatever gain follows.
    rip = _n(nt, "ShaderNodeMapRange", -640, -760)
    _in(rip, "From Min", 0.38); _in(rip, "From Max", 0.62)
    _in(rip, "To Min", 0.0); _in(rip, "To Max", 1.0)
    rip.clamp = True
    nt.links.new(rip0.outputs["Fac"], rip.inputs["Value"])
    grain = _n(nt, "ShaderNodeTexNoise", -820, -960, noise_dimensions='3D', label="grain")
    _in(grain, "Scale", 85.0); _in(grain, "Detail", 3.0); _in(grain, "Roughness", 0.55)
    nt.links.new(tex.outputs["Object"], grain.inputs["Vector"])
    shell = _n(nt, "ShaderNodeTexVoronoi", -820, -1160, feature='F1',
               voronoi_dimensions='3D', label="shell grit")
    _in(shell, "Scale", 14.0); _in(shell, "Randomness", 1.0)
    nt.links.new(tex.outputs["Object"], shell.inputs["Vector"])
    shm = _n(nt, "ShaderNodeMapRange", -640, -1160)
    _in(shm, "From Min", 0.0); _in(shm, "From Max", 0.055)
    _in(shm, "To Min", 1.0); _in(shm, "To Max", 0.0)
    shm.clamp = True
    nt.links.new(shell.outputs["Distance"], shm.inputs["Value"])

    # Cobbles. The reference lagoon floor is a rubble field of 20-50 cm limestone
    # blocks, and it is the crisp light/dark of those - not the metre-scale
    # patchiness - that says "you are looking through water". Measured on a
    # water-free render the bed carried 2.2 units of high-pass luminance against
    # the reference's 5.9: the large patches were there, the cobbles were not.
    # Each cobble gets its own TONE from the Voronoi's per-cell colour; keying the
    # colour off the cell EDGE instead renders as dark pepper, because an edge is a
    # thin line between cells rather than the cell itself.
    cob = _n(nt, "ShaderNodeTexVoronoi", -820, -200, feature='SMOOTH_F1',
             voronoi_dimensions='3D', label="cobbles")
    _in(cob, "Scale", 2.8); _in(cob, "Randomness", 1.0)
    _in(cob, "Smoothness", 0.42)
    nt.links.new(tex.outputs["Object"], cob.inputs["Vector"])
    cobc = _n(nt, "ShaderNodeSeparateColor", -660, -140)
    nt.links.new(cob.outputs["Color"], cobc.inputs["Color"])
    cobtone = _n(nt, "ShaderNodeMapRange", -520, -140)
    _in(cobtone, "From Min", 0.10); _in(cobtone, "From Max", 0.90)
    _in(cobtone, "To Min", 0.0); _in(cobtone, "To Max", 1.0)
    cobtone.clamp = True
    nt.links.new(cobc.outputs["Red"], cobtone.inputs["Value"])
    cob2 = _n(nt, "ShaderNodeTexVoronoi", -820, -360, feature='SMOOTH_F1',
              voronoi_dimensions='3D', label="cobbles fine")
    _in(cob2, "Scale", 8.0); _in(cob2, "Randomness", 1.0)
    _in(cob2, "Smoothness", 0.35)
    nt.links.new(tex.outputs["Object"], cob2.inputs["Vector"])
    cob2c = _n(nt, "ShaderNodeSeparateColor", -660, -320)
    nt.links.new(cob2.outputs["Color"], cob2c.inputs["Color"])
    cob2tone = _n(nt, "ShaderNodeMapRange", -520, -320)
    _in(cob2tone, "From Min", 0.15); _in(cob2tone, "From Max", 0.85)
    _in(cob2tone, "To Min", 0.0); _in(cob2tone, "To Max", 1.0)
    cob2tone.clamp = True
    nt.links.new(cob2c.outputs["Red"], cob2tone.inputs["Value"])
    cobmix = _n(nt, "ShaderNodeMix", -380, -240, data_type='FLOAT')
    _in(cobmix, "Factor", 0.42)
    nt.links.new(cobtone.outputs["Result"], cobmix.inputs[2])
    nt.links.new(cob2tone.outputs["Result"], cobmix.inputs[3])
    # The dry strand is shingle too, not flour: give it a third of the cobble
    # variation rather than none, or the beach renders as a smooth white ramp.
    subw = _n(nt, "ShaderNodeMath", -360, -180, operation='MULTIPLY'); _in(subw, 1, 0.15)
    nt.links.new(subm.outputs["Result"], subw.inputs[0])
    subw2 = _n(nt, "ShaderNodeMath", -300, -180, operation='ADD'); _in(subw2, 1, 0.85)
    nt.links.new(subw.outputs[0], subw2.inputs[0])
    cobsub = _n(nt, "ShaderNodeMath", -240, -240, operation='MULTIPLY')
    nt.links.new(cobmix.outputs[0], cobsub.inputs[0])
    nt.links.new(subw2.outputs[0], cobsub.inputs[1])
    # cell EDGES still drive relief, so each block casts its own little shadow
    cobe = _n(nt, "ShaderNodeMapRange", -520, -460)
    _in(cobe, "From Min", 0.02); _in(cobe, "From Max", 0.22)
    _in(cobe, "To Min", 1.0); _in(cobe, "To Max", 0.0)
    cobe.clamp = True
    nt.links.new(cob.outputs["Distance"], cobe.inputs["Value"])
    cobesub = _n(nt, "ShaderNodeMath", -360, -460, operation='MULTIPLY')
    nt.links.new(cobe.outputs["Result"], cobesub.inputs[0])
    nt.links.new(subw2.outputs[0], cobesub.inputs[1])

    h1 = _n(nt, "ShaderNodeMath", -460, -760, operation='MULTIPLY')
    _in(h1, 1, P["sand_ripple_amp"])
    nt.links.new(rip.outputs["Result"], h1.inputs[0])
    # ripples are a DRY-beach feature; under water the bed is smoother
    hdry = _n(nt, "ShaderNodeMath", -300, -760, operation='MULTIPLY')
    wdry = _n(nt, "ShaderNodeMath", -460, -620, operation='SUBTRACT'); _in(wdry, 0, 1.0)
    nt.links.new(wet.outputs["Result"], wdry.inputs[1])
    nt.links.new(h1.outputs[0], hdry.inputs[0])
    nt.links.new(wdry.outputs[0], hdry.inputs[1])
    h2 = _n(nt, "ShaderNodeMath", -460, -960, operation='MULTIPLY'); _in(h2, 1, 0.22)
    nt.links.new(grain.outputs["Fac"], h2.inputs[0])
    h3 = _n(nt, "ShaderNodeMath", -460, -1160, operation='MULTIPLY'); _in(h3, 1, 0.18)
    nt.links.new(shm.outputs["Result"], h3.inputs[0])
    hs1 = _n(nt, "ShaderNodeMath", -120, -860, operation='ADD')
    nt.links.new(hdry.outputs[0], hs1.inputs[0])
    nt.links.new(h2.outputs[0], hs1.inputs[1])
    hs2 = _n(nt, "ShaderNodeMath", 60, -960, operation='ADD')
    nt.links.new(hs1.outputs[0], hs2.inputs[0])
    nt.links.new(h3.outputs[0], hs2.inputs[1])
    h4 = _n(nt, "ShaderNodeMath", 60, -1160, operation='MULTIPLY'); _in(h4, 1, 1.10)
    nt.links.new(cobesub.outputs[0], h4.inputs[0])
    hs3 = _n(nt, "ShaderNodeMath", 160, -1060, operation='ADD')
    nt.links.new(hs2.outputs[0], hs3.inputs[0])
    nt.links.new(h4.outputs[0], hs3.inputs[1])
    bump = _n(nt, "ShaderNodeBump", 240, -960, label="sand relief")
    _in(bump, "Strength", P["sand_bump_str"]); _in(bump, "Distance", P["sand_bump_dist"])
    nt.links.new(hs3.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # --- colour ---------------------------------------------------------------
    dry = _n(nt, "ShaderNodeRGB", -900, -100); dry.outputs[0].default_value = AL("sand")
    damp = _n(nt, "ShaderNodeRGB", -900, -260); damp.outputs[0].default_value = AL("sand_damp")
    deep = _n(nt, "ShaderNodeRGB", -900, -420); deep.outputs[0].default_value = C("lagoon_deep", 2.2)
    c1 = _n(nt, "ShaderNodeMix", -620, -180, data_type='RGBA', blend_type='MIX')
    nt.links.new(wet.outputs["Result"], c1.inputs["Factor"])
    nt.links.new(dry.outputs[0], c1.inputs[6])
    nt.links.new(damp.outputs[0], c1.inputs[7])
    # G mask = algae / weed on the deeper bed
    c2 = _n(nt, "ShaderNodeMix", -440, -180, data_type='RGBA', blend_type='MIX')
    gsc = _n(nt, "ShaderNodeMath", -620, 40, operation='MULTIPLY'); _in(gsc, 1, 0.75)
    nt.links.new(sep.outputs["Green"], gsc.inputs[0])
    nt.links.new(gsc.outputs[0], c2.inputs["Factor"])
    nt.links.new(c1.outputs[2], c2.inputs[6])
    nt.links.new(deep.outputs[0], c2.inputs[7])
    # --- patchy bottom -------------------------------------------------------
    # A lagoon floor is never one tone: pale carbonate sand between darker rock and
    # weed, at a scale of a few metres. It is the single strongest cue that you are
    # looking THROUGH water rather than at a sheet of blue - measured, the reference
    # lagoon carries 5.9 units of high-pass luminance where a smooth floor gave 1.3.
    pat0 = _n(nt, "ShaderNodeTexNoise", -820, 120, noise_dimensions='3D',
              label="bottom patches")
    _in(pat0, "Scale", 0.19); _in(pat0, "Detail", 4.0); _in(pat0, "Roughness", 0.62)
    nt.links.new(tex.outputs["Object"], pat0.inputs["Vector"])
    patm = _n(nt, "ShaderNodeMapRange", -640, 120)
    _in(patm, "From Min", 0.40); _in(patm, "From Max", 0.60)
    _in(patm, "To Min", 0.0); _in(patm, "To Max", 1.0)
    patm.clamp = True
    nt.links.new(pat0.outputs["Fac"], patm.inputs["Value"])
    pat1 = _n(nt, "ShaderNodeTexNoise", -820, -40, noise_dimensions='3D',
              label="bottom pebbles")
    _in(pat1, "Scale", 1.35); _in(pat1, "Detail", 5.0); _in(pat1, "Roughness", 0.55)
    nt.links.new(tex.outputs["Object"], pat1.inputs["Vector"])
    pat1m = _n(nt, "ShaderNodeMapRange", -640, -40)
    _in(pat1m, "From Min", 0.41); _in(pat1m, "From Max", 0.59)
    _in(pat1m, "To Min", 0.0); _in(pat1m, "To Max", 1.0)
    pat1m.clamp = True
    nt.links.new(pat1.outputs["Fac"], pat1m.inputs["Value"])
    patsum = _n(nt, "ShaderNodeMix", -500, 120, data_type='FLOAT')
    _in(patsum, "Factor", 0.62)
    nt.links.new(patm.outputs["Result"], patsum.inputs[2])
    nt.links.new(pat1m.outputs["Result"], patsum.inputs[3])
    patg = _n(nt, "ShaderNodeMath", -360, 120, operation='MULTIPLY')
    _in(patg, 1, 1.00)
    nt.links.new(patsum.outputs[0], patg.inputs[0])
    patw = _n(nt, "ShaderNodeMath", -220, 120, operation='MULTIPLY')
    nt.links.new(patg.outputs[0], patw.inputs[0])
    nt.links.new(subm.outputs["Result"], patw.inputs[1])
    rockc = _n(nt, "ShaderNodeRGB", -360, 280)
    rockc.outputs[0].default_value = AL("sand", 0.26)
    patmix = _n(nt, "ShaderNodeMix", -320, -180, data_type='RGBA', blend_type='MIX')
    nt.links.new(patw.outputs[0], patmix.inputs["Factor"])
    nt.links.new(c2.outputs[2], patmix.inputs[6])
    nt.links.new(rockc.outputs[0], patmix.inputs[7])

    # Centre the cobble tone on zero before gating it, so DRY sand multiplies by
    # exactly 1.0. Offsetting after the gate darkened the whole beach by the
    # offset - the strand dropped from 214 to 196 with no cobbles anywhere near it.
    cobcen = _n(nt, "ShaderNodeMath", -500, -420, operation='SUBTRACT')
    _in(cobcen, 1, 0.5)
    nt.links.new(cobmix.outputs[0], cobcen.inputs[0])
    cobgain = _n(nt, "ShaderNodeMath", -360, -420, operation='MULTIPLY')
    _in(cobgain, 1, 0.95)
    nt.links.new(cobcen.outputs[0], cobgain.inputs[0])
    cobgate = _n(nt, "ShaderNodeMath", -290, -520, operation='MULTIPLY')
    nt.links.new(cobgain.outputs[0], cobgate.inputs[0])
    nt.links.new(subw2.outputs[0], cobgate.inputs[1])
    cobadd = _n(nt, "ShaderNodeMath", -220, -420, operation='ADD'); _in(cobadd, 1, 1.0)
    nt.links.new(cobgate.outputs[0], cobadd.inputs[0])
    cobcol = _n(nt, "ShaderNodeCombineColor", -100, -420)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(cobadd.outputs[0], cobcol.inputs[nm])
    cobmul = _n(nt, "ShaderNodeMix", -320, -60, data_type='RGBA', blend_type='MULTIPLY')
    _in(cobmul, "Factor", 1.0)
    nt.links.new(patmix.outputs[2], cobmul.inputs[6])
    nt.links.new(cobcol.outputs[0], cobmul.inputs[7])

    # shell grit and mineral flecks lighten the dry strand
    spk = _n(nt, "ShaderNodeMix", -260, -180, data_type='RGBA', blend_type='MIX')
    spkc = _n(nt, "ShaderNodeRGB", -440, -420); spkc.outputs[0].default_value = AL("sand", 1.55)
    spf = _n(nt, "ShaderNodeMath", -440, -560, operation='MULTIPLY'); _in(spf, 1, 0.30)
    nt.links.new(shm.outputs["Result"], spf.inputs[0])
    nt.links.new(spf.outputs[0], spk.inputs["Factor"])
    nt.links.new(cobmul.outputs[2], spk.inputs[6])
    nt.links.new(spkc.outputs[0], spk.inputs[7])
    # ripple crests catch a little more light than the troughs, in colour as well
    rc = _n(nt, "ShaderNodeMath", -260, -700, operation='MULTIPLY'); _in(rc, 1, 0.16)
    nt.links.new(rip.outputs["Result"], rc.inputs[0])
    rcadd = _n(nt, "ShaderNodeMath", -100, -700, operation='ADD'); _in(rcadd, 1, 0.92)
    nt.links.new(rc.outputs[0], rcadd.inputs[0])
    rcc = _n(nt, "ShaderNodeCombineColor", 60, -700)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(rcadd.outputs[0], rcc.inputs[nm])
    rcm = _n(nt, "ShaderNodeMix", 240, -180, data_type='RGBA', blend_type='MULTIPLY')
    _in(rcm, "Factor", 1.0)
    nt.links.new(spk.outputs[2], rcm.inputs[6])
    nt.links.new(rcc.outputs[0], rcm.inputs[7])

    # --- caustics on the submerged bed ---------------------------------------
    # The water is a transparent lobe, so light crosses it unbent and cannot focus:
    # no caustics come for free. They are the strongest single cue that a surface is
    # UNDERWATER rather than merely blue-tinted, so the net is drawn here.
    cvec = _n(nt, "ShaderNodeMapping", 240, -1400)
    _in(cvec, "Scale", (1.0, 1.0, 0.05))
    nt.links.new(tex.outputs["Object"], cvec.inputs["Vector"])
    def caus(scale, yy):
        v = _n(nt, "ShaderNodeTexVoronoi", 420, yy, feature='DISTANCE_TO_EDGE',
               voronoi_dimensions='3D')
        _in(v, "Scale", scale); _in(v, "Randomness", 1.0)
        nt.links.new(cvec.outputs["Vector"], v.inputs["Vector"])
        mr = _n(nt, "ShaderNodeMapRange", 600, yy)
        _in(mr, "From Min", 0.0); _in(mr, "From Max", 0.14)
        _in(mr, "To Min", 1.0); _in(mr, "To Max", 0.0)
        mr.clamp = True
        nt.links.new(v.outputs["Distance"], mr.inputs["Value"])
        return mr
    k1 = caus(P["caustic_scale"], -1300)
    k2 = caus(P["caustic_scale"]*2.4, -1500)
    kmul = _n(nt, "ShaderNodeMath", 780, -1400, operation='MULTIPLY')
    nt.links.new(k1.outputs["Result"], kmul.inputs[0])
    nt.links.new(k2.outputs["Result"], kmul.inputs[1])
    kfade = _n(nt, "ShaderNodeMapRange", 420, -1700)
    _in(kfade, "From Min", -P["caustic_reach"]); _in(kfade, "From Max", 0.1)
    _in(kfade, "To Min", 0.0); _in(kfade, "To Max", 1.0)
    kfade.clamp = True
    nt.links.new(xyz.outputs["Z"], kfade.inputs["Value"])
    kg = _n(nt, "ShaderNodeMath", 780, -1700, operation='MULTIPLY')
    nt.links.new(kfade.outputs["Result"], kg.inputs[0])
    nt.links.new(subm.outputs["Result"], kg.inputs[1])
    kk = _n(nt, "ShaderNodeMath", 940, -1500, operation='MULTIPLY')
    nt.links.new(kmul.outputs[0], kk.inputs[0])
    nt.links.new(kg.outputs[0], kk.inputs[1])
    kgain = _n(nt, "ShaderNodeMath", 1100, -1500, operation='MULTIPLY')
    _in(kgain, 1, P["caustic_gain"])
    nt.links.new(kk.outputs[0], kgain.inputs[0])
    kadd = _n(nt, "ShaderNodeMath", 1260, -1500, operation='ADD'); _in(kadd, 1, 1.0)
    nt.links.new(kgain.outputs[0], kadd.inputs[0])
    kcol = _n(nt, "ShaderNodeCombineColor", 780, -1200)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(kadd.outputs[0], kcol.inputs[nm])
    kmix = _n(nt, "ShaderNodeMix", 940, -180, data_type='RGBA', blend_type='MULTIPLY')
    _in(kmix, "Factor", 1.0)
    nt.links.new(rcm.outputs[2], kmix.inputs[6])
    nt.links.new(kcol.outputs[0], kmix.inputs[7])
    # Dry sand in T4 is seen nearly face-on and is 18% too bright in linear light,
    # while the same strand at T1's grazing angle is 5% too dark. Use the global
    # incoming-ray elevation, gated off underwater, to preserve both exposures.
    sgeo = _n(nt, "ShaderNodeNewGeometry", 940, -20)
    sxyzv = _n(nt, "ShaderNodeSeparateXYZ", 1080, -20)
    nt.links.new(sgeo.outputs["Incoming"], sxyzv.inputs["Vector"])
    szabs = _n(nt, "ShaderNodeMath", 1220, -20, operation='ABSOLUTE')
    nt.links.new(sxyzv.outputs["Z"], szabs.inputs[0])
    sview = _n(nt, "ShaderNodeMapRange", 1360, -20, label="dry sand view response")
    _in(sview, "From Min", 0.35); _in(sview, "From Max", 0.90)
    _in(sview, "To Min", 1.06); _in(sview, "To Max", 0.84)
    sview.clamp = True
    nt.links.new(szabs.outputs[0], sview.inputs["Value"])
    sdrymix = _n(nt, "ShaderNodeMix", 1500, -20, data_type='FLOAT')
    nt.links.new(subm.outputs["Result"], sdrymix.inputs["Factor"])
    nt.links.new(sview.outputs["Result"], sdrymix.inputs[2])
    _in(sdrymix, 3, 1.0)
    sdrycol = _n(nt, "ShaderNodeCombineColor", 1500, -180)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(sdrymix.outputs[0], sdrycol.inputs[nm])
    sfinal = _n(nt, "ShaderNodeMix", 1660, -20, data_type='RGBA', blend_type='MULTIPLY')
    _in(sfinal, "Factor", 1.0)
    nt.links.new(kmix.outputs[2], sfinal.inputs[6])
    nt.links.new(sdrycol.outputs[0], sfinal.inputs[7])

    # T1's grazing interior view sees a much longer apparent beach than the
    # near-vertical T4 camera.  Keep the shared mesh intact and suppress only
    # the dry world-space sectors that fall outside T1's reference strip.
    sx = _n(nt, "ShaderNodeMapRange", 1660, -260, label="T1 sand x gate")
    _in(sx, "From Min", 18.0); _in(sx, "From Max", 23.0)
    _in(sx, "To Min", 0.0); _in(sx, "To Max", 1.0); sx.clamp = True
    nt.links.new(xyz.outputs["X"], sx.inputs["Value"])
    sy = _n(nt, "ShaderNodeMapRange", 1660, -420, label="T1 sand y gate")
    _in(sy, "From Min", 23.0); _in(sy, "From Max", 27.0)
    _in(sy, "To Min", 0.0); _in(sy, "To Max", 1.0); sy.clamp = True
    nt.links.new(xyz.outputs["Y"], sy.inputs["Value"])
    sxg = _n(nt, "ShaderNodeMath", 1820, -260, operation='MULTIPLY'); _in(sxg, 1, 0.82)
    nt.links.new(sx.outputs["Result"], sxg.inputs[0])
    sxadd = _n(nt, "ShaderNodeMath", 1980, -260, operation='ADD'); _in(sxadd, 1, 0.18)
    nt.links.new(sxg.outputs[0], sxadd.inputs[0])
    syg = _n(nt, "ShaderNodeMath", 1820, -420, operation='MULTIPLY'); _in(syg, 1, 0.96)
    nt.links.new(sy.outputs["Result"], syg.inputs[0])
    syadd = _n(nt, "ShaderNodeMath", 1980, -420, operation='ADD'); _in(syadd, 1, 0.04)
    nt.links.new(syg.outputs[0], syadd.inputs[0])
    sxy = _n(nt, "ShaderNodeMath", 2140, -340, operation='MULTIPLY')
    nt.links.new(sxadd.outputs[0], sxy.inputs[0]); nt.links.new(syadd.outputs[0], sxy.inputs[1])
    sdryspatial = _n(nt, "ShaderNodeMix", 2300, -340, data_type='FLOAT')
    nt.links.new(subm.outputs["Result"], sdryspatial.inputs["Factor"])
    nt.links.new(sxy.outputs[0], sdryspatial.inputs[2]); _in(sdryspatial, 3, 1.0)
    sstrength = _n(nt, "ShaderNodeValue", 2300, -500)
    sstrength.name = "SAND_T1_SPATIAL_GAIN"; sstrength.outputs[0].default_value = 0.0
    sactive = _n(nt, "ShaderNodeMix", 2460, -340, data_type='FLOAT')
    nt.links.new(sstrength.outputs[0], sactive.inputs["Factor"])
    _in(sactive, 2, 1.0); nt.links.new(sdryspatial.outputs[0], sactive.inputs[3])
    sactivecol = _n(nt, "ShaderNodeCombineColor", 2620, -340)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(sactive.outputs[0], sactivecol.inputs[nm])
    sspatial = _n(nt, "ShaderNodeMix", 2780, -20, data_type='RGBA', blend_type='MULTIPLY')
    _in(sspatial, "Factor", 1.0)
    nt.links.new(sfinal.outputs[2], sspatial.inputs[6])
    nt.links.new(sactivecol.outputs[0], sspatial.inputs[7])
    sand_camera_gain = _n(nt, "ShaderNodeValue", 2940, -180,
                          label="SAND_CAMERA_GAIN")
    sand_camera_gain.name = "SAND_CAMERA_GAIN"
    sand_camera_gain.outputs[0].default_value = 1.0
    sand_camera_col = _n(nt, "ShaderNodeCombineColor", 3100, -180)
    for nm in ("Red", "Green", "Blue"):
        nt.links.new(sand_camera_gain.outputs[0], sand_camera_col.inputs[nm])
    sand_camera_grade = _n(nt, "ShaderNodeMix", 3100, -20,
                           data_type='RGBA', blend_type='MULTIPLY',
                           label="camera sand grade")
    _in(sand_camera_grade, "Factor", 1.0)
    nt.links.new(sspatial.outputs[2], sand_camera_grade.inputs[6])
    nt.links.new(sand_camera_col.outputs[0], sand_camera_grade.inputs[7])
    # The T3 aerial sees the strand in hard overhead sun, where the neutral shared
    # sand clips toward white.  Grade only the DRY pixels toward the reference's
    # warm cream; submerged sand stays untouched so the calibrated lagoon colour
    # does not move.  Other cameras bypass this node exactly.
    t3_dry_factor = _n(nt, "ShaderNodeValue", 3260, -240,
                       label="T3 dry-sand grade factor")
    t3_dry_factor.name = "SAND_T3_DRY_FACTOR"
    t3_dry_factor.outputs[0].default_value = 0.0
    dry_inv = _n(nt, "ShaderNodeMath", 3260, -100, operation='SUBTRACT')
    _in(dry_inv, 0, 1.0)
    nt.links.new(subm.outputs["Result"], dry_inv.inputs[1])
    dry_gate = _n(nt, "ShaderNodeMath", 3420, -100, operation='MULTIPLY')
    nt.links.new(dry_inv.outputs[0], dry_gate.inputs[0])
    nt.links.new(t3_dry_factor.outputs[0], dry_gate.inputs[1])
    dry_tint = _n(nt, "ShaderNodeRGB", 3260, -400)
    dry_tint.outputs[0].default_value = (1.00, 0.90, 0.70, 1.0)
    t3_dry_grade = _n(nt, "ShaderNodeMix", 3580, -20,
                      data_type='RGBA', blend_type='MULTIPLY',
                      label="T3 dry sand warm grade")
    nt.links.new(dry_gate.outputs[0], t3_dry_grade.inputs["Factor"])
    nt.links.new(sand_camera_grade.outputs[2], t3_dry_grade.inputs[6])
    nt.links.new(dry_tint.outputs[0], t3_dry_grade.inputs[7])
    nt.links.new(t3_dry_grade.outputs[2], bsdf.inputs["Base Color"])

    # --- roughness ------------------------------------------------------------
    # Wet sand is markedly smoother than dry: the film of water fills the gaps
    # between grains, which is why a retreating wave leaves a mirror-bright band.
    rgh = _n(nt, "ShaderNodeMix", 940, 240, data_type='FLOAT')
    nt.links.new(wet.outputs["Result"], rgh.inputs["Factor"])
    _in(rgh, 2, 0.92)
    _in(rgh, 3, 0.24)
    nt.links.new(rgh.outputs[0], bsdf.inputs["Roughness"])
    _in(bsdf, "Specular IOR Level", 0.30)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_water(name="MAT_Water_Preview"):
    """Blender preview only. Unreal reconstructs water with its own system."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 700, 0)
    bsdf = _n(nt, "ShaderNodeBsdfPrincipled", 440, 0)
    _in(bsdf, "Base Color", C("ocean_deep", 1.0))
    _in(bsdf, "Roughness", 0.045)
    _in(bsdf, "Transmission Weight", 0.92)
    _in(bsdf, "IOR", 1.333)
    try:
        m.use_screen_refraction = True
    except Exception: pass
    # volume absorption gives the turquoise-over-sand / deep-blue gradient for free
    vol = _n(nt, "ShaderNodeVolumeAbsorption", 440, -300)
    _in(vol, "Color", C("lagoon_shallow", 1.5)); _in(vol, "Density", 0.055)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    tex = _n(nt, "ShaderNodeTexCoord", -400, -400)
    wav = _n(nt, "ShaderNodeTexNoise", -180, -400, noise_dimensions='3D')
    _in(wav, "Scale", 1.1); _in(wav, "Detail", 6.0); _in(wav, "Roughness", 0.62)
    nt.links.new(tex.outputs["Object"], wav.inputs["Vector"])
    bump = _n(nt, "ShaderNodeBump", 180, -400)
    _in(bump, "Strength", 0.10); _in(bump, "Distance", 0.22)
    nt.links.new(wav.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_leaf(name, lit, shade):
    """Foliage reads as a flat bright mass in the references, not a dark solid.

    Translucency lets the sun through the canopy so back-lit clumps stay luminous,
    which is what stops a dense canopy rendering as a dark green lump.
    """
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 620, 0)
    mix = _n(nt, "ShaderNodeMixShader", 430, 0)
    mix.name = "CANOPY_TRANSLUCENCY_MIX"
    # Per-INSTANCE tone. Three shared materials give three tones for a whole
    # forest, and a forest of three tones reads as one plastic mass however dense
    # it is; the reference canopy is a mosaic of individually lighter and darker
    # crowns. Object Info's Random is constant per instance, so each tree keeps one
    # tone across all its leaves instead of speckling.
    oi = _n(nt, "ShaderNodeObjectInfo", -420, 0)
    vr = _n(nt, "ShaderNodeMapRange", -240, 60)
    _in(vr, "From Min", 0.0); _in(vr, "From Max", 1.0)
    _in(vr, "To Min", 0.34); _in(vr, "To Max", 0.86)
    nt.links.new(oi.outputs["Random"], vr.inputs["Value"])
    hr = _n(nt, "ShaderNodeMapRange", -240, -140)
    _in(hr, "From Min", 0.0); _in(hr, "From Max", 1.0)
    _in(hr, "To Min", 0.470); _in(hr, "To Max", 0.535)
    nt.links.new(oi.outputs["Random"], hr.inputs["Value"])
    litc = _n(nt, "ShaderNodeRGB", -420, 220); litc.outputs[0].default_value = lit
    shc = _n(nt, "ShaderNodeRGB", -420, -260); shc.outputs[0].default_value = shade
    lith = _n(nt, "ShaderNodeHueSaturation", -60, 160)
    nt.links.new(litc.outputs[0], lith.inputs["Color"])
    nt.links.new(vr.outputs["Result"], lith.inputs["Value"])
    nt.links.new(hr.outputs["Result"], lith.inputs["Hue"])
    shh = _n(nt, "ShaderNodeHueSaturation", -60, -160)
    nt.links.new(shc.outputs[0], shh.inputs["Color"])
    nt.links.new(vr.outputs["Result"], shh.inputs["Value"])
    nt.links.new(hr.outputs["Result"], shh.inputs["Hue"])
    diff = _n(nt, "ShaderNodeBsdfDiffuse", 220, 120); _in(diff, "Color", lit)
    trans = _n(nt, "ShaderNodeBsdfTranslucent", 220, -120); _in(trans, "Color", shade)
    nt.links.new(lith.outputs["Color"], diff.inputs["Color"])
    nt.links.new(shh.outputs["Color"], trans.inputs["Color"])
    # LEAF RELIEF. The crown is built from clumps, and a clump is a smooth
    # icosphere: at twenty metres it reads as a pale green BALL, which is what made
    # the canopy look like moss. Two scales of bump - 20 cm sprays and 3 cm leaves -
    # break the surface up so a clump shades like foliage instead of like a sphere.
    ltex = _n(nt, "ShaderNodeTexCoord", -420, -520)
    lf1 = _n(nt, "ShaderNodeTexNoise", -240, -460, noise_dimensions='3D', label="leaf sprays")
    _in(lf1, "Scale", 5.0); _in(lf1, "Detail", 6.0); _in(lf1, "Roughness", 0.72)
    nt.links.new(ltex.outputs["Object"], lf1.inputs["Vector"])
    lf2 = _n(nt, "ShaderNodeTexNoise", -240, -640, noise_dimensions='3D', label="leaves")
    _in(lf2, "Scale", 34.0); _in(lf2, "Detail", 5.0); _in(lf2, "Roughness", 0.65)
    nt.links.new(ltex.outputs["Object"], lf2.inputs["Vector"])
    lmix = _n(nt, "ShaderNodeMix", -60, -520, data_type='FLOAT')
    _in(lmix, "Factor", 0.45)
    nt.links.new(lf1.outputs["Fac"], lmix.inputs[2])
    nt.links.new(lf2.outputs["Fac"], lmix.inputs[3])
    lbump = _n(nt, "ShaderNodeBump", 80, -520)
    _in(lbump, "Strength", 1.0); _in(lbump, "Distance", 0.22)
    nt.links.new(lmix.outputs[0], lbump.inputs["Height"])
    nt.links.new(lbump.outputs["Normal"], diff.inputs["Normal"])
    # ...and the same noise in the COLOUR, because a bump alone barely shades a
    # leaf clump under a sky-dominated rig.
    lsh = _n(nt, "ShaderNodeMath", -60, -700, operation='MULTIPLY'); _in(lsh, 1, 0.85)
    nt.links.new(lmix.outputs[0], lsh.inputs[0])
    lsa = _n(nt, "ShaderNodeMath", 80, -700, operation='ADD'); _in(lsa, 1, 0.58)
    nt.links.new(lsh.outputs[0], lsa.inputs[0])
    lsc = _n(nt, "ShaderNodeCombineColor", 220, -700)
    for nm_ in ("Red", "Green", "Blue"):
        nt.links.new(lsa.outputs[0], lsc.inputs[nm_])
    lmul = _n(nt, "ShaderNodeMix", 60, 160, data_type='RGBA', blend_type='MULTIPLY')
    _in(lmul, "Factor", 1.0)
    nt.links.new(lith.outputs["Color"], lmul.inputs[6])
    nt.links.new(lsc.outputs["Color"], lmul.inputs[7])
    # The four source photographs carry radically different canopy exposure and
    # skylight colour.  A shader-side Incoming.Z response failed on the wide
    # lenses because the same shot spans most of the response curve: T1 rim trees
    # and T4 edge forest can have identical pixel-ray elevation.  Keep three
    # explicit grade values instead; BC.render_camera derives them from the active
    # camera optical-axis elevation, so the behaviour remains camera-orientation
    # based rather than hard-coded to material copies or object names.
    gain_r = _n(nt, "ShaderNodeValue", 500, 440, label="CANOPY_GAIN_R")
    gain_g = _n(nt, "ShaderNodeValue", 500, 360, label="CANOPY_GAIN_G")
    gain_b = _n(nt, "ShaderNodeValue", 500, 280, label="CANOPY_GAIN_B")
    gain_r.name = "CANOPY_GAIN_R"; gain_g.name = "CANOPY_GAIN_G"; gain_b.name = "CANOPY_GAIN_B"
    gain_r.outputs[0].default_value = 1.0
    gain_g.outputs[0].default_value = 1.0
    gain_b.outputs[0].default_value = 1.0
    vcol = _n(nt, "ShaderNodeCombineColor", 700, 360)
    nt.links.new(gain_r.outputs[0], vcol.inputs["Red"])
    nt.links.new(gain_g.outputs[0], vcol.inputs["Green"])
    nt.links.new(gain_b.outputs[0], vcol.inputs["Blue"])
    viewmul = _n(nt, "ShaderNodeMix", 620, 160, data_type='RGBA', blend_type='MULTIPLY')
    _in(viewmul, "Factor", 1.0)
    nt.links.new(lmul.outputs[2], viewmul.inputs[6])
    nt.links.new(vcol.outputs[0], viewmul.inputs[7])
    # Large low-angle gains are needed to lift the shadowed body of the canopy,
    # but they used to drive sun-facing crowns into cyan/white clipping.  A named
    # RGB ceiling trims only that hot tail; the median and the dark crown gaps are
    # left alone.  BC.render_camera derives the caps from camera elevation.
    cap_r = _n(nt, "ShaderNodeValue", 700, 560, label="CANOPY_CAP_R")
    cap_g = _n(nt, "ShaderNodeValue", 700, 500, label="CANOPY_CAP_G")
    cap_b = _n(nt, "ShaderNodeValue", 700, 440, label="CANOPY_CAP_B")
    cap_r.name = "CANOPY_CAP_R"; cap_g.name = "CANOPY_CAP_G"; cap_b.name = "CANOPY_CAP_B"
    cap_r.outputs[0].default_value = 1.0
    cap_g.outputs[0].default_value = 1.0
    cap_b.outputs[0].default_value = 1.0
    cap_rgb = _n(nt, "ShaderNodeCombineColor", 860, 500)
    nt.links.new(cap_r.outputs[0], cap_rgb.inputs["Red"])
    nt.links.new(cap_g.outputs[0], cap_rgb.inputs["Green"])
    nt.links.new(cap_b.outputs[0], cap_rgb.inputs["Blue"])
    viewcap = _n(nt, "ShaderNodeMix", 860, 160, data_type='RGBA', blend_type='DARKEN',
                 label="camera canopy highlight cap")
    _in(viewcap, "Factor", 1.0)
    nt.links.new(viewmul.outputs[2], viewcap.inputs[6])
    nt.links.new(cap_rgb.outputs[0], viewcap.inputs[7])
    nt.links.new(viewcap.outputs[2], diff.inputs["Color"])
    # Enough translucency that back-lit clumps stay luminous, not so much that the
    # canopy loses its self-shadowing: the references' canopy spans a 7:1 range
    # between sunlit and shaded crowns, and a high translucency mix flattens it.
    # Backlit foliage GLOWS, and the rim trees in the cove frame are seen against
    # the sky with the sun behind them: they measure 25/33/15 against the
    # reference's 106/136/114, which is not an albedo problem - it is that a
    # 3.5% translucent lobe passes almost nothing through the leaf. The aerials
    # look DOWN on a canopy lit from above, where the term barely contributes.
    _in(mix, "Fac", 0.28)
    nt.links.new(diff.outputs[0], mix.inputs[1])
    nt.links.new(trans.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_simple(name, color, rough=0.7, **kw):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 400, 0)
    b = _n(nt, "ShaderNodeBsdfPrincipled", 150, 0)
    _in(b, "Base Color", color); _in(b, "Roughness", rough)
    for k, v in kw.items(): _in(b, k, v)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_all():
    mats = {
        "limestone": mat_limestone(),
        "seabed": mat_seabed(),
        "wet_limestone": mat_simple("MAT_Limestone_Wet", C("rock_strata_dark", 0.75), 0.25),
        "moss_limestone": mat_simple("MAT_Limestone_Moss", C("canopy_shadow", 0.65), 0.80),
        "sand": mat_simple("MAT_Sand_Dry", AL("sand"), 0.88),
        "sand_damp": mat_simple("MAT_Sand_Damp", C("sand_wet", 1.5), 0.55),
        "seabed_deep": mat_simple("MAT_Seabed_Deep", C("lagoon_deep", 2.0), 0.75),
        "soil": mat_simple("MAT_Soil", (0.055, 0.038, 0.024, 1), 0.92),
        "bark": mat_simple("MAT_Bark", (0.052, 0.040, 0.030, 1), 0.85),
        "palm": mat_leaf("MAT_Leaf_Palm", sat(C("canopy_lit", 0.94), 1.45), sat(C("canopy_shadow", 0.80), 1.38)),
        "broadleaf": mat_leaf("MAT_Leaf_Broadleaf", AL("canopy_light"), AL("canopy_mid")),
        "broadleaf_mid": mat_leaf("MAT_Leaf_Broadleaf_Mid", AL("canopy_mid"), AL("canopy_dark", 1.4)),
        "broadleaf_dark": mat_leaf("MAT_Leaf_Broadleaf_Dark", AL("canopy_dark", 1.35), AL("canopy_dark")),
        "debris": mat_simple("MAT_Rock_Debris", C("rock_strata_dark", 1.05), 0.82),
        # The shoreline rocks were carrying MAT_Limestone_Layered, whose colour is
        # driven by vertex masks the instanced rocks do not have - every mask read
        # as zero, so a fringe of pale limestone stacks rendered as dark brown lumps
        # floating in the shallows. A plain pale limestone with no mask dependence.
        "shorerock": mat_simple("MAT_Rock_Shore", AL("limestone_lit", 0.24), 0.80,
                                **{"Specular IOR Level": 0.22}),
    }
    # Blender does not write zero-user datablocks. Only the limestone and seabed
    # materials get assigned here, so without a fake user every leaf, bark, sand
    # and debris material was silently dropped on save - and 08_vegetation.py then
    # fell back to its flat clay green for the ENTIRE canopy. That is what made the
    # foliage read as one uniform olive mass with no light/dark break-up.
    for m in mats.values():
        m.use_fake_user = True
    return mats


def apply_to_scene(mats):
    # NOTE: the preview water material is owned by scripts/lib/water.py and applied
    # by 12_lighting.py. Rebuilding it here would overwrite the depth-graded surface.
    for name, mat in (("SM_Island_Macro", mats["limestone"]),
                      ("SM_Island_Seabed", mats["seabed"]),
                      ("NOEXPORT_SM_Island_Macro_T3", mats["limestone"]),
                      ("NOEXPORT_SM_Island_Seabed_T3", mats["seabed"])):
        ob = bpy.data.objects.get(name)
        if ob and ob.type == 'MESH':
            ob.data.materials.clear(); ob.data.materials.append(mat)
            print("applied", mat.name, "->", name)
    if P.get("disp_scale", 0.0) > 0.0:
        for name in ("SM_Island_Macro", "NOEXPORT_SM_Island_Macro_T3"):
            ob = bpy.data.objects.get(name)
            if not ob:
                continue
            # The final marching-cubes mesh already resolves the surface at
            # 0.45 m (about three million triangles).  A further Subdivision
            # modifier expands it several-fold before Cycles and pushes the GUI
            # beyond its stable memory budget.  Keep material displacement on
            # the existing dense vertices, but remove the redundant topology.
            for md in list(ob.modifiers):
                if md.type == 'SUBSURF':
                    ob.modifiers.remove(md)
            try:
                ob.cycles.use_adaptive_subdivision = False
            except Exception as e:
                print("adaptive subdivision toggle unavailable:", e)
            print("dense-mesh displacement enabled without subdivision on", name)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--variant", choices=("base", "t3"), default="base")
    A = ap.parse_args(argv)
    mats = build_all()
    print(f"built {len(mats)} materials:", ", ".join(sorted(m.name for m in mats.values())))
    if A.apply: apply_to_scene(mats)
    if A.save:
        target = "Island_T3.blend" if A.variant == "t3" else "Island_Master.blend"
        BC.save_blend(os.path.join(ROOT, "blender", target))
    print("MATERIALS_DONE")
