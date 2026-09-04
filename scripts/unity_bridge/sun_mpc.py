"""One MaterialParameterCollection carrying the current shot's sun, for every material that
needs a sun VECTOR rather than a sun light.

Why this exists (blocker-plan F8's scheduled consolidation, pulled forward the moment the
third shot arrived):

Analytic terms in a forward renderer have to know where the sun is -- the water's sun-sparkle
lobe is `saturate(dot(ReflectionVectorWS, sunDir))^900`, a 2.7-degree cone that fires only
where the surface mirrors the sun into the camera. Those terms used to BAKE a sun vector at
material-build time. With one global sun that was merely fragile (it went stale through three
sun moves; see TRAPS). With per-shot suns it is impossible: three shots now carry two
different suns, and a baked vector can only be correct in one of them. Measured consequence
before this landed -- rule 4 ("sunlight present") read 0.04% in the cove and 0.02% in ue03,
because the cove's sparkle was aimed at the aerial's sun and simply never fired.

An MPC is the right shape for this: the material samples a parameter, and `render_shots.py`
writes the value per shot immediately after it rotates the Sun actor, from the SAME
`sun_math` functions the light itself uses. One source, three shots, no bake.

Parameters:
    SunDirWS   xyz = unit vector TOWARD the sun in Unreal world axes; w unused.
    DownSun2   xy  = horizontal down-sun direction; zw = its perpendicular.

Materials should FALL BACK to a baked constant when the collection is missing, and record
which path they took -- a silently missing MPC would look exactly like a sun that never fires.
"""
import unreal

PKG = "/Game/Generated/UnityIsland"
MPC_PATH = PKG + "/Materials/MPC_Sun"
P_SUNDIR = "SunDirWS"
P_DOWNSUN = "DownSun2"


def ensure(res=None):
    """Load or create the collection, guaranteeing both vector parameters exist.

    Returns the asset, or None if it could not be made (callers then bake a constant).
    Idempotent: safe to call from every build script.
    """
    try:
        mpc = unreal.EditorAssetLibrary.load_asset(MPC_PATH)
        if mpc is None:
            mpc = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                "MPC_Sun", PKG + "/Materials",
                unreal.MaterialParameterCollection,
                unreal.MaterialParameterCollectionFactoryNew())
        if mpc is None:
            return None

        existing = {}
        try:
            for v in (mpc.get_editor_property("vector_parameters") or []):
                existing[str(v.get_editor_property("parameter_name"))] = v
        except Exception:
            existing = {}

        wanted = []
        for name, default in ((P_SUNDIR, (0.63, -0.29, 0.72, 0.0)),
                              (P_DOWNSUN, (-0.91, 0.42, -0.42, -0.91))):
            if name in existing:
                wanted.append(existing[name])
                continue
            p = unreal.CollectionVectorParameter()
            p.set_editor_property("parameter_name", name)
            p.set_editor_property("default_value",
                                  unreal.LinearColor(default[0], default[1],
                                                     default[2], default[3]))
            wanted.append(p)
        mpc.set_editor_property("vector_parameters", wanted)
        unreal.EditorAssetLibrary.save_asset(MPC_PATH)
        if res is not None:
            res.setdefault("sun_mpc", {})["path"] = MPC_PATH
            res.setdefault("sun_mpc", {})["parameters"] = [P_SUNDIR, P_DOWNSUN]
        return mpc
    except Exception as exc:
        if res is not None:
            res.setdefault("errors", []).append("sun MPC ensure: %s" % str(exc)[:160])
        return None


def write(bearing_deg, elevation_deg, res=None):
    """Push one shot's sun into the collection. Called per shot, just after the Sun actor is
    rotated, so the vector and the light can never disagree."""
    import sun_math
    mpc = ensure(res)
    if mpc is None:
        return None
    d = sun_math.sun_dir_ue(bearing_deg, elevation_deg)
    ds, pp = sun_math.downsun_2d(bearing_deg)
    rec = {"bearing": bearing_deg, "elevation": elevation_deg,
           "SunDirWS": [round(v, 4) for v in d],
           "DownSun2": [round(ds[0], 4), round(ds[1], 4), round(pp[0], 4), round(pp[1], 4)]}
    sd = unreal.LinearColor(d[0], d[1], d[2], 0.0)
    dn = unreal.LinearColor(ds[0], ds[1], pp[0], pp[1])

    # The runtime setter is `unreal.MaterialLibrary` in UE 5.8 -- NOT
    # MaterialParameterCollectionLibrary or KismetMaterialLibrary, both of which are absent
    # here (probed, not assumed; the Blueprint node's C++ home does not match its Python name).
    written = False
    lib = getattr(unreal, "MaterialLibrary", None)
    if lib is not None and hasattr(lib, "set_vector_parameter_value"):
        try:
            world = unreal.get_editor_subsystem(
                unreal.UnrealEditorSubsystem).get_editor_world()
            lib.set_vector_parameter_value(world, mpc, P_SUNDIR, sd)
            lib.set_vector_parameter_value(world, mpc, P_DOWNSUN, dn)
            written = True
            rec["written"] = "MaterialLibrary"
        except Exception as exc:
            rec["written"] = "MaterialLibrary FAILED: %s" % str(exc)[:120]

    if not written:
        # Fallback: rewrite the collection's DEFAULTS. A parameter with no runtime override
        # resolves to its default, so this reaches the shader too; it dirties the asset per
        # shot, which is why it is second choice rather than first.
        try:
            params = list(mpc.get_editor_property("vector_parameters") or [])
            for prm in params:
                nm = str(prm.get_editor_property("parameter_name"))
                if nm == P_SUNDIR:
                    prm.set_editor_property("default_value", sd)
                elif nm == P_DOWNSUN:
                    prm.set_editor_property("default_value", dn)
            mpc.set_editor_property("vector_parameters", params)
            unreal.EditorAssetLibrary.save_asset(MPC_PATH)
            written = True
            rec["written"] = "default_value fallback"
        except Exception as exc:
            rec["written"] = "FAILED: %s" % str(exc)[:140]
            if res is not None:
                res.setdefault("errors", []).append("sun MPC write: %s" % str(exc)[:160])
    if res is not None:
        res["sun_mpc_written"] = rec
    return rec
