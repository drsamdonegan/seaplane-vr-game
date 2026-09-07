# EF10 — detailed pine pilot, 2026-09-07

Status: **PARKED, 3/3 visual cycles; accepted EF9 canopy restored and verified.**
This pilot targets one existing canopy group (1,241 instances). It is not kept
in the production scene. Fourteen candidate assets and the corrected Blender
source remain available for diagnosis. The complete PSVR2 journey remains open.

The licensed Poly Haven Pine Tree 01 variant B supplies the trunk, branches,
needles and source UVs. Blender MCP reduces its 267,343 triangles to four LODs:
25,838 / 13,888 / 3,558 / 652. The broad, shorter prototype retains existing
instance poses and fits inside the previous prototype's all-LOD bounds.

Cycle 1 imports and assigns the pilot through serial Unreal MCP. Matching
Game View renders expose pale white foliage. Native texture sources, shader
connections, material roles and source UVs are inspected. A bounds readback
initially reports only LOD0; explicit extensions include the full LOD union.
The four native LOD triangle counts match Blender. The pilot assignment only
changes mesh/material bindings; every other observed runtime field is fixed.
A regenerated editor-only billboard name is normalized only after comparing
every field and confirming that it cannot render in the game.

Cycle 2 changes only the foliage shading model to Default Lit as a diagnostic.
The pale defect remains. The original Two Sided Foliage shader and the accepted
canopy are then restored, explicitly saved, and editor 33644 closes cleanly.

Blender's source-mask check identifies the cause: rectangular card envelopes
include opaque atlas pixels outside the original cut-out UV triangles. All
6,665 envelopes contain some extra coverage; certain footprints expose almost
88% additional opaque area. A concave-outline simplification probe retains
too much geometry and has 465 ambiguous area cases, so it is not authored.

The v4 derivative instead bakes 27 distinct UV footprints into a 4K atlas.
Alpha is the original texture multiplied by its original UV triangle union.
Gutters carry plausible colour to prevent white mip fringes. Geometry, LOD
counts and bounds are unchanged from v3. At bake resolution, no newly opaque
pixel lies outside the source triangle union. An independent host check reads
the exported PNGs and verifies 1,653,524 visible texels against original colour,
normal, roughness and alpha: maximum encoded difference is one byte. Blender
43636 reopens the saved v4 source and confirms four meshes and atlas bindings,
then closes. This source check is not native visual or stereo acceptance.

Cycle 3 reimports the corrected atlas/UVs in editor 20128. The broad white
foliage patches disappear in matching island views, but a closer view of an
existing pine exposes large pale branch triangles. No actors are moved or
hidden for these camera-only inspections. Native render-buffer section
triangle counts and UV ranges match the intended four material roles, so a
simple section swap is not demonstrated. The remaining cause is unresolved;
source material/geometry parity needs a later audit. The whole pine is rejected.

Five source authoring calls and all diagnostic failures are retained. These
are not five native visual cycles: exactly three change/render/review cycles
have run. The earlier procedural
pine pipeline remains independently PARKED at 3/3 and is not rerun.

Unreal MCP restores/saves the accepted canopy. Fresh editor 43352 verifies all
313 actor observations against the pinned EF9 world and reopens the unused
candidate assets with identical native facts. Only the regenerated editor-only
billboard identity and the Color allocation address are normalized; their
complete fields/RGBA remain equal. Five restored views are reviewed. All three
pine editors and both Blender sessions close. No pine C++ build or unchanged
gameplay suite is run.

There are 1,181 Content packages: 1,160 prior packages are byte-identical, the
map is reserialized after restoration, 14 unassigned pine assets are new, and
six SoundWaves belong to the separately authorized audio task. The audio task
used an explicit serial editor handoff and its files are preserved. Six earlier
unrelated tracked changes are also byte-identical. See `verification.json`,
package manifests, `restored/`, `rejected/` and the complete `raw.zip` archive.

The stale PowerShell LASTEXITCODE refusal after a successful APPLY, one early
connection refusal during fresh-editor startup, and the first host comparison
failure on the Color address are retained. No successful mutation is repeated
because of those host errors.

The profile and MCP mutation guard now enforce PARKED status. No fourth pilot
mutation is allowed in this pass. Next is independent shore boulder/low-scrub
finishing. Full forest detail, AAA approval, current packaging, PSVR2/Sense,
the complete journey and native 90 Hz remain open.
