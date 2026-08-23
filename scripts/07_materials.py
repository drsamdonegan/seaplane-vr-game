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
ALBEDO = {
    "limestone_lit":   (0.760, 0.606, 0.336),   # warm cream
    "limestone_bed":   (0.400, 0.322, 0.180),   # recessed darker bed
    "limestone_warm":  (0.845, 0.668, 0.360),
    "limestone_alt":   (0.436, 0.372, 0.240),
    "canopy_light":    (0.196, 0.400, 0.020),
    "canopy_mid":      (0.122, 0.292, 0.014),
    "canopy_dark":     (0.056, 0.162, 0.010),
    "palm_leaf":       (0.174, 0.372, 0.018),
    "sand":            (0.840, 0.706, 0.442),
    "sand_damp":       (0.300, 0.268, 0.205),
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


def mat_limestone(name="MAT_Limestone_Layered"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 900, 0)
    bsdf = _n(nt, "ShaderNodeBsdfPrincipled", 600, 0)
    attr, sep = mask_nodes(nt, -1600, 400)
    tex, frac = strata_nodes(nt, -1600, -300)

    # --- bedding colour: pale bed vs recessed darker bed ---------------------
    ramp = _n(nt, "ShaderNodeValToRGB", -700, -300, label="bedding")
    ramp.color_ramp.interpolation = 'B_SPLINE'
    e = ramp.color_ramp.elements
    e[0].position = 0.00; e[0].color = AL("limestone_bed")
    e[1].position = 0.34; e[1].color = AL("limestone_lit")
    e2 = ramp.color_ramp.elements.new(0.72); e2.color = AL("limestone_lit", 1.10)
    e3 = ramp.color_ramp.elements.new(0.88); e3.color = AL("limestone_bed", 1.12)
    nt.links.new(frac.outputs[0], ramp.inputs["Fac"])

    # --- macro colour drift so nothing repeats at a readable interval --------
    macro = _n(nt, "ShaderNodeTexNoise", -1100, -700, noise_dimensions='3D', label="macro drift")
    _in(macro, "Scale", 0.045); _in(macro, "Detail", 3.0); _in(macro, "Roughness", 0.6)
    nt.links.new(tex.outputs["Object"], macro.inputs["Vector"])
    mmix = _n(nt, "ShaderNodeMix", -450, -300, data_type='RGBA', blend_type='MIX')
    _in(mmix, "Factor", 0.22)
    nt.links.new(macro.outputs["Fac"], mmix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mmix.inputs[6])
    warm = _n(nt, "ShaderNodeRGB", -700, -900); warm.outputs[0].default_value = AL("limestone_warm")
    nt.links.new(warm.outputs[0], mmix.inputs[7])

    # --- R mask: alternate geological blend ---------------------------------
    rmix = _n(nt, "ShaderNodeMix", -250, -300, data_type='RGBA', blend_type='MIX')
    _in(rmix, "Factor", 0.30)
    rfac = _n(nt, "ShaderNodeMath", -450, -60, operation='MULTIPLY'); _in(rfac, 1, 0.35)
    nt.links.new(sep.outputs["Red"], rfac.inputs[0])
    nt.links.new(rfac.outputs[0], rmix.inputs["Factor"])
    nt.links.new(mmix.outputs[2], rmix.inputs[6])
    alt = _n(nt, "ShaderNodeRGB", -450, -1050); alt.outputs[0].default_value = AL("limestone_alt")
    nt.links.new(alt.outputs[0], rmix.inputs[7])

    # --- B mask: wet rock, darker and smoother ------------------------------
    wet = _n(nt, "ShaderNodeMix", -60, -300, data_type='RGBA', blend_type='MULTIPLY')
    nt.links.new(sep.outputs["Blue"], wet.inputs["Factor"])
    nt.links.new(rmix.outputs[2], wet.inputs[6])
    wetc = _n(nt, "ShaderNodeRGB", -250, -1050); wetc.outputs[0].default_value = (0.50, 0.52, 0.55, 1)
    nt.links.new(wetc.outputs[0], wet.inputs[7])

    # --- G mask: moss on ledges ---------------------------------------------
    mossn = _n(nt, "ShaderNodeTexNoise", -450, 700, noise_dimensions='3D', label="moss break-up")
    _in(mossn, "Scale", 1.6); _in(mossn, "Detail", 4.0)
    nt.links.new(tex.outputs["Object"], mossn.inputs["Vector"])
    gmul = _n(nt, "ShaderNodeMath", -250, 620, operation='MULTIPLY')
    nt.links.new(sep.outputs["Green"], gmul.inputs[0])
    nt.links.new(mossn.outputs["Fac"], gmul.inputs[1])
    gpow = _n(nt, "ShaderNodeMath", -60, 620, operation='POWER'); _in(gpow, 1, 0.75)
    nt.links.new(gmul.outputs[0], gpow.inputs[0])
    moss = _n(nt, "ShaderNodeMix", 130, -300, data_type='RGBA', blend_type='MIX')
    nt.links.new(gpow.outputs[0], moss.inputs["Factor"])
    nt.links.new(wet.outputs[2], moss.inputs[6])
    mossc = _n(nt, "ShaderNodeRGB", -60, -1050); mossc.outputs[0].default_value = C("canopy_shadow", 0.72)
    nt.links.new(mossc.outputs[0], moss.inputs[7])

    # --- A mask: sand / sediment on flat low ledges -------------------------
    sand = _n(nt, "ShaderNodeMix", 320, -300, data_type='RGBA', blend_type='MIX')
    afac = _n(nt, "ShaderNodeMath", 130, 380, operation='MULTIPLY'); _in(afac, 1, 0.85)
    nt.links.new(attr.outputs["Alpha"], afac.inputs[0])
    nt.links.new(afac.outputs[0], sand.inputs["Factor"])
    nt.links.new(moss.outputs[2], sand.inputs[6])
    sandc = _n(nt, "ShaderNodeRGB", 130, -1050); sandc.outputs[0].default_value = AL("sand")
    nt.links.new(sandc.outputs[0], sand.inputs[7])
    nt.links.new(sand.outputs[2], bsdf.inputs["Base Color"])

    # --- roughness: wet is smoother, moss is rougher -------------------------
    rgh = _n(nt, "ShaderNodeMapRange", 320, 240)
    _in(rgh, "From Min", 0.0); _in(rgh, "From Max", 1.0)
    _in(rgh, "To Min", 0.80); _in(rgh, "To Max", 0.26)
    nt.links.new(sep.outputs["Blue"], rgh.inputs["Value"])
    nt.links.new(rgh.outputs["Result"], bsdf.inputs["Roughness"])
    _in(bsdf, "Specular IOR Level", 0.36)

    # --- micro bump: pitting + fine cracks, world-scale so it never stretches -
    fine = _n(nt, "ShaderNodeTexNoise", 130, -1500, noise_dimensions='3D', label="micro pitting")
    _in(fine, "Scale", 26.0); _in(fine, "Detail", 6.0); _in(fine, "Roughness", 0.62)
    nt.links.new(tex.outputs["Object"], fine.inputs["Vector"])
    crack = _n(nt, "ShaderNodeTexVoronoi", 130, -1780, feature='DISTANCE_TO_EDGE',
               voronoi_dimensions='3D', label="fractures")
    _in(crack, "Scale", 3.2)
    nt.links.new(tex.outputs["Object"], crack.inputs["Vector"])
    cinv = _n(nt, "ShaderNodeMath", 320, -1780, operation='POWER'); _in(cinv, 1, 0.35)
    nt.links.new(crack.outputs["Distance"], cinv.inputs[0])
    cmix = _n(nt, "ShaderNodeMix", 320, -1500, data_type='FLOAT', blend_type='MIX')
    _in(cmix, "Factor", 0.35)
    nt.links.new(fine.outputs["Fac"], cmix.inputs[2])
    nt.links.new(cinv.outputs[0], cmix.inputs[3])
    bump = _n(nt, "ShaderNodeBump", 460, -1500)
    _in(bump, "Strength", 0.22); _in(bump, "Distance", 0.09)
    nt.links.new(cmix.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_seabed(name="MAT_Sand_Seabed"):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = _nt(m)
    out = _n(nt, "ShaderNodeOutputMaterial", 700, 0)
    bsdf = _n(nt, "ShaderNodeBsdfPrincipled", 440, 0)
    attr, sep = mask_nodes(nt, -1200, 300)
    tex = _n(nt, "ShaderNodeTexCoord", -1200, -200)

    dry = _n(nt, "ShaderNodeRGB", -700, -100); dry.outputs[0].default_value = AL("sand")
    damp = _n(nt, "ShaderNodeRGB", -700, -300); damp.outputs[0].default_value = AL("sand_damp")
    deep = _n(nt, "ShaderNodeRGB", -700, -500); deep.outputs[0].default_value = C("lagoon_deep", 2.2)

    # B mask = submerged -> damp sand, then deeper seabed
    m1 = _n(nt, "ShaderNodeMix", -450, -200, data_type='RGBA', blend_type='MIX')
    nt.links.new(sep.outputs["Blue"], m1.inputs["Factor"])
    nt.links.new(dry.outputs[0], m1.inputs[6])
    nt.links.new(damp.outputs[0], m1.inputs[7])
    # G mask = algae / deeper seabed
    m2 = _n(nt, "ShaderNodeMix", -250, -200, data_type='RGBA', blend_type='MIX')
    nt.links.new(sep.outputs["Green"], m2.inputs["Factor"])
    nt.links.new(m1.outputs[2], m2.inputs[6])
    nt.links.new(deep.outputs[0], m2.inputs[7])
    # A mask = clean sand wins back near the beach
    m3 = _n(nt, "ShaderNodeMix", -60, -200, data_type='RGBA', blend_type='MIX')
    afac = _n(nt, "ShaderNodeMath", -250, 120, operation='MULTIPLY'); _in(afac, 1, 0.9)
    nt.links.new(attr.outputs["Alpha"], afac.inputs[0])
    nt.links.new(afac.outputs[0], m3.inputs["Factor"])
    nt.links.new(m2.outputs[2], m3.inputs[6])
    nt.links.new(dry.outputs[0], m3.inputs[7])
    # macro ripple / patchiness
    npat = _n(nt, "ShaderNodeTexNoise", -450, -700, noise_dimensions='3D')
    _in(npat, "Scale", 0.35); _in(npat, "Detail", 4.0)
    nt.links.new(tex.outputs["Object"], npat.inputs["Vector"])
    pm = _n(nt, "ShaderNodeMix", 140, -200, data_type='RGBA', blend_type='MULTIPLY')
    _in(pm, "Factor", 0.14)
    nt.links.new(m3.outputs[2], pm.inputs[6])
    nt.links.new(npat.outputs["Color"], pm.inputs[7])
    nt.links.new(pm.outputs[2], bsdf.inputs["Base Color"])

    rgh = _n(nt, "ShaderNodeMapRange", 140, 240)
    _in(rgh, "To Min", 0.86); _in(rgh, "To Max", 0.44)
    nt.links.new(sep.outputs["Blue"], rgh.inputs["Value"])
    nt.links.new(rgh.outputs["Result"], bsdf.inputs["Roughness"])

    rip = _n(nt, "ShaderNodeTexNoise", 140, -900, noise_dimensions='3D')
    _in(rip, "Scale", 9.0); _in(rip, "Detail", 4.0)
    nt.links.new(tex.outputs["Object"], rip.inputs["Vector"])
    bump = _n(nt, "ShaderNodeBump", 300, -900); _in(bump, "Strength", 0.12); _in(bump, "Distance", 0.05)
    nt.links.new(rip.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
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
    diff = _n(nt, "ShaderNodeBsdfDiffuse", 220, 120); _in(diff, "Color", lit)
    trans = _n(nt, "ShaderNodeBsdfTranslucent", 220, -120); _in(trans, "Color", shade)
    _in(mix, "Fac", 0.22)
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
    }
    return mats


def apply_to_scene(mats):
    # NOTE: the preview water material is owned by scripts/lib/water.py and applied
    # by 12_lighting.py. Rebuilding it here would overwrite the depth-graded surface.
    for name, mat in (("SM_Island_Macro", mats["limestone"]),
                      ("SM_Island_Seabed", mats["seabed"])):
        ob = bpy.data.objects.get(name)
        if ob and ob.type == 'MESH':
            ob.data.materials.clear(); ob.data.materials.append(mat)
            print("applied", mat.name, "->", name)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true")
    ap.add_argument("--save", action="store_true")
    A = ap.parse_args(argv)
    mats = build_all()
    print(f"built {len(mats)} materials:", ", ".join(sorted(m.name for m in mats.values())))
    if A.apply: apply_to_scene(mats)
    if A.save: BC.save_blend(os.path.join(ROOT, "blender/Island_Master.blend"))
    print("MATERIALS_DONE")
