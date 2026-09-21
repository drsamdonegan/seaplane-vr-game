# Camp geometry integration and delivery

Previous goal turn: PROGRESS. AAA89 saved a versioned Tent02/Bedroll04 study with
source/native geometry and UV evidence, corrected bedroll winding and focused contact
checks. This turn verifies that study in a fresh editor, reviews movement, measures
the mesh substitutions and integrates exactly two bindings into production.

Source remains camp-geometry-v002/DriftwoodCove_CampGeometry04.blend, SHA9911413e.
Tent02 has27068tri, Bedroll04 has10496tri. Native packages/source are unchanged from
AAA89. Study remains c30c9114; production now7dcc5ee2, BuiltData148e438f unchanged.
622actors, retained Cloth02 and crate bindings, accepted cliffs/water/trees,15coastal
rocks and18.5m/82board jetty. JourneyBeforeCampGeometry.umap.rollback pins7cb9e738.

Unreal440 opened the exact saved study after inspecting production and pinning all13
trial package hashes. OPEN initially hit a production-only map guard after loading
the study. It was corrected to check the expected study path temporarily and restore
the canonical setting. No restart or duplicate import occurred. Subsequent full-world
comparison and captures passed. Exact study and original bindings were alternated
only for timing; no material graph, C++, Blueprint, physics or input edit.

Fresh native cloth view inspected. Approach42frames and terrain-following orbit43
frames cover their complete paths; three actual images per path inspected. First
linear orbit27frames cut through the tent; second curved orbit42frames dipped below
sloping terrain. Both camera trials are rejected and retained. Final orbit uses65
height samples on the real terrain, keeping the planned camera160cm above those
samples. It rises over the beach and is a diagnostic camera, not a walked player.
The final orbit's sample seconds field accidentally stored an interpolation fraction;
frame number, position, path fraction, total elapsed time and host capture timestamps
remain valid. The variable name is corrected for future runs. Do not infer timing
from that defective field. CLI sessions returned a202termination warning after their
completed receipts; engine callbacks restored scene/settings and the same owner was
verified/reused. Raw failures are retained, not rewritten as passes.

Same-camera ABAB timing captures600frames per phase. Original/candidate/original/
candidate GPU medians8.1146/8.06965/8.1439/8.10645ms. The negative paired differences
are noise, not proof of acceleration; there is no measurable increase in this test.
First original phase contains2051.9297ms FrameTime hitch. All raw CSVs are retained.
CSV lacks per-frame camera fields; phase-start poses match and no camera move was
scheduled. This is editor mono evidence, not native90Hz/stereo/PSVR2 acceptance.

Promotion checked45paired entry/lagoon/jetty collision rays, six peg terrain samples
and two prop collision hits, then saved/reloaded and compared the full world. Fresh
Unreal11128 reopened the exact new production map and inspected cloth detail. Both
editor owners closed before packaging. Contact checks retain AAA89 triangulation
differences; they are not identical-topology or full aircraft-sweep claims.

The first package wrapper was mistakenly invoked in Windows PowerShell5.1, which
lacks IsPathFullyQualified. It failed before source snapshot or build launch. Its
empty evidence junction/reason are preserved under the shell-preflight suffix. The
actual build uses bundled PowerShell7 and a separate physical evidence directory,
under the standard logical run build-new-island-camp-geometry-1. Inspect the process
receipt and actual process for live ownership, never restart based on the wrapper's
initial FAIL placeholder while exit_code is null and its owner is alive.

Packaged camera plans use the same camp detail views plus jetty context and two180
pose paths sampled from the verified editor positions. Runtime native CSV verifies
actual camera positions/directions. These are diagnostic camera reviews; player,
aircraft and normal controls stay unchanged. Package, startup, metrics, raw moving
frames and selector results are separate receipts. Do not claim them until present.

Packaged static review completed with three actual images inspected and 600 verified
camera frames per view. Packaged approach/orbit each recorded 1200 frames with 150
distinct verified poses; position error stayed below 0.016 cm. Six image samples
were inspected. The elevated orbit is a terrain-clearing diagnostic, and its middle
image retains the CSV profiler overlay. Moving FrameTime maxima of 310.813 ms and
219.094 ms remain in the raw evidence; command/capture overhead is included. These
checks do not establish smooth player movement, stereo performance or final quality.

The tent and blanket still need more convincing cloth finish. This integration fixes
an existing open-sided bedroll and improves folds, not final AAA acceptance. Full
canopy/beach/water/lighting, played arrival/taxi/escape and final reference/stereo/
performance scope remains. NI-V56-BED-01 is open; do not repeat prior failed broad
slope or water/material trials without new evidence. After this delivery, return to
fresh canopy/aerial/waterline comparisons and the largest visible environment gaps.
