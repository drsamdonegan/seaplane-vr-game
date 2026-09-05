# Live cockpit instruments — partial checkpoint, 6 September 2026

**Later checkpoint:** the missing lower needles are resolved by the local culling-bounds
correction documented in [instrument culling](../2026-09-06-instrument-culling/README.md).
The failures and original source below remain the record of this earlier checkpoint.

The production aircraft now has a six-dial panel, five telemetry-driven needle components
and an invalid-data placard. The C++ build, six focused Journey tests, saved assets, fresh
editor reload and moored runtime data checks pass. **The visual result fails:** only the
airspeed and altitude needles appear in the native simulated cockpit captures. Vertical
speed, heading and sideslip components have the expected transforms and enabled visibility,
but their needles are absent from those images. This work is not packaged or accepted as a
finished cockpit. The overall Unreal/PSVR2 game goal remains active.

## Saved change and evidence

| Item | Result |
|---|---|
| Blender MCP author1 | Separate source saved/reopened; all78 non-Panel objects retain their fingerprints. Six faces, five needle meshes, DATA INOP placard. |
| Source | `artifacts/aircraft/instruments-v1/cycle-1/S21_Instruments.blend`, SHA906c7d4bfc194e4dcabcea5172ee677a60bf820b8ac786962496806a4d0dbba0. |
| Export1/import1 | Import refused UV-count expectation before saving. Imported Panel also reported nearly-zero tangents. Unsaved candidate discarded on editor shutdown. |
| Export2/import2 | Seven meshes/34124 triangles saved in `/Game/SeaplaneVR/Aircraft/Instruments_V1`, authored metric face UVs, no collision, existing cockpit PBR roles. Manifest8533ab600d1311291a5f021ebaaacdfc91417d38bfe959c9ced28281c3b733af. Panel/placard tangent warnings remain. |
| Runtime source | Opt-in `USeaplaneInstrumentComponent`, independent of the existing surface/propeller presenter. Five readings from validated completed physics; no input or solver writes. |
| Build1/test1 | Editor build PASS426.71s. Journey5PASS/1FAIL: three new geometric assertions exposed an axis made slightly non-unit by float PI. |
| Build2/test2 | Double-precision axis; editor PASS10.59s; all6 Journey tests PASS,0warnings. Same strict angular checks plus a quaternion-normalisation assertion. |
| Production preflight/apply1 | PASS in editor23132. Only Panel mesh/material inheritance and seven new components differ in the full observed world. No Blueprint, anchor, collision, control or other actor edits. |
| Saved map | `L_IslandJourney_V1`:466e7f6d →1124ae75d9b434a0dd13b3cbde94f808f663b3114a71d5e240ce1443c15d2212. |
| Fresh editor28944 | All seven asset hashes identical; full fresh world observation equals the post-apply observation. Saved attachment audit PASS. |
| Actual PIE/SIE | Presenter ready, data valid, no initial error. Three moored snapshots match completed telemetry and all five quaternion/visibility readbacks. |
| Native pixels | FAIL: lower three needles absent, including in the closer diagnostic view. Labels are small at the nominal eye view; material/typography quality and actual stereo legibility remain open. |

The active pipeline is in `scripts/game/instruments/`. The first export script is retained
beside the candidate; the failed first importer is retained with its failure receipt.
`manifest.json` lists147 immutable raw/source payloads (73,255,333bytes). Current Blender
source/exports and Unreal assets are also tracked at their active pipeline paths.

## Runtime contract and practical limits

The current channels are still-air speed in knots, CG altitude in feet above world sea zero,
climb in ft/min from contact-solved vertical velocity, world heading (+X north/+Y east), and
body-velocity sideslip. The existing model does not yet supply wind-relative instrument
states, a pitot/static system, magnetic variation or an acceleration-ball model. RPM is
visibly **INOP** because the engine has no solver-owned shaft RPM. No fuel needle is invented.

Instrument updates require the completed generation/epoch/sequence/fence/time and finite
values. Controls may be disarmed. Duplicate sleeping samples hold; an awake producer stale
for more than0.5s becomes invalid. Invalid data hides needles and shows the DATA placard.
The old decorative propeller RPM proxy is never used as an instrument reading.

Moored readings were0kt,0.382775607ft,0ft/min,90degrees heading and0degrees beta. This is a
real native startup observation, not an in-flight range test or a PSVR2 claim. The unit tests
also cover100kt/1000ft/1000ft/min examples, scale clamping, north wrap, stale data, sleep,
epoch changes, missing completion fence, faults and nonfinite inputs.

## Native visual diagnosis retained

![Native simulated cockpit](raw/gates/p2-instruments/cockpit-live.png)

The screenshot is Unreal SIE at the nominal saved seat eye, with a16-degree downward look,
90-degree FOV and editor Game View. It is not an actual headset capture or a boarded-player
test. `cockpit-close.png` moves the camera forward only for inspection; the lower needles
remain absent there. The static editor image correctly shows DATA INOP and no needles.

Readbacks show the heading/airspeed components have empty material overrides, visible=true,
hidden-in-game=false, render-in-main-pass=true, owner-visibility restrictions=false, zero
distance culling, unit scale and the expected mesh references. All needle local bounds match
the exported data. Host source analysis found no zero-area or zero-UV-determinant triangles
in the Panel, placard or sampled needle. A source-only projection places the needles0.3cm
in front of the dial faces. Native exact corner/tangent correspondence remains unverified;
none of these observations explains away the failed images.

One temporary PIE null control changed Panel RenderInMainPass. Native ObjectTools property
editing reconstructed the component and the presenter reported `instrument panel owner/parent
missing`, then revealed DATA INOP. The resulting black depth silhouette is **not** a valid
occlusion isolation. StopPIE discarded the diagnostic; the editor ended clean with map1124
unchanged. Do not use reflected PostEdit property edits as if they were pure runtime setters.

## Next action and unchanged acceptance status

Continue the lower-needle render diagnosis before creating a package. Use a narrowly scoped
native runtime probe or mesh readback; preserve the current component transforms/scene
baseline and both failed visual captures. Inspect actual world/render transforms and depth
occlusion, and resolve the remaining tangent warnings. Increase instrument lettering only
against seated/VR legibility evidence. Full moving-range and actual Sense/PSVR2 tests remain
required. The three-cycle caps remain in the runbook: author1, export2/import2, C++ correction2,
and production placement1 are the current candidate iterations; multiple diagnostic views
do not constitute new saved candidates or permit a fourth previously parked startup run.

`p2-water-fog-1` remains the most recent packaged build; it predates these instruments. The
earlier startup campaign remains parked3/3 on foreground readiness. Complete lagoon flight,
return/exit, actual PSVR2 session/Sense input, AAA visual acceptance and90Hz performance are
still unproved. There is no new package, complete cockpit claim or completed goal here.
