# Fly-through clouds

The Journey map has a drifting, broken volumetric cloud layer starting at 450 m
above sea level. Its authored layer extends to 1,050 m; the visible cloud shapes
leave open gaps. Climb into a bank to enter mist and lose distant visibility, or
climb above it and look down through the gaps. Clouds have no collision.

`ENV_FlythroughClouds` uses a project material instance of Unreal's volume cloud
material. The original sky, sun, island geometry, aircraft controls and flight
model are retained. Water, foam and aircraft glass receive per-pixel cloud fog.
The smaller island's three wave samples share a wrapping sampler so cloud fog
fits the D3D11 SM5 sampler limit. The depth textures retain their clamp sampling.

Authoring settings are in `scripts/game/flythrough_clouds.json`. The fixed Unreal
MCP dispatcher accepts `CLOUD_INSPECT`, `CLOUD_APPLY`,
`CLOUD_TRANSLUCENCY_APPLY`, `CLOUD_SAVE` and `CLOUD_AUDIT` through
`seaplane_toolset.new_island.NewIslandTools.operate`. Inspect the loaded Journey
world first, apply serially, and save explicitly. Reapply the translucency step
if a water/material builder regenerates one of its four named materials.

The renderer uses half-resolution cloud tracing and a 1 km sampling distribution
with at least eight samples. The engine's default 15 km interval visibly
undersamples this low layer. Reflection and shadow sample scales are reduced;
no renderer switch or temporal antialiasing is introduced.

Validation on 27 September 2026:

- Four affected translucent materials compile successfully after resolving the
  water sampler limit. Cloud material and Journey map save and audit pass.
- Native views below, inside and above clouds, and at the shore, were reviewed.
  Water now appears behind clouds in elevated views; the earlier coarse sampling
  artifacts are resolved.
- Native evidence: `gates/flythrough-clouds`, final editor views `candidate-05`.
- Editor/game build, cook, archive and package integrity checks pass. Both normal
  launchers select `D:/SeaplaneVR-Builds/flythrough-clouds-1/archive/Windows`.
- Four packaged diagnostic views pass visual review. Runtime checks confirm the
  cloud altitude, thickness, disabled collision and sampling settings, correct
  Journey boot setup, and clean exit. Evidence: `runtime/verification.json` and
  `runtime/Frames` under the native evidence directory above.
- The cloud pass measured 1.36–2.65 ms across four 120-frame desktop samples
  (RTX 3070, 1600 × 900, mono, D3D11 SM5). These are pass timings, not an A/B
  performance delta or a headset frame-rate qualification.
- Offscreen startup remained behind the existing foreground-focus guard;
  diagnostic cameras rendered the reviewed views. Interactive startup was not
  visually accepted. Cold disk loading required a longer observation window.
- No aircraft flight campaign or headset performance qualification was run.
