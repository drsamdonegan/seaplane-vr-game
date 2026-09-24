# Conditioned cliff cage — Unreal comparison

The repair carries the intended geometry and shading into Unreal, but the broad triangular pattern is still unsuitable for the reference cliffs. This is a verified construction foundation, not a retained game revision. The approved canopy of 822 plants remains fully replaced and unchanged.

| Canonical cliff | Conditioned cage trial |
|---|---|
| ![Before lit detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-conditioned-cage-native/before-lit-detail.png) | ![After lit detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-conditioned-cage-native/after-lit-detail.png) |
| ![Before plain detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-conditioned-cage-native/before-plain-detail.png) | ![After plain detail](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-conditioned-cage-native/after-plain-detail.png) |
| ![Before whole lagoon](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-conditioned-cage-native/before-lit-wide.png) | ![After whole lagoon](C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-16-conditioned-cage-native/after-lit-wide.png) |

All nine archived Unreal stills were actually viewed. Eight form matched lit/plain detail/whole-lagoon pairs; one additional lit close view inspects the shared join. Plain BasicShapeMaterial is bright and has no production shoreline masking, limiting fine tonal/water interpretation. No obvious open join appears in the close image, but no all-angle or motion acceptance is claimed.

## What this establishes

- Cage 4 collapses 27 eligible inserted edges under 0.5 mm, removing 54 triangles without moving existing vertices or changing its two UV seam sets. Six protected tiny exterior faces remain; no zero-area faces.
- Cage 5 fixes actual flat normals while preserving unedited normals/sharp flags, then saves/reopens exactly. Source SHA256:`5c2c4dd518b4420b04c19b322a5de4ad671a8b72553c7b6403d3bb9b55e6dba1`.
- The source contains 165,696 triangles, 7,485 opposite shared-cap faces and 243 paired edges. External caps, original Z coordinates, geometry below 3 m, 822 plants, 840 poses and 838 other objects are exact; root support passes. The finite crossing screen is not a global intersection theorem.
- Unreal geometry and full triangle-position fingerprints are exact. All 184,776 selected corner normals match the exported source within 0.355 degrees. All 48 contact rays pass (maximum 0.001813664 cm); seven route sweeps, static jetty checks, 529 home actors and 1,697 protected packages pass. Editor water_valid=false is not dynamic water acceptance.
- The visual flaw is authored: all 38 actually used control-cell pairs have a noncoplanar diagonal above 1 degree (median 14.995 degrees). Large triangular facets and the unfinished top/low/external margins are visible at play distances. Repeating/importing the same layout cannot solve this.
- No motion or GPU-cost campaign was run because the stills already reject final art quality. No C++ or Blueprint changed. The existing Engine CustomDepthWorldUnits/FDebugViewModePS D3D11 SM5 X8000 compilation failure recurred; the log is retained, not described as a successful compile.

## Canonical state and next work

Both temporary material previews and the trial world were restored exactly. All six fresh packages were archived with hashes outside Content, checked for external references and removed via Unreal MCP. All 2,778 pre-existing packages remain exact. Blender 23324 and Unreal 17460 closed cleanly; the close HTTP ReadError is resolved by the native clean-close receipt, LogExit and empty owner/listener inventory. Seven unrelated tracked files and both public selectors are byte-exact.

The current V35/c26 review build still passes complete source/cooked/staged/archive verification. Its separate foreground-startup readiness question remains unanswered; this turn did not retry boot or change public selection. The full AAA goal, played arrival and final review remain open.

Next: author connected polygonal geological faces, with coplanar internal triangulation and creases only at intended large fractures and layer boundaries. Replace independent control-vertex jitter before adding secondary detail. Inspect a cheap source clay proof before the full refinement/import cycle, then develop unequal connected bedding, broken edges and weathering. Preserve the corrected monotone chart, exact crease cuts, local conditioning, normal import checks, plants, low shore, arch/jetty and canonical rollback. Do not return to rejected additive shelf masks.
