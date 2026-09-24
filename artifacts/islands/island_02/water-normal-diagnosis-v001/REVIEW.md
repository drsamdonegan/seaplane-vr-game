# AAA158: finer shared water normals break up the sun highlight

WaterFacet01 improves the rejected WaterSun01 highlight in native stills and a
short sampled moving view. It is saved UNASSIGNED, provisionally selected for
wider visual/performance qualification. Current production remains ReflectionFilter01;
neither sun candidate has been promoted or packaged. Full NI-AAA remains ACTIVE.

## Diagnosis and single candidate

Fresh read-only editor24780 verified the canonical625world and current graph76563a07.
Both current and rejected materials use tangent-to-world normal conversion. WaveA/B/C
resolve to the1024linear normal-map texture with zero LOD bias. This verifies asset
settings, not draw-time mip residency. The actual normal chain strongly attenuates
fine texture slopes: about0.547..1.5624percent retention under full shelter, no foam,
resolved horizon detail and inactive z clamps. Positive WaveStrength multiplies XYZ
together before normalization and cancels; turning up its current1.25 cannot help.
The shortest existing29cm wave has a nominal final slope coefficient0.003024, about
0.173degrees, versus a1.195degree GGX distribution halfwidth at roughness.18.
See normal-scale-analysis.json for equations, conditions and limitations. These are
analytical coefficients, not per-pixel GPU normal or derivative measurements.

Editor18636 created one copy of rejected WaterSun01. Only Custom14 changes: three
independently footprint-filtered9/14/21cm wave groups, slopes.032/.0256/.0192, weighted
by lagoon shelter and existing depth/foam fades. They feed the actual surface normal,
local environment reflection and direct sun together. Existing six wave groups,
sun response/filtering, roughness, reflection filtering, depth/opacity and all11
texture bindings stay exact relative to WaterSun01. Compile0errors,5509pixel/
190vertex/16samplers; production parent5085pixel. These counts are not GPU timings.
Candidate signature5c702734; two assets under WaterFacet_V1Trial saved explicitly.

## Actual visual evidence and capture corrections

Four candidate1280x900 views were opened (sun patch, sun facing, off-axis, float).
The old high-resolution screenshot path produced one missing parent control and
one visibly unsettled control after a map reload. Both requests/results are retained;
they are invalid comparisons and must not support selection. The new capture path
sets a pose separately and retains three native warmup frames before its final,
checking actual CaptureViewport camera metadata rather than the requested pose alone.

Two fresh comparison attempts (14112/19148) were refused before POSE execution by
the run-ID guard: uppercase then underscore. Both closed normally without scene
mutations. Scripts/failure receipts remain. Actual router regex was inspected and
all generated IDs validated before the successful21536 run. It produced six fresh
2038x788 finals: production/WaterSun01/WaterFacet01 at sun_patch and float_water.
All six were opened. Candidate graph/package hashes, all11texture fields and every
recorded instance parameter were freshly checked before selection. Camera location
was checked within.02cm for every retained warmup/final frame. Native metadata also
records rotation and90degree FOV; comparisons differ in animated water/light phase.

The original lacks a direct glint, WaterSun01 shows smooth glare, and WaterFacet01
breaks that glare into clearly visible ripples. The float view retains broad reflection
and cliff light, with finer surface detail. Fine crossed-wave structure is still a
review concern, especially for aliasing/regularity at other distances; not final art
approval. No claim that the reference's complete visual character has been achieved.

The12second0.8m native glide retained51actual2038x788 samples; all poses span0..1
monotonically with0cm measured cross-track error. Largest capture-request gap.430s;
native run including warmup/hold lasted18.50s and restored settings/camera/world.
Original frames000/025 and an11sample contact sheet were opened. Ripples and cliff
light vary across samples without a gross blank/popping transition in those views.
This is sampled motion, not continuous-frame-rate, stereo or performance acceptance.
The14.32second GIF uses all51images, one shared palette and request-interval proxy
timing, no invented frames. MCP client teardown printed a termination warning after
successful records/exit0; this is retained, not misreported as a native capture failure.

## Preservation and next action

All five owned editors closed normally and native canonical625world checks passed.
Current map4de01fee/BuiltData148e438f,24production packages,19unrelated files,
31external files,2launchers and all51current archive payload files remain exact.
Raw evidence is archived with every member rehashed. Current playable remains
new-island-reflection-filter-1, package9e60f0fd. No recook or control/geometry changes.

NEXT qualify this exact saved WaterFacet01, not another shader variant: use settled
native captures for jetty/arch/aerial/home and sunlight-to-shadow transitions, then
bounded paired GPU measurements against production at relevant lagoon/arch/aerial
poses. Inspect regularity/aliasing and retain every row; no native90Hz claim from
mono editor data. Fresh saved graph/texture/parameter verification is already21536.
Only if these checks pass proceed to reversible production save/reopen, cook/package
and runtime verification. Otherwise reject with evidence; do not silently promote.
Keep prior foam/bedrock/fairing/scatter caps closed. User visual approval, played
arrival/taxi/berth/escape and stereo performance remain open.
