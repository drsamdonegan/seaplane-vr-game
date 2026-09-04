"""Let the water surface respond to its normal.

M_Water_Island was on TLM_VOLUMETRIC_NON_DIRECTIONAL, the default for translucent
materials, which discards the normal and produces no specular -- so the sea rendered
glassy no matter what WaveStrength or SparkleAmount were set to, and the ripple normal
map was doing nothing at all. TLM_SURFACE_PER_PIXEL_LIGHTING gives a per-pixel lit
translucent surface and is the mode a forward-shaded VR project wants.
"""
import unreal, os, json
SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
P = "/Game/SeaplaneVR/Environment/Materials/M_Water_Island"
m = unreal.EditorAssetLibrary.load_asset(P)
out = {"before": str(m.get_editor_property("translucency_lighting_mode"))}
m.set_editor_property("translucency_lighting_mode",
                      unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
try:
    unreal.MaterialEditingLibrary.recompile_material(m)
except Exception as e:
    out['recompile'] = str(e)[:80]
unreal.EditorAssetLibrary.save_asset(P)
out["after"] = str(m.get_editor_property("translucency_lighting_mode"))
open(os.path.join(SP, "out", "fix_water_lighting.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()
