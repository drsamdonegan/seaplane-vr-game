# Softer lagoon water in the wooded cove

2026-09-19. Current art review build: **new-island-water-polish-1**. Both existing local
PSVR2 launchers select this verified archive; previous builds remain intact. NI-AAA is
ACTIVE, classification PROGRESS. The accepted cliffs, fuller wooded rim, detailed beach,
small camp and floating barrel jetty are retained. This pass changes one water binding.

![Current lagoon from the beach](packaged-beach_to_water.png)

![Current wooded island](packaged-whole_island.png)

![Beach and camp](packaged-camp_arrival.png)

More actual packaged views: [overhead](packaged-lagoon_overhead.png),
[offshore](packaged-offshore_approach.png), [arch](packaged-arch_passage.png),
[inner wall](packaged-inner_wall.png), [canopy](packaged-canopy_detail.png).

The lagoon has a softer turquoise/teal response across the sun/shadow boundary and less
regular ripples. Compare the [previous packaged beach](../2026-09-19-playable-delivery/reflection-beach_to_water.png)
or the matched native [baseline](baseline-beach.png), [light-only](light-beach.png) and
[retained ripples](ripples-beach.png). The water-only diffuse/scatter change is local to
the destination. The new footprint-filtered advected normal detail uses no new textures.
The shader's original expression is retained outside the destination mask. Physical
water height, refraction/depth/foam, reflection flags and all instance parameters remain exact.
The warm [home baseline](warm-baseline-home.png) and [home candidate](warm-retained-home.png)
were reviewed with textures loaded. The initial unstreamed home image is retained only
as attempt history. No home-world change was needed.

[Actual moving water review](saved-motion.webp) contains44 native editor-camera frames,
losslessly encoded at their captured timings with no interpolation. This was captured
before save; the saved and fresh-reopened world is exactly the same reviewed candidate.
It is sparse monoscopic art evidence, not a played taxi, full-frame-rate aliasing test or
headset recording. [Frame/timing proof](motion-export.json) records decoded-pixel checks.
The earlier high-resolution method stalled and produced only2 frames; it is not used as
successful motion evidence. All callbacks, camera/settings and scene state were restored.

Fresh editor reopen verified all584 actors/components, both saved water versions and
their graphs, all parameters and reflection settings. Every accepted light/caustic,
beach scalar and canopy custom-data/LOD/velocity field matched. There are1,162 plants in
21 canopy groups. Only GEN_Sea's material slot differs from the previous production world.
No C++, Blueprint, controls, aircraft, collision or jetty physics changes. Explicit same-path
save preserved the reflection BuiltData hash; the prior map rollback is retained.

Four alternating600-frame editor beach captures measured GPU14.7651/14.7763/14.7702/14.7456ms.
Paired candidate deltas+0.0113/-0.0246ms show no material measured change in that workload.
The second run has native camera readback at each capture start/end; the first parser's
incorrect expectation of editor CSV View/Pos columns is retained as attempt history.
Editor system-resolution metadata is1920x1080, not proof of actual viewport render size.

The current packaged diagnostic run exited zero. Eight camera pairs and eight complete
600-frame CSVs verify native poses and1600x900 resolution. Only DebugCameraController's
spectator moved. Normal initial startup verified one explorer, one independent aircraft
and boarding ramp state0. This is startup/render evidence, not normal-control arrival.

| Packaged view,600 frames each | Median GPU | GPU p95 | Change from reflections-1 |
|---|---:|---:|---:|
| whole island | 10.2180 ms | 10.5544 ms | -0.1265 ms |
| lagoon overhead | 11.3490 ms | 11.3960 ms | +0.0645 ms |
| offshore approach | 8.1357 ms | 8.1981 ms | +0.0256 ms |
| arch passage | 10.1642 ms | 10.2421 ms | -0.0701 ms |
| inner wall | 8.0158 ms | 8.1080 ms | -0.0031 ms |
| camp arrival | 7.2192 ms | 7.2960 ms | -0.0522 ms |
| beach to water | 11.4124 ms | 11.9910 ms | -0.0257 ms |
| canopy detail | 11.1780 ms | 11.2978 ms | -0.0041 ms |

Monoscopic D3D11/SM5 on RTX3070. Separate-run differences are not a statistical speedup,
equivalence, native90Hz or stereo acceptance. Editor and packaged timings use different
workloads and must not be compared as a speedup. Full source/cook/IoStore/stage/archive
verification passed after runtime review. Package receipt SHA256:`5d0ba2a34565781e8247eb14be55c77f949b69536081d5cf8e324c04e0e4286f`.

Current native map SHA256:`349adbd489f377358d7f6e8b499e6d2ec996080ceb68f69cb67d53f54cfc6677`.
BuiltData remains`148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589`.
[Manifest](saved-manifest.json), [packaged metrics](packaged-metrics.json),
[cook dependencies](island-cook-verification.json), [archive recheck](package-reverified.json),
[startup](packaged-startup-contract.json), [preservation](preservation.json),
[launcher selection](launcher-selection.json) and [raw native evidence](native-build-runtime-evidence.zip)
retain the checks. evidence-manifest.json verifies every retained ZIP entry and copied file.
261 protected files and all seven unrelated edits remain byte-exact. Only two authorized
local launcher package paths changed. Build-generated log edits were restored from the
inspected pre-build copies. No engine/game/Blender owner or MCP listener remains.

The editor's existing CustomDepthWorldUnits debug shader produced a D3D11 fallback warning;
new water-parent compile errors were empty and the independent package checks passed.
Do not claim the editor log or every engine shader was error-free. The raw fresh-reopen
receipt inherited SAVE's pid/mode, but records the actual fresh_pid; the clarified manifest
and corrected helper distinguish save and fresh-session metadata.

Remaining work: WP-01 flat distant water/arch reflection and sea-to-lagoon transition;
WP-02 the steep faceted shoreline lip and natural wet-shore/underwater detail;
WP-03 canopy leaf-card appearance and measured basepass/shadow cost; INT-03 close barrel
facets. Review the complete normal flight/offshore landing/arch taxi/jetty arrival and
obtain user visual feedback. This working revision does not complete the AAA goal.
