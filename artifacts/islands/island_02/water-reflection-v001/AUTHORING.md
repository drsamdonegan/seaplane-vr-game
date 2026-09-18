# Water reflection attribution study

Parent: verified 0b5bfc1b, current ShoreFinish01 source/ShoreFinish03 material.
NI-AAA remains ACTIVE. This study is diagnostic progress; no visual revision is retained.

The first editor was PID7312. Official serial Unreal MCP verified the complete current
584-actor scene against ShoreFinish, then reviewed held beach and float-height views.
The compact-arch reference photo6 was reviewed for reflected limestone, turquoise depth
and surface variation. Current source geometry, physical water, atlas and gameplay stayed
unchanged throughout. No Blender geometry work, C++, Blueprint, renderer-setting or build.

## Trials and controls

- WaterReflection01 adds two broad low-slope noise scales to Custom14 inside the existing
  destination mask. It compiled, but did not visibly resolve the flat arch band. Rejected.
- WaterReflection02 instead transfers an estimate of unresolved ripple slope variance to
  roughness in Custom9. It darkened the band and produced an additional smooth patch;
  it did not fix the shape. Rejected. It does not include the first normal-code change.
- NoRefraction fixes the pixel-normal-offset strength at1. The band remains.
- ReflectionOnly sets base/emissive to0 and opacity to1, retaining the lit shading model,
  normal and roughness. The band remains in its dark water. This control still includes
  direct specular lighting: it does NOT isolate captured reflection alone.
- Excluding GEN_Sea from reflection captures, followed by native Build Reflection Captures,
  did not resolve the band. GEN_Sea is Movable; engine static capture culling is relevant.
- Restoring that flag, lowering the capture from600 to20cm and rebuilding also did not
  resolve the band. Height restored exactly. Both builds were reflection-only, no Lightmass.
- Capture brightness0 and Sun specular scale0 controls each left the band visible. Native
  property readback is recorded, but absence of a useful pixel change does not prove the
  render-thread capture binding or contribution is absent. Both restored to1.

All eight diagnostic material assets are saved for reproduction, unassigned. Their names
are in WaterReflection_V1Trial. None is an accepted production material. Material compiles
returned empty error arrays. The pre-existing engine CustomDepthWorldUnits debug-view
shader fallback remains in the raw log; do not claim every engine shader compiled cleanly.

The two reflection builds modified only the in-memory BuiltData. No map or BuiltData save
was issued. Current saved files were pinned before work and are verified after closing.
QUIT_EDITOR closed PID7312 normally; the following optional Slate request failed because
the endpoint had already shut down. There is no pending request to repeat.

## What the evidence does and does not establish

Actual images establish that these particular normal, roughness, refraction and capture
trials did not produce a useful fix. Do not repeat them or promote them on numeric checks.
The underlying cause of the remaining band is NOT yet proven. Screenshots have matching
camera poses and1280x900 dimensions, but animation time is not synchronized. No pixel-exact
water comparison, motion, performance, normal-control arrival or headset acceptance.

Fresh editor23640 verified the original saved world and all extra light/beach/HISM fields,
water graph/parameters and capture values, then closed normally. The first offline raw-JSON
comparison failed solely on two Color struct process addresses. Their numeric RGBA values
match exactly; the review records those two address-only differences and verifies every
other world value exactly. Raw observations are preserved, not rewritten to hide the check.

A fresh canopy view and complete21-group/1,162-plant material inspection are retained.
The22 material graphs include10 two-sided masked leaf materials, existing normal/base/alpha
textures and per-instance colour variation. No foliage material, instance, LOD or motion was
changed. This is the starting evidence for WP-03, not a canopy quality/performance pass.

Next: use this fresh canopy baseline for WP-03 appearance/cost work. For WP-01, inspect
actual rendered normal/depth fields and verify the capture contribution/binding before
another water parameter trial. If testing a different reflection method, use a distinct
bounded pilot and measure its renderer/VR cost and home effects; global clip-plane support
is currently0. Do not call the negative controls proof that the capture is ignored.
Preserve approved cliffs, latest sand fixes, contacts, water physics and both public builds.
