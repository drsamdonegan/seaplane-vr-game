"""Persist the complete working goal and exact continuation point."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-shallow-transmission'
state='''**AAA80 — coherent shallow-water candidate retained; NI-AAA ACTIVE / PROGRESS.**
Previous checkpoint verified the already-delivered jetty and preserved the pending
water experiment. This pass reviewed it, authored ScenePath17 and CoherentShallows18,
and obtained native/moving/timing/fresh-reopen evidence. Six new saved assets across
three trials. No production map or package change; AAA75 integrated-2 stays selected.

ShallowPath16 retains Snell-derived scattering with depth-dependent opacity; its
first center image has unsettled/absent water and is INVALID. Settled repeat replaces
that comparison. ScenePath17 makes scene-hit colour and transmission consistent,
but overly darkens the lagoon from the beach. CoherentShallows18 restores original
depth/colour/opacity/emission below6.5m bathymetry, blending all four consistently
to ScenePath17 above11m. Passage waterline is softer, beach/jetty stay turquoise,
and fresh overhead retains visible lagoon bed while reducing the pale outer halo.
Retained integration candidate, NOT final coastline approval: angular underwater
outer shelf joins and inner entrance shape remain visible. No source geometry change.

Final high-start terrain-only25column probes distinguish dry shore from wet depths
0.10-7.51m. Initial .02m/5m-start probes hit underside/jetty and are rejected as
shore-depth measurements. Nineteen stills inspected (one invalid) plus6samples from
two53-frame/16s actual editor approaches. No full temporal, aircraft or stereo claim.
ABAB600frames GPU medians12.44485/12.3853/12.49725/12.4748ms; translucency
.1925/.1956/.1935/.1966ms. No consistent total GPU regression established; about
.0031ms translucency. Baseline frame-time246.1892ms hitch retained. Desktop only.

Editors25020/14876/16708 restore/reload the exact607-actor canonical world and close.
14876 then fresh16708 verify24trial package graphs/parents/bytes, including all six
new assets.541pins/31external/19unrelated/two launcher selectors preserved. Home
assets, C++/Blueprints, geometry, accepted cliffs and18.5m/82board jetty unchanged.
Evidence:docs/audits/new-island/2026-09-21-shallow-transmission/README.md.

**Next:** use shallow-transmission-v001/AUTHORING.md and CoherentShallows18 for
integration review. Check fresh home and wider exterior views, then promote this
useful water improvement only if those views hold; save/reopen with BuiltData
association, package and review current moving views before changing launchers.
Do not claim the outer shelf solved: follow with a bounded submerged-shelf continuity
pass informed by actual visible silhouette/scene depth, preserving accepted dry cliffs
and navigation. Do not repeat deep arch-recess deformation or global tint tuning.
Close canopy, beach/camp details, played arrival/taxi and final reference/stereo
acceptance remain open. No blocker; full NI-AAA objective remains unchanged.

'''
for rel in ('docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'):
 p=R/rel;s=p.read_text(encoding='utf-8');start=s.index('**AAA80 working checkpoint');end=s.index('**AAA79',start);s=s[:start]+state+s[end:];p.write_text(s,encoding='utf-8')
author='''# Coherent shallows — AAA80

'''+state+'''## Native authoring and resume

Serial official NewIslandTools.operate prefix ART_ROCK_PATCH_SHALLOW_TRANSMISSION1_.
Each new editor gate must match aaa80-shallow-transmission-native-*; existing launch
scripts inspect real process/listener ownership before starting the sole GPU owner.
Do not reuse completed one-shot run IDs. OPEN requires canonical AAA75 production.
FIELD_CoherentShallows18 selects a transient material, FIELD_RESTORE restores it.
CLOSE requires restored selection and verifies/reloads the complete canonical world.
VERIFY_FIELDS uses asset-hashes-expanded.json (24packages); the earlier final-named
file deliberately retains the20package checkpoint from25020 and14876.

trials.py reproduces three immutable parent/instance pairs, preserving old candidates:
16 changes Transmission15 opacity;17 changes only16 Custom3/22;18 changes17
Custom3/20/22/24 plus two connected bathymetry inputs. Native graph proofs constrain
every other node, output and setting. All explicit final compiles return empty errors.
18 retains an unused Snell march in Custom3 source; its return no longer uses that
path. Do not infer compiler elimination or runtime savings without measurement.
All changes use existing atlas masks, with original behavior outside them; final
new home captures are still required before promotion. No new texture/depth atlas.

motion.py/capture-motion.py record serial native viewport frames for the centerline
approach; motion-configs.json defines the16second path. Only008/025/045 of each
53frame series were visually inspected. Camera routes are identical; sampled image
poses are time-based, not guaranteed pixel-matched. Native restoration succeeds;
client reports cleanup202 afterward but subsequent MCP calls work. perf.py uses
fixed-camera ABAB600frames. metrics.py checks trailing headers, frame counts and
pose equality before summarizing; CSV lacks per-frame pose telemetry.

One unsettled16 center capture is preserved and explicitly excluded as a comparison.
Do not confuse its missing-water image with the valid settled repeat. Three initial
probe variants remain: final shallow-probes.json starts150m above terrain and ignores
nonterrain actors; submerged/five-metre-start records are not shoreline truth.

Source/native assets and D-backed evidence junctions remain in their existing paths.
AAA75 map SHA8efd414759c3f5862ad1e2eee5f09ddf8dfdb6452ebdffe64f462f1d61c36733;
BuiltData148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
Both selectors remain new-island-integrated-2/archive/Windows. If later promoting,
follow coast-finish-v001's reflection-capture/save workflow: copying BuiltData alone
did not associate it with an earlier promoted map. Preserve rollback and unrelated
combat work. finalize.py archives reviewed images/raw records and validates protected
hashes; checkpoint.py stages only explicit scoped paths and verifies LFS/commit.
'''
(H/'AUTHORING.md').write_text(author,encoding='utf-8')
(A/'README.md').write_text('''# Lagoon water: clearer shallows with a smoother passage

CoherentShallows18 preserves the current shallow-water treatment near the beach and
jetty while blending to consistent scene-depth shading in the deeper passage. It is
saved and fresh-verified as an integration candidate; the playable build is unchanged.

![Candidate passage](aaa80-coherent18-center-center.png)

![Candidate beach](aaa80-coherent18-beach-beach_to_water.png)

The preceding ScenePath17 lost too much lagoon colour/clarity from the beach. The
shared6.5-11m bathymetry transition across depth, colour, opacity and emission recovers
those shallows. Fresh overhead views retain visible bed and reduce the prior pale
outer halo. Angular submerged coast joins still need work; this is not final AAA or
reference acceptance. All accepted dry cliffs, plants, jetty geometry and controls
remain unchanged. The jetty remains18.5m with82split/uneven boards.

Nineteen stills and six moving samples were inspected. One initial ShallowPath16
center image is invalid because the water had not settled; its repeated capture is
the usable comparison. Two16s editor approaches retain53images each; three samples
from each were inspected. No played arrival, full temporal or headset claim.

ABAB600frames at one fixed native camera: GPU medians12.44485/12.3853/12.49725/
12.4748ms; translucency.1925/.1956/.1935/.1966ms. About.0031ms incremental
translucency, with no consistent total regression. A246.1892ms baseline frame hitch
is retained. These are desktop editor D3D11/SM5 measurements, not stereo90Hz proof.

Editors14876/fresh16708 verify24packages, including six new parent/instance assets,
with exact graphs/parents/hashes and empty final compile errors. All three owners
restore/reload the607-actor canonical world and close.541pins,31external files,
19unrelated edits and both launchers remain exact. No new production package.

Next: broader exterior/home integration review of18, then verified promotion/package
if it holds. Follow with actual submerged-shelf continuity, close canopy and the
remaining NI-AAA acceptance work. AUTHORING.md and GAME-STATE retain exact commands
and continuation details; evidence-manifest.json distinguishes viewed samples from
the full retained raw archive.
''',encoding='utf-8')
rows=json.loads((H/'viewed-images.json').read_text(encoding='utf-8'))
for run,name,assessment in [('fresh-coherent18-overhead','lagoon_overhead','Bed visible; reduced pale outer halo; submerged shapes remain'),('fresh-coherent18-center','center','Fresh persisted material retains smooth passage'),('fresh-original-overhead','lagoon_overhead','Canonical production overhead comparison')]:
 rows.append(dict(file='aaa80-'+run+'/'+name+'.png',assessment=assessment))
assert len(rows)==25
(H/'viewed-images.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print('Saved AAA80 continuation and review; full goal remains active.')
