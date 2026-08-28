"""Phase: tropical daylight rig + sky + preview water, tuned to the reference colour key.

blender -b blender/Island_Master.blend --python scripts/12_lighting.py -- \
  [--sun 5.5] [--world 2.2] [--exposure 0.0] [--view Standard|AgX|Filmic] [--save]
"""
import bpy, os, sys, json, math, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import t3_variant_params

ROOT = BC.ROOT
PAL = json.load(open(os.path.join(ROOT, "references/analysis/palette.json")))
def L(k, m=1.0):
    c = PAL[k]["linear"]; return (c[0]*m, c[1]*m, c[2]*m, 1.0)

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--sun", type=float, default=5.5)
ap.add_argument("--world", type=float, default=2.2)
ap.add_argument("--exposure", type=float, default=0.0)
ap.add_argument("--view", default="Standard")
ap.add_argument("--look", default="None")
ap.add_argument("--elev", type=float, default=54.0)
# Azimuth is the Z rotation of the sun EMPTY, not a compass bearing. With elevation
# 54 and azimuth -34 the light travels toward (+0.33, +0.49, -0.81), i.e. it arrives
# from the front-left and above - the front cliffs and the arch face are lit, and
# shadows fall to the rear-right as they do in the references.
ap.add_argument("--azim", type=float, default=-34.0)
ap.add_argument("--cloud-strength", dest="cloud_strength", type=float, default=1.15)
ap.add_argument("--cloud-cover", dest="cloud_cover", type=float, default=0.56)
ap.add_argument("--variant", choices=("base", "t3"), default="base")
ap.add_argument("--save", action="store_true")
A = ap.parse_args(argv)


