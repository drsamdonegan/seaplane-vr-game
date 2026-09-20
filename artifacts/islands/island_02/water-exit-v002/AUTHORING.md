# AAA60 — local water optics prototypes

**AAA60 local-water prototype checkpoint — PROGRESS; NI-AAA active.**
Parent1f86a9e9b86450765e3790d770f6e12d0cf3865a. Previous goal turn PROGRESS: restored
the diagnostic preview and verified the delivered half-length jetty; no new jetty edit.
Source0 / diagnostic controls14 / art candidates6. Latest AtlasOptics06 is saved but
UNASSIGNED, not approved for delivery. Read water-exit-v002/AUTHORING.md and
[review](../audits/new-island/2026-09-21-water-optics/README.md).
Depth/opacity/emission probes expose the same outline as the hidden-water scene.
Consistent local bathymetric depth plus complete long-path extinction removes the
straight-sided exit panel in inspected prototype views. Neither change alone suffices.
05 limits correction to lagoon/passage and preserves exterior shore detail;06 lowers
excess body scattering. However, the lagoon still loses depth/clarity compared with
the original, and motion shows an abrupt mouth transition. Do not ship this tradeoff.
NI-V60-TRANSITION-01: retained atlas centre samples jump from11.60m at localY60m to
45m atY55m;45m is the uncovered fallback (coverage false atY50/55, true atY60/65),
NOT a new measurement of actual native geometry. Inspect source/native bed next.
NI-V60-CLARITY-01: recover the original bowl depth/shading while fixing the exit panel.
40trial packages compiled/saved; fresh editor18088 verified every graph and parent.
Owners20244/24268/18088 restored and closed.593actor records,310protected files,
31external files and2selectors exact. Production map58157ad9… andBuiltData148e438f…
unchanged; AAA58 playable package still selected, including AAA54 rickety jetty.
78static captures /202moving frames retained;52images actually inspected;
786raw records archived. Moving samples are editor cameras, not played trips.
No new performance, package, headset or user visual acceptance.
Scoped proof: gates/mcp/aaa60-water-optics-checkpoint/checkpoint-head-verified.json.

**Next:** Inspect the actual source/native seabed across the outer arch mouth near
island-localY55–60m and compare with atlas coverage. If the floor truly ends there,
author a versioned natural submerged apron/grade through official Blender MCP, retaining
accepted cliffs and sufficient taxi depth, then import/verify geometry and regenerate
the bounded optical atlas from it. If geometry exists but coverage is wrong, repair
the atlas derivation instead. Use the original water and AtlasOptics06 as comparisons;
do not repeat the20controls or promote06's flatter opaque lagoon. Resolve exit/mouth
continuity with clear near water, moving exit/approach and matched home/shore/aerial views,
then save/reopen, measure and package the best coherent result. Continue canopy and
seabed detail plus the full integrated/played/user review; NI-AAA remains ACTIVE.

## Reproducible state
Latest material: /Game/SeaplaneVR/Islands/Island02/WaterExit_V2Trial/MI_Exit_AtlasOptics06.
Graph signature5401a2fb4adb195685962b05f5b7a0eca72249218586267ba6d0114a7be64719.
Parent M_Exit_AtlasOptics06. It is unassigned. Production remains Exterior04Live.
Source directory and native trial packages are D-backed junctions. Do not rerun setup.py.
All20graphs/parents/properties were verified in a fresh editor; no map was saved.
Shader edits came through official serial MCP; no C++/Blueprint changes.

## Diagnosis and revision history
FlatUnlit/FlatOpaque remove the outline; seven other early controls retain it. Raw depth,
column depth, opacity and emission probes share the hard boundary. Hidden water reveals
the underlying scene transition. It is not solely the reflection cube or refraction pass.
FlatOpaque first failed to compile because connected scene-depth inputs are illegal in
an opaque shader. RECOVER_FlatOpaque recorded the failed graph, cleared only the declared
output inputs, then compiled and saved. No failed attempt or control was discarded.

AtlasOptics01 feeds the existing measured bathymetry and local UV into Custom3, making
local vertical depth/path consistent across downstream nodes. It still shows transmitted
background edges. AtlasOpaque combines that with opacity1 and removes the sharp panel.
02 fades opacity fully over18–42m underwater path; a lower residual panel remains.
03 shortens extinction to8–18m but over-applies it to the exterior coast.
04 preserves scene-based shallow contact through a20–150cm blend, and suppresses long-path
extinction at shallow depths150–350cm. Exterior contact remains too thin.
05 restricts new optics to a soft interior ellipse plus arch corridor, retaining broad
exterior shoreline appearance.06 reduces volume scattering .85→.50 where new extinction
is complete. No new texture, reflection-cube or geometry edit. See native-pilot.py for
exact equations and graph proof. The prototype still flattens lagoon depth/readability.

Controls metadata now correctly declares FlatOpaque input removal and the four probe
E-input replacements. Original code/settings, graph outputs and textures are checked
against the saved parent, with only explicit per-revision exceptions.

## Evidence and next investigation
Raw archive and52actually viewed images are in the linked audit; full manifests distinguish
all78captures from actual inspection. Three moving captures:05exit71frames,06exit71,
06approach60. Only listed samples were inspected; no played/VR/performance claim.
The original and06aerial comparison establishes the depth/clarity regression; do not call
the latest material an accepted fix merely because the rectangle disappears.

Read-only atlas-centre-profile.json samples ShorelineForm01/depth-atlas.npz. Local centre
Y55m has45m fallback, Y60m11.603m depth. Coverage inspection found false at50/55 and true
at60/65. This narrows the next action but does not prove native bathymetry or license
invented shallow geometry. Measure actual source/native bed, then repair the missing
underwater transition or coverage as warranted. Do not reimport the full master with
old canopy proxies. Preserve accepted cliffs, jetty and vegetation derivative assets.

All three editor owners are closed; preservation.json verifies310pins,31external files,
2selectors,40saved trial packages and unchanged production map/BuiltData. Baseline parent
1f86a9e9b86450765e3790d770f6e12d0cf3865a. The next owner needs a new explicit launch receipt
and clean INSPECT. Do not replay PREPARE against existing named packages.
