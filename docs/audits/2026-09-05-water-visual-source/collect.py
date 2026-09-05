"""Host-only, reproducible source/pixel observations; writes only beside this script."""
from pathlib import Path
import hashlib
import json
import math

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
# This audit lives in the isolated sibling worktree, never in the active checkout.
G = Path("C:/Users/User/Desktop/seaplane-vr-game")
S = G.parent / "Seaplanes"
A = G.parent / "seaplane-vr-assets-mcp"
E = Path("C:/Program Files/Epic Games/UE_5.8/Engine")


def pin(path):
    data = path.read_bytes()
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


sources = [G / p for p in (
    "docs/ART_MATCH_GOAL.md", "scripts/game/build_island_level.py",
    "scripts/game/make_water_mpc.py", "scripts/game/navigation_scene_profile.py",
    "scripts/game/make_navigation_scene.py", "tools/unreal_art/build_water2.py",
    "tools/unreal_art/fix_water_lighting.py", "tools/unreal_art/build_rock_ws.py",
    "tools/unreal_art/add_deepplane.py", "tools/unreal_art/out/probe_water_mat.json",
    "tools/unreal_art/out/probe_watermode.json", "tools/unreal_art/out/probe_vals.json",
    "unreal/SeaplaneVR/Config/DefaultEngine.ini",
    "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Water/WaterSurfaceSubsystem.cpp",
    "gates/mcp/cockpit-instance-recovery-1/builder.json",
    "docs/audits/2026-09-05-water-scope/engine/gates/mcp/water-current-scope-1/builder.json",
    "docs/audits/2026-09-05-navigation-scene/engine/gates/mcp/navigation-scene-audit-1/builder.json",
)]
sources += [S / "docs/look" / p for p in ("water-shallow.md", "water-pool.md", "water-deep.md")]
sources += [E / p for p in (
    "Build/Build.version", "Shaders/Private/MaterialTemplate.ush",
    "Source/Runtime/Engine/Private/Materials/HLSLMaterialTranslator.cpp",
    "Source/Runtime/Engine/Classes/Engine/EngineTypes.h",
    "Source/Editor/MaterialEditor/Public/MaterialEditingLibrary.h")]
profile = A / "docs/audits/2026-09-05-navigation-runtime-export/bundle-final2/runtime-profile.json"
sources += [profile, Path(__file__)]
sources += [G / "unreal/SeaplaneVR/Content/SeaplaneVR/Environment/Materials" / (n + ".uasset")
            for n in ("M_Water_Island", "MI_Water_Island", "M_Sand_Island", "MI_Sand_Island",
                      "MI_DeepOcean", "M_Rock_Island", "MI_Rock_Island")]
sources += [G / "unreal/SeaplaneVR/Content/SeaplaneVR/Water/MPC_Water.uasset"]
pixels = []
for name, box in (("production-dock-viewport-1.png", (1500, 310, 1900, 440)),
                  ("production-cockpit-seat-viewport-1.png", (1750, 420, 1980, 620))):
    p = G / "gates" / name
    im = Image.open(p).convert("RGB")
    rgb = np.asarray(im.crop(box), dtype=float) / 255
    saturation = (rgb.max(2) - rgb.min(2)) / np.maximum(rgb.max(2), 1e-9)
    pixels.append({"image": pin(p), "size": list(im.size), "box_xyxy": list(box),
                   "median_rgb8": np.median(rgb.reshape(-1, 3), axis=0).tolist(),
                   "median_hsv_saturation": float(np.median(saturation)),
                   "scope": "manual visible-water ROI in editor screenshot; overlays and unmatched lighting preclude acceptance"})
    pixels[-1]["median_rgb8"] = [round(x * 255, 4) for x in pixels[-1]["median_rgb8"]]

# Analytic graph consequences, NOT observed current parameter values or UE pixel predictions.
opacity = []
for elevation in (5, 10, 20, 45, 90):
    f = .04 + .96 * (1 - math.sin(math.radians(elevation))) ** 4
    old, candidate = .44 + (.90 - .44) * f, .44 + (.60 - .44) * f
    opacity.append({"view_elevation_deg": elevation, "fresnel": f,
                    "historical_example_alpha": old, "candidate_example_alpha": candidate,
                    "background_weight_increase": old - candidate})
v = np.array((.2, -.3, 2.8))
normal_error = max(float(np.max(np.abs(v / np.linalg.norm(v) - (v * k) / np.linalg.norm(v * k))))
                   for k in (.01, .55, 1.5, 9))
assert normal_error < 1e-14
assert all(r["candidate_example_alpha"] <= r["historical_example_alpha"] for r in opacity)
bundle = json.loads(profile.read_text())
result = {"schema": "water-visual-source-audit-v1", "acceptance_eligible": False,
          "status": "SOURCE_AND_HOST_OBSERVATIONS_ONLY_NATIVE_PREFLIGHT_PENDING",
          "engine": json.loads((E / "Build/Build.version").read_text()),
          "sources": [pin(p) for p in sources], "editor_pixel_observations": pixels,
          "analytic_not_runtime": {"opacity_assumptions": {"flat": .44, "old_edge": .9,
              "candidate_edge": .6, "fresnel_exponent": 4, "fresnel_f0": .04},
              "opacity": opacity, "uniform_positive_normal_scale_max_error": normal_error,
              "UV_world_period_m": {str(t): {"old_6km_assumption": 6000 / t, "current_20km": 20000 / t}
                                    for t in (2400, 3000, 9000, 26000, 34000)}},
          "source_geometry_not_image_scale": {"lane": bundle["lane"], "seabed_bounds_source_m": {
              row["mesh_name"]: row["bounds_local_source_m"] for row in bundle["assets"]
              if row["mesh_name"] in ("SM_NAV_Beach", "SM_NAV_DeepSeabed", "SM_NAV_EntranceSeabed", "SM_NAV_OuterShelf")}}}
(HERE / "observations.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
print(json.dumps({"status": result["status"], "source_count": len(sources), "normal_error": normal_error,
                  "output": pin(HERE / "observations.json")}, indent=2))