def sky_world(strength, cloud_cover=0.52, cloud_gain=1.0, cloud_height=1.0):
    """Sky gradient + a cloud layer computed from the view direction.

    Clouds live in the WORLD shader rather than on a geometry dome. A dome only works
    if the camera sits inside it looking at a decent slice of sky; the exterior view is
    a 154 mm lens seeing about five degrees above the horizon, and the dome's surface is
    at the horizon there, so it never appeared. Projecting the view direction onto a
    virtual cloud plane puts cumulus exactly where the references have them.
    """
    w = bpy.data.worlds.get("WORLD_Tropical") or bpy.data.worlds.new("WORLD_Tropical")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()

    def nd(kind, x, y, **kw):
        n = nt.nodes.new(kind); n.location = (x, y)
        for k, v in kw.items():
            if hasattr(n, k): setattr(n, k, v)
        return n
    def sv(n, k, v):
        try: n.inputs[k].default_value = v
        except Exception: pass

    out = nd("ShaderNodeOutputWorld", 1200, 0)
    bg = nd("ShaderNodeBackground", 1000, 0)
    sv(bg, "Strength", strength)

    tex = nd("ShaderNodeTexCoord", -900, 0)
    sep = nd("ShaderNodeSeparateXYZ", -700, 0)
    nt.links.new(tex.outputs["Generated"], sep.inputs[0])

    # ---- gradient ----------------------------------------------------------
    ramp = nd("ShaderNodeValToRGB", -260, 160); ramp.color_ramp.interpolation = 'EASE'
    e = ramp.color_ramp.elements
    # REF_03 looks steeply upward, where the reference sky is a pale teal crowded
    # with cumulus - not the deep saturated blue a straight zenith gradient gives.
    # Written as explicit linear radiances solved from the photographic targets, not
    # from the painted palette. The palette's sky_horizon is a pale TEAL - green
    # ahead of blue - and a sea seen from the air mirrors the sky a few degrees
    # above the horizon, so every water surface in the build was reflecting green.
    # Attributing it took two renders: with the glossy lobe off the ocean measured
    # 2/98/127 against a target of 16/87/124, and with the scatter off instead it
    # measured 39/71/94 - the reflection alone, green-dominant and blue-poor.
    # Measured: T2 zenith 22/144/225, T1 upward 119/176/245, T3 horizon 97/173/217.
    e[0].position = 0.00; e[0].color = (0.132, 0.479, 0.780, 1.0)   # horizon
    e[1].position = 1.00; e[1].color = (0.009, 0.310, 0.838, 1.0)   # zenith
    b1 = ramp.color_ramp.elements.new(0.10); b1.color = (0.115, 0.455, 0.800, 1.0)
    b2 = ramp.color_ramp.elements.new(0.40); b2.color = (0.060, 0.385, 0.820, 1.0)
    mr = nd("ShaderNodeMapRange", -460, 160)
    sv(mr, 1, -0.02); sv(mr, 2, 0.75)
    nt.links.new(sep.outputs["Z"], mr.inputs[0])
    nt.links.new(mr.outputs[0], ramp.inputs["Fac"])

    # ---- cloud plane projection: uv = (x, y) / z * height -------------------
    zc = nd("ShaderNodeMath", -520, -220, operation='MAXIMUM'); sv(zc, 1, 0.012)
    nt.links.new(sep.outputs["Z"], zc.inputs[0])
    ux = nd("ShaderNodeMath", -340, -140, operation='DIVIDE')
    uy = nd("ShaderNodeMath", -340, -280, operation='DIVIDE')
    nt.links.new(sep.outputs["X"], ux.inputs[0]); nt.links.new(zc.outputs[0], ux.inputs[1])
    nt.links.new(sep.outputs["Y"], uy.inputs[0]); nt.links.new(zc.outputs[0], uy.inputs[1])
    sx = nd("ShaderNodeMath", -180, -140, operation='MULTIPLY'); sv(sx, 1, cloud_height)
    sy = nd("ShaderNodeMath", -180, -280, operation='MULTIPLY'); sv(sy, 1, cloud_height)
    nt.links.new(ux.outputs[0], sx.inputs[0]); nt.links.new(uy.outputs[0], sy.inputs[0])
    comb = nd("ShaderNodeCombineXYZ", -20, -210)
    nt.links.new(sx.outputs[0], comb.inputs["X"]); nt.links.new(sy.outputs[0], comb.inputs["Y"])

    n1 = nd("ShaderNodeTexNoise", 160, -210, noise_dimensions='2D')
    sv(n1, "Scale", 1.35); sv(n1, "Detail", 8.0); sv(n1, "Roughness", 0.58)
    nt.links.new(comb.outputs["Vector"], n1.inputs["Vector"])
    cr = nd("ShaderNodeValToRGB", 340, -210)
    # NOTE: cloud_cover is a THRESHOLD - lower means more cloud, not less.
    cr.color_ramp.elements[0].position = max(0.0, cloud_cover - 0.02)
    cr.color_ramp.elements[1].position = min(1.0, cloud_cover + 0.24)
    nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"])
    # fade the deck out toward the horizon and toward the zenith
    fade = nd("ShaderNodeMapRange", 340, -420)
    sv(fade, 1, 0.006); sv(fade, 2, 0.12)
    nt.links.new(sep.outputs["Z"], fade.inputs[0])
    cm = nd("ShaderNodeMath", 560, -300, operation='MULTIPLY')
    nt.links.new(cr.outputs["Color"], cm.inputs[0])
    nt.links.new(fade.outputs[0], cm.inputs[1])
    cg = nd("ShaderNodeMath", 720, -300, operation='MULTIPLY'); sv(cg, 1, cloud_gain)
    nt.links.new(cm.outputs[0], cg.inputs[0])
    cc = nd("ShaderNodeClamp", 860, -300)
    nt.links.new(cg.outputs[0], cc.inputs["Value"])

    white = nd("ShaderNodeRGB", 560, -60); white.outputs[0].default_value = (1.0, 1.0, 1.02, 1)
    mix = nd("ShaderNodeMix", 840, 60); mix.data_type = 'RGBA'
    nt.links.new(cc.outputs[0], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(white.outputs[0], mix.inputs[7])
    # What the CAMERA sees must stay a saturated tropical blue, but what the sky
    # BOUNCES has to be close to neutral: a blue ambient was rendering shaded
    # limestone at sRGB B=116 where the reference sits at 86, i.e. warm rock going
    # grey-blue in shadow. Split the two with a Light Path node.
    hue = nd("ShaderNodeHueSaturation", 900, -560)
    # MEASURED: the canopy's shadow fraction was 2% against the references' 42-52%,
    # because sky fill sat at 0.51 of the key. Clear midday is 0.15-0.25. This value
    # is on the DIFFUSE-ray branch only, so the visible sky and the water's
    # reflection of it are untouched - only the fill is pulled down.
    sv(hue, "Saturation", 0.55); sv(hue, "Value", 0.80)
    nt.links.new(mix.outputs[2], hue.inputs["Color"])
    # ...and what the sea REFLECTS is the camera-visible sky, not the neutral
    # bounce version. Splitting on "Is Camera Ray" handed every glossy ray the
    # desaturated sky, so the ocean was mirroring a pale grey dome: that is where
    # the open water's red pedestal of 38 came from against a reference red of 3.
    # Split on "Is Diffuse Ray" instead - only the bounce is neutralised.
    sat = nd("ShaderNodeHueSaturation", 900, 200)
    sv(sat, "Saturation", 1.00); sv(sat, "Value", 1.00)
    nt.links.new(mix.outputs[2], sat.inputs["Color"])
    lp = nd("ShaderNodeLightPath", 700, 320)
    pick = nd("ShaderNodeMix", 960, 60); pick.data_type = 'RGBA'
    nt.links.new(lp.outputs["Is Diffuse Ray"], pick.inputs["Factor"])
    nt.links.new(sat.outputs["Color"], pick.inputs[6])
    nt.links.new(hue.outputs["Color"], pick.inputs[7])
    nt.links.new(pick.outputs[2], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def sun(strength, elev, azim):
    BC.ensure_collections()
    c = BC.coll("11_LIGHTING")
    sd = bpy.data.lights.get("SUN_Key") or bpy.data.lights.new("SUN_Key", 'SUN')
    sd.energy = strength
    sd.angle = math.radians(1.2)
    # Tropical midday sun, warmed slightly: the references' limestone reads
    # 1.00 : 0.94 : 0.67 in linear and a neutral key plus a blue sky fill was
    # rendering it 1.00 : 1.00 : 0.95, i.e. grey.
    sd.color = (1.0, 0.880, 0.720)
    ob = bpy.data.objects.get("SUN_Key")
    if ob is None:
        ob = bpy.data.objects.new("SUN_Key", sd); c.objects.link(ob)
    ob.data = sd
    ob.rotation_euler = (math.radians(90-elev), 0.0, math.radians(azim))
    ob.location = (0, 0, 220)
    # soft sky-blue fill from the shaded side, so cave walls stay cool but readable
    fd = bpy.data.lights.get("SUN_Fill") or bpy.data.lights.new("SUN_Fill", 'SUN')
    fd.energy = strength*0.075
    fd.angle = math.radians(28.0)
    # A strongly blue fill washed the warm limestone to neutral grey and pushed
    # the canopy toward sage. Keep the sky bounce, but much less saturated.
    # Even at 7.5 % the blue fill was pushing shaded limestone to sRGB B=123 where
    # the reference sits at 86. Keep the sky bounce nearly neutral.
    fd.color = (1.0, 0.968, 0.905)
    fo = bpy.data.objects.get("SUN_Fill")
    if fo is None:
        fo = bpy.data.objects.new("SUN_Fill", fd); c.objects.link(fo)
    fo.data = fd
    fo.rotation_euler = (math.radians(90-38), 0.0, math.radians(azim+165))
    fo.location = (0, 0, 220)
    return ob


def clouds(strength=1.0, coverage=0.55, height=900.0):
    """Cumulus backdrop. REF_01 is half sky and the clouds carry a lot of its
    character; a bare gradient reads empty. Preview only - never exported."""
    BC.ensure_collections()
    c = BC.coll("11_LIGHTING")
    name = "NOEXPORT_CloudDeck"
    old = bpy.data.objects.get(name)
    if old:
        me = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6200.0, segments=64, ring_count=32,
                                         location=(0, 0, 0.0))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (1.0, 1.0, 0.30)
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    c.objects.link(ob)
    for attr in ("visible_diffuse", "visible_glossy", "visible_shadow",
                 "visible_transmission", "visible_volume_scatter"):
        if hasattr(ob, attr): setattr(ob, attr, False)
    m = bpy.data.materials.get("MAT_Clouds") or bpy.data.materials.new("MAT_Clouds")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (460, 120)
    emit.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1)
    emit.inputs["Strength"].default_value = strength
    trans = nt.nodes.new("ShaderNodeBsdfTransparent"); trans.location = (460, -120)
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (620, 0)
    tex = nt.nodes.new("ShaderNodeTexCoord"); tex.location = (-620, 0)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-420, 0)
    n1.noise_dimensions = '3D'
    n1.inputs["Scale"].default_value = 5.5
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.62
    nt.links.new(tex.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-200, 0)
    ramp.color_ramp.elements[0].position = max(0.0, coverage - 0.06)
    ramp.color_ramp.elements[1].position = min(1.0, coverage + 0.14)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    # keep clouds off the lower sky so the horizon stays clean
    # Gate on OBJECT-space Z, which on a centred sphere is just sin(elevation).
    # REF_01 is a 154 mm lens: it only sees ~5 deg of sky above the horizon, so the
    # cloud band has to start almost at the horizon or it is never in shot.
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-420, -300)
    nt.links.new(tex.outputs["Object"], sep.inputs[0])
    nrm = nt.nodes.new("ShaderNodeMath"); nrm.location = (-300, -380)
    nrm.operation = 'DIVIDE'; nrm.inputs[1].default_value = 1860.0
    nt.links.new(sep.outputs["Z"], nrm.inputs[0])
    band = nt.nodes.new("ShaderNodeMapRange"); band.location = (-200, -300)
    band.inputs[1].default_value = 0.004; band.inputs[2].default_value = 0.16
    nt.links.new(nrm.outputs[0], band.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.location = (60, -140); mul.operation = 'MULTIPLY'
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(band.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs["Fac"])
    nt.links.new(trans.outputs[0], mix.inputs[1])
    nt.links.new(emit.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    ob.data.materials.clear(); ob.data.materials.append(m)
    return ob


def water():
    """Depth-graded stylised water surface + surf. See scripts/lib/water.py."""
    import water as W
    if A.variant == "t3":
        # water.py bakes seabed depth into the polar surface; the REF_06 lobe
        # therefore needs the same isolated parameter set as its terrain mesh.
        W.P = t3_variant_params()
    BC.ensure_collections()
    ob, info = W.build_surface(collection=BC.coll("10_WATER_PREVIEW"))
    mat = W.material(PAL)
    ob.data.materials.clear(); ob.data.materials.append(mat)
    print(f"WATER verts={info['verts']} tris={info['tris']} "
          f"max_depth={info['depth_max']:.1f}m surf={info['surf_frac']*100:.1f}%")
    return mat


def _old_water():
    m = bpy.data.materials.get("MAT_Water_Preview") or bpy.data.materials.new("MAT_Water_Preview")
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy"); glossy.location = (500, 220)
    glossy.inputs["Roughness"].default_value = 0.045
    glossy.inputs["Color"].default_value = (1, 1, 1, 1)
    refr = nt.nodes.new("ShaderNodeBsdfRefraction"); refr.location = (500, -60)
    refr.inputs["Roughness"].default_value = 0.02
    refr.inputs["IOR"].default_value = 1.333
    mixs = nt.nodes.new("ShaderNodeMixShader"); mixs.location = (720, 0)
    fres = nt.nodes.new("ShaderNodeFresnel"); fres.location = (500, 420)
    fres.inputs["IOR"].default_value = 1.333
    nt.links.new(fres.outputs[0], mixs.inputs["Fac"])
    nt.links.new(refr.outputs[0], mixs.inputs[1])
    nt.links.new(glossy.outputs[0], mixs.inputs[2])
    nt.links.new(mixs.outputs[0], out.inputs["Surface"])
    # tint the transmitted ray by how far it travels before hitting the bottom
    tint = nt.nodes.new("ShaderNodeMix"); tint.location = (280, -60)
    tint.data_type = 'RGBA'
    sh = nt.nodes.new("ShaderNodeRGB"); sh.location = (60, -60)
    sh.outputs[0].default_value = L("lagoon_shallow", 2.90)
    dp = nt.nodes.new("ShaderNodeRGB"); dp.location = (60, -260)
    dp.outputs[0].default_value = L("ocean_deep", 1.85)
    nt.links.new(sh.outputs[0], tint.inputs[6])
    nt.links.new(dp.outputs[0], tint.inputs[7])
    tint.inputs["Factor"].default_value = 0.10
    nt.links.new(tint.outputs[2], refr.inputs["Color"])
    # a light absorbing volume keeps depth reading without crushing to black
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption"); vol.location = (500, -420)
    vol.inputs["Color"].default_value = L("lagoon_shallow", 4.6)
    # 0.012 over the lagoon's 7.6 m crushed the bottom to navy. The reference's
    # water is clear enough to read the sand through it.
    vol.inputs["Density"].default_value = 0.005
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    # ripple normal
    tex = nt.nodes.new("ShaderNodeTexCoord"); tex.location = (-300, -500)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-100, -500)
    n1.inputs["Scale"].default_value = 0.9
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.58
    nt.links.new(tex.outputs["Object"], n1.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (140, -500)
    bump.inputs["Strength"].default_value = 0.13
    bump.inputs["Distance"].default_value = 0.30
    nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
    for n in (glossy, refr):
        nt.links.new(bump.outputs["Normal"], n.inputs["Normal"])
    return m


if __name__ == "__main__":
    sky_world(A.world, cloud_cover=A.cloud_cover, cloud_gain=A.cloud_strength)
    sun(A.sun, A.elev, A.azim)
    water()
    sc = bpy.context.scene
    try:
        sc.view_settings.view_transform = A.view
        sc.view_settings.look = A.look
    except Exception as e:
        print("view transform:", e)
    sc.view_settings.exposure = A.exposure
    print(f"LIGHTING sun={A.sun} world={A.world} view={A.view} look={A.look} "
          f"exposure={A.exposure} elev={A.elev} azim={A.azim}")
    if A.save:
        target = "Island_T3.blend" if A.variant == "t3" else "Island_Master.blend"
        BC.save_blend(os.path.join(ROOT, "blender", target))
    print("LIGHTING_DONE")
