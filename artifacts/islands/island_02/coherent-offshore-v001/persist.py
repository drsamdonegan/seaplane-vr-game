"""Persist the verified candidate and full remaining NI-AAA objective."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coherent-offshore'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'preservation.json')['result']=='COHERENT_OFFSHORE_PRESERVATION_PASS'
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'asset-verification-expanded-6248.json')['packages']==read(H/'asset-hashes-expanded.json')
state='''**AAA82 — offshore rectangle corrected in retained native trial; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: packaged regression detected and exact AAA75 restored.
Native same-camera ColumnShelf03 versus CoherentShallows18 reproduces the rectangle.
AlignedEmission19 changes only emission's radial mask to match the other atlas masks;
rectangle remains, so emission alignment alone is insufficient. Do not deliver19.
CoastalEnvelope20 changes all four depth/colour/opacity/emission blends to one shared
mask: bathymetric depth6.5-11m fade-in,18-32m fade-out to original offshore treatment,
plus0.12UV atlas-edge fade. No new inputs or settings, geometry or physical height.
Two derived materials plus two instances explicitly compiled/saved with no errors.

20 removes the broad offshore rectangle in opposing wide native views and five
sampled orbital images while preserving turquoise beach/jetty water and a softer
arch waterline. Home view retains expected water. Fresh editor6248 verifies all28
retained trial package graphs/parents/bytes, including four new packages; settled
fresh orbital repeat and overhead confirm the correction and visible lagoon bed.
Initial fresh orbit has absent/unsettled water and is INVALID, retained as evidence.
The first overhead command lacked a named camera and failed before capture; added
an explicit camera and captured a new run. No result was relabelled as success.

Twenty-one images actually inspected:13stills (one invalid) and8motion samples.
Actual editor32s360degree orbit retained119frames;16sapproach retained52frames.
Both reached start/end and restored exact camera/settings/full607actor world.
Capture clients exited0 with restored result before HTTP session-close202 warning;
no duplicate run. Samples do not establish full temporal, flight or stereo acceptance.
Matched four600frame ABAB GPU medians17.2585/17.23385/17.3097/17.34805ms;
translucency.2049/.2140/.2059/.2161ms (about+.00965ms). No consistent total GPU
regression. Baseline427.6905ms frame hitch retained. These are mono editor timings,
not package/VR90Hz. Do not compare directly with prior differently sized viewports.

Editors19260 and6248 restored/reloaded the exact canonical world and closed.
565prior pins,31external,19unrelated files and both launcher hashes preserved.
Production8efd4147 and BuiltData148e438f remain exact. Both launchers still select
AAA75 new-island-integrated-2. NO production promotion or new package this pass.
Current stage is a verified integration candidate, not final AAA or shoreline approval.
Accepted cliffs, canopy/beach geometry, controls and18.5m/82board jetty unchanged.
Evidence:docs/audits/new-island/2026-09-21-coherent-offshore/README.md.

**Next:** integrate CoastalEnvelope20 from coherent-offshore-v001, not rejected18.
Create a unique versioned delivery folder, preserving AAA75 rollback; change only
GEN_Sea binding, same-map save/reopen and fresh verify. Package once and review
both near-water and WIDE ORBIT views before launcher selection. Reuse the proven
runtime chained-camera plans with a new run ID; inspect offshore extent, home and
shallow clarity. Do not re-run emission-only19 or old18 delivery. Keep prior archive.
Once verified, continue NI-V56-BED-01 angular near-coast shelf/entrance continuity;
it remains visible and was not solved by this correction. Then close canopy
repetition/density/cost, beach/camp details, played arrival/taxi/escape, integrated
reference and stereo/performance review. Preserve the full AAA-01..08 objective.
No blocker, no final visual approval. Full NI-AAA remains ACTIVE.

'''
for rel in ('docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'):
 p=R/rel;s=p.read_text(encoding='utf-8');start=s.index('**AAA82 IN PROGRESS');end=s.index('**AAA81',start);s=s[:start]+state+s[end:];p.write_text(s,encoding='utf-8')
(H/'AUTHORING.md').write_text('# Coherent offshore transition — AAA82\n\n'+state+'''## Native use

Use serial NewIslandTools.operate with ART_ROCK_PATCH_COHERENT_OFFSHORE1_.
OPEN requires coast-finish-v001 canonical607actor production world. Native owner
gate must match aaa82-coherent-offshore-native-*. FIELD_CoastalEnvelope20 selects
the retained trial transiently; FIELD_RESTORE restores ColumnShelf03 before CLOSE.
This helper has no production promotion operation. trials.py records exact formulas
and graph invariants; fields-manifest.json contains all14pairs. VERIFY_FIELDS checks
all28saved packages against asset-hashes-expanded.json. Current native assets live
under /Game/SeaplaneVR/Islands/Island02/CoherentOffshore_V1Trial.
MOTION_APPROACH/MOTION_ORBIT use actual bounded camera callbacks. capture-motion.py
calls only serial official tools; result/capture-times retain restoration and camera
evidence. perf.py uses ABAB600frames. No C++ or Blueprint change was made.
''',encoding='utf-8')
(A/'README.md').write_text('# Offshore water rectangle corrected in native candidate\n\n'+state+'''![Rejected18](aaa82-rejected18-orbit-orbit_back.png)

![Retained20](aaa82-fresh-orbit-settled-orbit_back.png)

![Clear lagoon](aaa82-fresh-overhead-valid-overhead.png)

This is a native candidate ready for integration, not a delivered package.
''',encoding='utf-8')
print('NI-AAA state persisted; goal remains ACTIVE')
