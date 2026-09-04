"""
Why is the sky rendering pure black?

Measured: the aerial's sky region samples rgb(0,0,0) exactly, and with the sky dome dark the
capture skylight has nothing to gather, which is why every other surface went dark with it.
Absolute zero is the interesting part -- an emissive dome that merely built wrong would still
show the height fog in front of it, so this looks less like a bad colour and more like nothing
being drawn at all.

This reports what the level and the material actually contain, rather than guessing again.
"""
import unreal, os, json, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "diag_sky_result.json")
LEVEL = "/Game/Generated/UnityIsland/Maps/L_UnityIsland"
MAT = "/Game/Generated/UnityIsland/Materials/M_Island_SkyDome"

res = {"errors": []}
try:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()

    for a in actors:
        lbl = a.get_actor_label()
        if lbl == "SkyDome":
            c = a.get_component_by_class(unreal.StaticMeshComponent)
            info = {"scale": str(a.get_actor_scale3d()), "location": str(a.get_actor_location())}
            if c is not None:
                m = c.get_editor_property("static_mesh")
                info["mesh"] = m.get_name() if m else None
                info["material"] = c.get_material(0).get_name() if c.get_material(0) else None
                for p in ("visible", "hidden_in_game", "bounds_scale", "cast_shadow"):
                    try:
                        info[p] = str(c.get_editor_property(p))
                    except Exception:
                        pass
            res["skydome"] = info
        elif lbl == "SkyAtmosphere":
            comp = a.get_component_by_class(unreal.SkyAtmosphereComponent)
            res["skyatmosphere_present"] = comp is not None
        elif lbl == "HeightFog":
            comp = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            if comp is not None:
                d = {}
                for p in ("fog_density", "fog_max_opacity", "start_distance",
                          "fog_inscattering_luminance", "fog_height_falloff"):
                    try:
                        d[p] = str(comp.get_editor_property(p))
                    except Exception as e:
                        d[p] = "ERR " + str(e)[:60]
                res["fog"] = d
        elif lbl == "SkyLight":
            comp = a.get_component_by_class(unreal.SkyLightComponent)
            if comp is not None:
                res["skylight"] = {"intensity": str(comp.get_editor_property("intensity")),
                                   "source_type": str(comp.get_editor_property("source_type"))}

    # The material: does its emissive input actually lead anywhere, and what does the graph
    # look like? A material whose MP_EMISSIVE_COLOR never connected compiles fine and renders
    # black, which matches the measurement exactly.
    m = unreal.EditorAssetLibrary.load_asset(MAT)
    if m is None:
        res["errors"].append("sky material missing at " + MAT)
    else:
        mel = unreal.MaterialEditingLibrary
        res["material"] = {
            "expressions": mel.get_num_material_expressions(m),
            "shading_model": str(m.get_editor_property("shading_model")),
            "blend_mode": str(m.get_editor_property("blend_mode")),
        }
        for p in ("two_sided", "is_sky", "used_with_static_lighting"):
            try:
                res["material"][p] = str(m.get_editor_property(p))
            except Exception:
                pass
        try:
            res["material"]["emissive_connected"] = bool(
                mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR))
        except Exception as e:
            res["material"]["emissive_connected"] = "UNQUERYABLE: " + str(e)[:80]

    res["ok"] = True
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1200])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[diag-sky] wrote " + RESULT)
