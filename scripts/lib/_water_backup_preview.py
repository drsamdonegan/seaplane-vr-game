"""Stylised preview water: a depth-graded surface with a surf band.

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


def build_surface(r_max=7000.0, n_r=200, n_a=480, near_step=4.0, collection=None):
    """Polar water surface: fine near the island, coarse to the horizon.

    A square grid big enough to reach the horizon would be millions of vertices, and a
    small one leaves the distant cameras standing outside the water entirely - which is
    what made the long-lens REF_01 view render an empty pale foreground. A polar grid
    with geometrically increasing radius gives ~4 m cells around the island and still
    reaches 7 km.
    """
    ps = P.get("plan_scale", 1.0); hs = P.get("height_scale", 1.0)
    cy = P["outer_centre"][1]*ps
    i = np.arange(n_r + 1, dtype=np.float64)
    r = near_step*i + r_max*(i/n_r)**4.0
    th = np.linspace(0.0, 2*math.pi, n_a, endpoint=False)
    R, TH = np.meshgrid(r, th, indexing="ij")
    X = (R*np.cos(TH)).astype(np.float32)
    Y = (R*np.sin(TH) + cy).astype(np.float32)

    bed = np.full(X.shape, P["deep_z"]*hs, np.float32)
    near = R <= 400.0                       # only evaluate the seabed where it matters
    if near.any():
        bed[near] = SB.height(X[near]/ps, Y[near]/ps, P, 74219) * hs
    depth = np.clip(-bed, 0.0, None)

    verts = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size, np.float32)], 1)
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
    surf = np.clip(1.0 - dd/1.7, 0, 1)**1.25
    edge = np.clip(1.0 - np.abs(dd-0.55)/1.15, 0, 1)
    G = np.clip(surf*0.85 + edge*0.70, 0, 1)
    # B = inside the lagoon, from the lagoon ellipse itself, so the enclosed water
    # can be graded warmer and brighter than the open sea at the same depth.
    lagf = SB.IF._ellipse_field(verts[:, 0]/ps, verts[:, 1]/ps,
                                P["lagoon_centre"][0], P["lagoon_centre"][1],
                                P["lagoon_radii"][0]*1.05, P["lagoon_radii"][1]*1.05,
                                P["lagoon_rot_deg"])
    B = np.clip(N.smoothstep(6.0, -10.0, lagf), 0, 1)
    A4 = np.zeros_like(R1)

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

    out = nd("ShaderNodeOutputMaterial", 900, 0)
    attr = nd("ShaderNodeAttribute", -900, 200, attribute_name="MASKS")
    sep = nd("ShaderNodeSeparateColor", -700, 200)
    nt.links.new(attr.outputs["Color"], sep.inputs["Color"])

    # depth ramp: turquoise shallows -> lagoon blue -> deep ocean
    ramp = nd("ShaderNodeValToRGB", -480, 60)
    ramp.color_ramp.interpolation = 'B_SPLINE'
    e = ramp.color_ramp.elements
    e[0].position = 0.00; e[0].color = L("lagoon_shallow", 1.30, 0.62)
    e[1].position = 1.00; e[1].color = L("ocean_deep", 1.60, 1.5)
    a1 = ramp.color_ramp.elements.new(0.16); a1.color = L("lagoon_shallow", 0.30, 1.60)
    a2 = ramp.color_ramp.elements.new(0.42); a2.color = L("lagoon_deep", 0.85, 1.58)
    a3 = ramp.color_ramp.elements.new(0.70); a3.color = L("ocean_shelf", 1.55, 1.5)
    nt.links.new(sep.outputs["Red"], ramp.inputs["Fac"])

    # Enclosed lagoon: shallow, sheltered, sand-floored, so it reads far more
    # turquoise than open water of the same depth. B is the "inside the lagoon"
    # mask baked in build_surface().
    # A depth RAMP, not one flat colour. The old version blended a single dark teal
    # in with weight (1 - depth), i.e. most strongly where the water is SHALLOWEST -
    # exactly backwards. Measured on REF_04 the reference's lagoon reads RGB
    # 54/121/129 where the render managed 11/77/96: a navy pool where the reference
    # has bright turquoise over sand.
    lag = nd("ShaderNodeValToRGB", -480, 380)
    lag.color_ramp.interpolation = 'B_SPLINE'
    le = lag.color_ramp.elements
    # Saturation solved from the measurement, not chosen: the reference's lagoon
    # sits at R/G = 0.44 because it is water over pale sand, and the palette's
    # lagoon_shallow is at 0.15. Scaling brightness alone gave 15/134/150 against
    # its 54/121/129 - right value, far too saturated.
    le[0].position = 0.00; le[0].color = L("lagoon_shallow", 1.10, 0.86)
    le[1].position = 1.00; le[1].color = L("lagoon_deep", 1.60, 1.20)
    lg1 = lag.color_ramp.elements.new(0.28); lg1.color = L("lagoon_shallow", 0.78, 0.88)
    lg2 = lag.color_ramp.elements.new(0.60); lg2.color = L("lagoon_deep", 1.90, 0.90)
    nt.links.new(sep.outputs["Red"], lag.inputs["Fac"])
    lagmix = nd("ShaderNodeMix", -260, 200, data_type='RGBA', blend_type='MIX')
    # weight is simply "inside the lagoon" now; the depth response lives in the ramp
    lagfac = nd("ShaderNodeMath", -480, 300, operation='MULTIPLY')
    sv(lagfac, 1, 0.90)
    nt.links.new(sep.outputs["Blue"], lagfac.inputs[0])
    nt.links.new(lagfac.outputs[0], lagmix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], lagmix.inputs[6])
    nt.links.new(lag.outputs["Color"], lagmix.inputs[7])

    # surf: broken white, textured so it never reads as a clean band
    fo = nd("ShaderNodeTexNoise", -700, -260, noise_dimensions='3D')
    sv(fo, "Scale", 26.0); sv(fo, "Detail", 5.0); sv(fo, "Roughness", 0.68)
    tex = nd("ShaderNodeTexCoord", -900, -260)
    nt.links.new(tex.outputs["Object"], fo.inputs["Vector"])
    fmul = nd("ShaderNodeMath", -480, -260, operation='MULTIPLY')
    nt.links.new(sep.outputs["Green"], fmul.inputs[0])
    nt.links.new(fo.outputs["Fac"], fmul.inputs[1])
    fgain = nd("ShaderNodeMath", -300, -260, operation='MULTIPLY'); sv(fgain, 1, 1.10)
    nt.links.new(fmul.outputs[0], fgain.inputs[0])
    fclamp = nd("ShaderNodeClamp", -140, -260)
    nt.links.new(fgain.outputs[0], fclamp.inputs["Value"])

    foam = nd("ShaderNodeRGB", -300, -60); foam.outputs[0].default_value = (0.72, 0.75, 0.77, 1)
    col = nd("ShaderNodeMix", 40, 60, data_type='RGBA', blend_type='MIX')
    nt.links.new(fclamp.outputs[0], col.inputs["Factor"])
    nt.links.new(lagmix.outputs[2], col.inputs[6])
    nt.links.new(foam.outputs[0], col.inputs[7])

    diff = nd("ShaderNodeBsdfDiffuse", 320, -60)
    nt.links.new(col.outputs[2], diff.inputs["Color"])
    sv(diff, "Roughness", 0.25)
    gl = nd("ShaderNodeBsdfGlossy", 320, 200)
    sv(gl, "Roughness", 0.06); sv(gl, "Color", (0.92, 0.95, 1.0, 1))
    fres = nd("ShaderNodeFresnel", 320, 400); sv(fres, "IOR", 1.333)
    # surf is rough and non-reflective; open water is glossy
    # Clamp the specular share. Physically the sea is nearly all sky reflection at a
    # grazing angle, which renders pale; the references paint it as saturated blue
    # with only glints, so the reflection is deliberately held back.
    # The references paint water as a flat saturated body with only glints. At a
    # low camera the Fresnel term approaches 1 and a 0.42 share of sky reflection
    # turned the lagoon into pale swimming-pool cyan.
    # Fresnel share, uncapped enough to actually do its job. REF_04 looks straight
    # down - Fresnel near zero, so the water shows its body colour and measures
    # 54/121/129. REF_03 looks ACROSS the lagoon at a few degrees, where Fresnel
    # approaches one and the surface should be a mirror for the dark cliffs ringing
    # it; that is why the same water reads 43/112/117 there. Holding the share at
    # 0.13 made the two views identical and left REF_03's foreground 70 levels too
    # bright. The glossy colour is not sky here - it picks up whatever surrounds it.
    fcap = nd("ShaderNodeMath", 500, 560, operation='MULTIPLY'); sv(fcap, 1, 0.62)
    fmix = nd("ShaderNodeMath", 660, 400, operation='MULTIPLY')
    inv = nd("ShaderNodeMath", 360, 520, operation='SUBTRACT')
    sv(inv, 0, 1.0)
    nt.links.new(fclamp.outputs[0], inv.inputs[1])
    nt.links.new(fres.outputs[0], fcap.inputs[0])
    nt.links.new(fcap.outputs[0], fmix.inputs[0])
    nt.links.new(inv.outputs[0], fmix.inputs[1])
    mixs = nd("ShaderNodeMixShader", 700, 0)
    nt.links.new(fmix.outputs[0], mixs.inputs["Fac"])
    nt.links.new(diff.outputs[0], mixs.inputs[1])
    nt.links.new(gl.outputs[0], mixs.inputs[2])
    nt.links.new(mixs.outputs[0], out.inputs["Surface"])

    # gentle chop
    wav = nd("ShaderNodeTexNoise", 40, -520, noise_dimensions='3D')
    sv(wav, "Scale", 1.6); sv(wav, "Detail", 6.0); sv(wav, "Roughness", 0.55)
    nt.links.new(tex.outputs["Object"], wav.inputs["Vector"])
    bump = nd("ShaderNodeBump", 320, -520)
    sv(bump, "Strength", 0.10); sv(bump, "Distance", 0.35)
    nt.links.new(wav.outputs["Fac"], bump.inputs["Height"])
    for n in (diff, gl):
        nt.links.new(bump.outputs["Normal"], n.inputs["Normal"])
    return m
