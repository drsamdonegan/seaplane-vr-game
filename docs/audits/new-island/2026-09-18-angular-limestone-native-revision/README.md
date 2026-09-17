# Angular limestone: saved Unreal art revision70

Source70 and a separate Unreal art map are saved and reopened. The inner walls have
clearer horizontal bedding, and the imported terrain is 1,625,076 triangles rather than
the preceding continuous study67's 9,028,204. The revision is retained for further art
work. It is not final AAA acceptance or a replacement of the public playable package.
All822 improved plants remain. Their replacement is complete:589 replaced +233 retained.

The working map is
`/Game/SeaplaneVR/Islands/Island02/CliffContinuous_V69Trial/L_Island02Art70`.
Map SHA256: `fba19a3e2b012f94d080521977f322de4d4ebd06be746e385e1df88ef14a80a0`.
The existing V35/C26 production map remains byte-identical. We deliberately retain the
new map and five imported packages, so the next iteration can open this exact native
scene without rebuilding or importing the same study. The legacy Continuous69 asset and
tool aliases identify source70 through its manifest/hash; they are not evidence of an
older source being imported.

## Actual visual review

Four fresh canonical views, nine candidate views and one reopened-map aerial were
actually viewed in Unreal D3D11/SM5 at1280x900. The four matching before/after cameras,
materials and lighting are unchanged. Two saved/reopened source70 Blender clays were
also viewed. The reference target remains the later compact-island/arch images,
particularly photo6 for limestone bedding and photo5 for the entrance.

| View | Observed result |
|---|---|
| [Right before](before-right.png) / [after](after-right.png) | Bedding reads more clearly. Close projecting edges are visibly serrated/coarse; broad smooth patches remain. |
| [Lagoon before](before-wide.png) / [after](after-wide.png) | More coherent layered bowl, but long parallel ledges still look too repetitive. |
| [Entrance before](before-entrance.png) / [after](after-entrance.png) | Real arch and enclosed water retained. Foreground arch transitions remain plain; water silhouettes and broad shadow remain. |
| [Aerial before](before-aerial.png) / [after](after-aerial.png) | Compact wooded ring and high point retained. Rim has broad bare patches and unresolved plant-base transitions. |
| [Context](after-context.png) / [foot](after-foot.png) | Clearer geological direction, insufficient secondary fractures and coarse ledge lips. Submerged wall stretches abruptly downward. |
| [Beach](after-beach.png) | Beach and barrel jetty still look pale, uniform and unfinished; there is no finished camp. |
| [Offshore](after-offshore.png) / [arch underside](after-soffit.png) | Usable rock roof is visible. Outside/underside massing still lacks the reference's broken buttresses and angular wear. |
| [Reopened map](saved-aerial.png) | Saved native scene renders with the retained terrain and improved canopy. |

Open defects: N70-V1 long repeated beds and coarse/serrated close edges; N70-V2 plain
upper/exterior/arch transitions; N70-V3 unresolved exposed root skirts; N70-V4 abrupt
submerged profiles and unfinished water/shore integration; N70-V5 unfinished beach,
jetty/camp, lighting and moving/performance review. None is closed by the geometry checks.

## Source normal correction

Saved69 failed export before producing FBX:113,142 corners exceeded the unchanged8.01deg
face-deviation limit, maximum9.226224deg. Its stored `custom_normal` was `INT16_2D`.
A controlled `FLOAT_VECTOR` corner-attribute trial reduced maximum error from intended
normals from1.244551deg to about1.2e-6deg. This diagnoses storage error in this mesh/build;
it is not a general claim about every compressed-normal mesh.

New saved/reopened source70 stores those explicit float corner normals. Its geometry,
UVs, material roles and all822 plant signatures are exact to69. Maximum face deviation is
8.000002693deg, zero corners exceed8.01deg, and float normals are exact after reopening.
The original failed export and control are preserved; the threshold was not relaxed.

Source: `artifacts/islands/island_02/cliff-cage-v070/DriftwoodCove_AngularStudy.blend`,
327,760,967bytes, SHA256 `40a57e8c81c0e40d7c5e0848d77ce57439497ea0a470bcd6b5246d4aa6e3329b`.
FBX:146,068,572bytes, SHA256 `10dbc512ac8d1bd8b29b9eb2769a225ee389988f5f81694b0e47aa2591aa3e84`.
The export receipt's legacy scope text says unchanged69; its actual source path, source
hash and executed corrected helper identify70. The receipt is preserved as executed.

