# Beach light integration — AAA98

Continue NI-AAA from AAA97 checkpoint0d7fd15a. This stage began with actual
compact-reference6 and packaged shore comparison, followed by fresh native beach
detail, beach-to-water and shore views. Dry sand already has MineralBeach02 detail;
another gravel-brightness pass would not address the dominant observed distraction.
The new flowing cliff light extends strongly across rock behind the dry beach,
making that sheltered wall read as a uniform bright net. Address that integration
defect (NI-V98-LIGHT-01) while preserving the moving light beside water.

## Measured receiver distance

Serial official Unreal MCP owner5200 inspected all625actors and all five terrain
material slots before changes. Four batches of4096 complex native vertical traces
query only the accepted Island02_Continuous69_Diagnostic terrain. Each retained
record includes the exact ray, hit/face and location. Grid128x128 covers local
X[-120,120],Y[45,275]metres. Top-down rays run from150m to-60m.

make-field.py selects3659 submerged samples inside the inner-lagoon ellipse,
excluding open sea across the outer wall. It computes the Euclidean distance to
the nearest selected water sample for every grid point. T_LagoonWaterDistance01
encodes0..32m as linearR8, with Y increasing down the image. This is numeric shader
data, not generated artwork. Raw field hash3ae1d254; native texture hash5b1c18af.
The back-beach control near(-28,237)m is15.436m from a sampled water point.

The added emissive multiplier is exp(-max(separation-1.5,0)/(3+height*0.55)),
using metres. A smooth blend over localY185..210 limits the study to the back beach;
the overhanging arch and foreground lagoon walls keep the existing behaviour.
Near-water receivers retain the broad moving patterns. Light gradually weakens
across the dry beach, with wider reach higher on the rock. This is an artistic
horizontal-distance approximation, not a physical reflected-light solver. The
finite grid, top-down surface choice and hand-bounded inner-lagoon region are
limitations. Rebuild if the terrain or water elevation changes.

## Assets and review

/Game/SeaplaneVR/Islands/Island02/BeachLight_V1Trial contains three explicitly saved
assets: M_BeachLight01, MI_BeachLight01 and T_LagoonWaterDistance01. Parent8c9a9810,
instance5fb76155, graph4688decc. Compilation reports no errors. All previous rock
and reflected-caustic nodes, parameters/settings and non-emissive outputs compare
exactly; only three appended nodes and the emissive output connection are new.
The original flowing14second atlas, drift, detail and receiver fades remain.
Shader statistics change2295->2310pixel instructions,354vertex unchanged,
12->13samplers. No geometry, source mesh, beach material, water or light change.

Actual matched detail and shore images show the excessive dry-wall light softened,
with lower wet-side rock still illuminated. Matched beach-to-water views preserve
the arch and lagoon-side moving light. A43frame native moving-camera capture was
completed/restored; samples000/021/042 were actually inspected. They show consistent
receiver placement and changing light near the water. Sparse samples do not prove
full temporal stability, gameplay or headset quality. The client printed teardown
202 after the completed/restored receipt; do not rerun the successful capture.

Four600frame same-camera editor phases alternate original/candidate. GPU medians
9.30205/9.26085/9.24615/9.25900ms; paired deltas-0.04120/+0.01285ms. No consistent
increase was observed in that narrow view. Raw hitches remain; this is not a90Hz
headset pass. Geometry,625actor observations and saved production map stay exact.

## Continuation

Fresh owner24444 reopened the exact625actor production world, verified the three
saved package hashes and native graph, and compiled before capturing the retained
shore view. The actual image reproduces the intended fade. Original slot0 restored,
full world reloaded/compared and editor closed. Both owners and listeners released.
Preservation verifies569pins,31external files,19unrelated files and all earlier
AAA85..97checkpoint content exactly. No production asset was overwritten.

The full AAA goal remains active. Retain this version for integration following
the successful fresh saved-asset review. The production map remains f123ba8a; both launchers still
select new-island-lagoon-sunlight-1. There is no new playable delivery in this study.
Next integrate the retained material at terrain slot0 with rollback, save/reopen,
fresh native and packaged shore/lagoon/home/moving review, full source/cook/archive
checks and preservation before updating launchers. Do not rerun SAMPLE/PREPARE.
Then continue the wider beach/shallows/canopy composition and played arrival work.

Reproduction: fresh owner via launch-owned.ps1, serial NewIslandTools.operate prefix
ART_ROCK_PATCH_BEACH_SURFACE1_, OPEN/VERIFY_ASSETS/SELECT_CANDIDATE/VIEW_SHORE,
SELECT_ORIGINAL/CLOSE. Each operation verifies the declared whole-world difference.
No promotion operation exists yet. Read RESUME.md and the audit for final owner,
fresh-reopen and preservation evidence. Preserve the accepted cliff geometry.