## Native verification and limits

- All1,625,076 imported render triangles and4,875,228 corners match source positions and
  four material roles exactly. UVs match exactly after FBX V inversion. Maximum imported
  normal error is0.386295deg; all normals are valid. Existing material assets are reused.
- All822 native plant positions match the saved source with zero measured centimetre
  error;811 positions differ from the older canonical map. All other actors are exact.
-120 fixed source/native complex-collision queries pass:119 first hits and one clear
  segment. Maximum first-contact error0.000474241cm. Whole-mesh AABB pruning precedes
  independent source triangle intersections; an overhanging selected face is not assumed
  to be the first hit. Spatial/material distribution and nine explicit arch rays are
  included. This is sampled collision correspondence, not an all-triangle physics proof.
- All19 depth queries meet the unchanged6m requirement; seven landing, taxi, arch return
  and60m turning-envelope sweeps are clear. These are static native queries, not played
  arrival/berthing evidence. No C++ or Blueprints changed.
- Unreal collision/navigation export now reports1,625,076 triangles, equal to render
  count; it also warns that this is a large collision mesh. Equality of counts is not
  identity of all collision triangles or proof of good runtime cost.
- The Unreal build-memory estimate is2,489.2MB, compared with13.78GB for native67. This is
  an import/build estimate, not measured gameplay, VRAM, frame pacing or headset cost.
- Editor array inspection warned that Allow CPU Access is disabled for cooked procedural
  conversion. No such conversion is used by the game. A D3D11 DebugViewMode shader X8000
  warning also occurred during baseline captures; these renders completed. Do not claim
  every debug shader compiled successfully.

The233 previously diagnosed full-footprint root defects remain unqualified. Unchanged
five-probe tests or highest vertical hits do not establish complete trunk contact.
Tree565's earlier4.3m highest-hit difference was an overhead ledge; its local support
differed about2mm. Use actual footprint/local-surface/inside-volume evidence and views.

## Persistence and continuation

`cliff-cage-v070/study-manifest.json` pins the saved map and six retained packages.
`study-world.json.gz` pins the full reopened scene. Save As/reopen compares the complete
world graph after normalizing only the map/world name. A separate fresh OPEN call and
actual saved aerial also passed. Canonical world and package hashes are checked on return.
The owned two-line Continuous69 dispatcher branch is deliberately retained because the
study is now persistent; the earlier temporary-branch restoration plan is superseded.

Use serial official Unreal MCP after list_toolsets/describe_toolset, with a fresh run_id:

1. `ART_ROCK_PATCH_CONTINUOUS69_STUDY_OPEN` opens the saved70 map from the clean canonical map.
2. `ART_ROCK_PATCH_CONTINUOUS69_STUDY_VIEW_AERIAL`, `_VIEW_WIDE`, `_VIEW_RIGHT`,
   `_VIEW_ENTRANCE`, `_VIEW_BEACH` or `_VIEW_OFFSHORE` captures the exact retained scene.
3. `ART_ROCK_PATCH_CONTINUOUS69_STUDY_CLOSE` restores the canonical scene before editor close.

Read `study-runtime.py` before extending it: these review modes demand exact current
packages/world and intentionally reject later unversioned changes. Version new art work
from this baseline; do not repeat IMPORT/APPLY/SAVE_STUDY or ARCHIVE_REMOVE on this saved
revision. Later whole-scene motion/performance work must explicitly target the saved map.

Next: use this retained map for moving lagoon/arch review and cost measurements, then
continue water/shore and tree-base integration while refining the remaining rock defects.
Avoid another identical import/correspondence loop. Current public launchers still choose
`lagoon-ripples1-1`; no new playable package or user visual approval is claimed.

Raw official MCP requests/results, executed helpers, dump arrays, source-normal diagnosis,
native contact traces, saves and editor logs are in `raw.zip` with hashes in `manifest.json`.
Source47/native30 own this turn's controls. `source47/checkpoint-head-verified.json` owns
the final scoped Git/LFS and protected-file proof. NI-AAA remains active.
