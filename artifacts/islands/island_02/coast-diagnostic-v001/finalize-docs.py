"""Record the retained unassigned experiment and unresolved visual seam."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-diagnostic'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='COAST_DIAGNOSTIC_PRESERVATION_PASS'
assert read(H/'asset-verification-2396.json')['packages']==read(H/'asset-hashes.json')
e=read(A/'evidence-manifest.json');assert len(e['viewed_images'])==28
block='''**AAA76 — passage-depth experiment saved/fresh-verified; NI-AAA ACTIVE / PROGRESS.**
Previous AAA75 turn delivered the integrated scene. This pass isolated the coastal
layers in that exact 607-actor world and retained a useful, unassigned water candidate.
Production remains map8efd4147 and both launchers remain new-island-integrated-2.

Hiding shelf03 leaves the entrance boundary; hiding the entrance apron exposes another
triangular edge. Hiding the deep plane has little effect at this camera. Water-hidden
views expose actual angular submerged geometry. Current depth/opacity diagnostics show
a deep vertical column combined with a nearer scene-hit ray. This narrows the optical
contribution; it does not prove one complete physical cause of the remaining artifact.
CoherentRay08 and HitBound09 create an overly bright exterior turquoise band: rejected.
PassageHit10 isolates the useful part on original ColumnShelf03: one Custom3 code change
caps actual scene-hit depth by the measured atlas instead of replacing it after the
20–150 cm threshold. Outside lagoon/passage coverage and atlas, code stays original.
The oblique arch transition is softer and lagoon/jetty stills remain coherent, but a
hard pillar-aligned region remains in center-motion sample025. Do NOT promote it as a
solved coast or final reference match. No production map or new package was saved.

Ten new packages: two diagnostic and three trial material/instance pairs. All returned
empty compile errors, saved and verified by14740, then fresh2396 with exact hashes,
graphs and parents. Both owners reloaded/restored the complete production world and
closed; no active camera callback, native owner or MCP listener remains. Original
cliffs, trees, geometry, C++/Blueprints, Blender source and18.5m/82board jetty unchanged.
541 pin rows,31 external,19 unrelated files, two selectors and prior water/BuiltData
packages remain exact. Scope: coast-diagnostic-v001; no final visual acceptance.

19 stills and nine sampled motion images inspected. First diagonal camera move crosses
a cliff and is retained as unsuitable route footage. Corrected baseline/candidate
centerline approaches each retain53 frames, three inspected each. These are editor
camera sequences, not aircraft passage, stereo or complete temporal acceptance.
ABAB600frames at the inner lagoon: GPU medians12.500/12.428/12.452/12.502ms,
p9514.528/14.500/14.490/14.505ms; no consistent incremental cost established. First two
phases have >600ms GPU/frame hitches, retained. Camera equality is checked by the native
callback before each phase; these editor CSVs lack per-frame View/PosX telemetry.
Existing CustomDepthWorldUnits D3D11 debug-shader errors remain in logs; new trial
materials compile without reported errors. Motion client cleanup202 follows successful
native restoration; subsequent MCP worked. Host capture requires existing mcp venv:
D:/SeaplaneVR-Authoring/new-island/tool-runtimes/blender-mcp-venv/Scripts/python.exe.

**Next:** start from canonical AAA75 production. PassageHit10 is only an unassigned
comparison candidate. At the center approach's inner-pillar seam, compare depth,
opacity and neutral underwater-substrate shading to distinguish water contribution
from the inherited straight underwater joins. Do not repeat the broad cyan exterior
ray treatment, global darkening, or blind resculpting of the lit shelf cap. The outer
continuous collar/angular skirt remains a separate NI-V56-BED-01 issue. Resolve the
largest visible result, then integrate/package with fresh home and moving checks.
Close canopy shape/density/cost NI-V56-CANOPY-01, beach/camp, actual arrival/taxi/escape,
final reference fidelity and stereo remain open. No blocker. Retained evidence:
docs/audits/new-island/2026-09-21-coast-diagnostic/README.md.

'''
for name in ('GAME-STATE.md','NEW-ISLAND-PROMPT.md'):
 p=R/'docs/goals'/name;s=p.read_text(encoding='utf-8');i=s.index('**AAA76 —');j=s.index('**AAA75 —');p.write_text(s[:i]+block+s[j:],encoding='utf-8')
(H/'AUTHORING.md').write_text('# AAA76 coastal and passage-depth diagnosis\n\n'+block+'## Replay\n\nUse a new unique aaa76-coast-diagnostic-native owner gate; inspect OPEN before other operations. PREPARE modes are one-shot and must not overwrite retained assets. FIELD_RESTORE and HIDE_NONE precede CLOSE. Production is never saved by this helper. Only serial official Unreal MCP mutates scene/assets. Motion has a finite watchdog and restores camera/settings; do not overlap any other MCP operation with a running capture client.\n',encoding='utf-8')
report='''# Coastal water diagnosis and passage candidate

The current playable build is unchanged. A saved experiment softens the oblique
arch-mouth boundary while preserving the original outer coast. A hard optical region
still appears beside the inner pillar during the moving approach, so it is unassigned.

![Retained experiment at the entrance](aaa76-passage-hit-entrance-entrance.png)

![Remaining pillar-aligned region in motion](aaa76-passage-center-motion-native-025.png)

## What changed and what was learned

Layer controls separately hid the shelf, entrance apron, water and deep plane, then
restored each. Removing the shelf alone does not remove the entrance boundary.
Depth and opacity fields exposed the mixed atlas-column and scene-hit contribution.
The exterior ray trials made an excessive cyan band and were rejected. PassageHit10
changes only the lagoon/passage depth fallback on the retained ColumnShelf03 shader.
It improves the oblique view; centerline sample025 shows why this is still unfinished.

All ten new material/instance packages compiled, saved and passed fresh-editor graph,
parent and hash verification. All607 observed production actors/components were
restored exactly. No source geometry, lighting, C++, Blueprint or Blender edits.

## Evidence and limits

19 stills and nine motion samples were inspected. The first52-frame diagonal sequence
intersects a cliff and is unsuitable as route footage. Corrected baseline and candidate
centerline sequences each contain53 frames; only005/025/048 were inspected from each.
Camera movement does not establish aircraft passage or continuous temporal/stereo quality.

The native fixed-camera ABAB test contains600frames per phase. GPU medians were
12.500/12.428/12.452/12.502ms, p9514.528/14.500/14.490/14.505ms. There is no consistent
incremental cost in this view. The first two phases include >600ms hitches, preserved
in raw CSVs. Native callback camera checks precede each phase; these editor CSVs do not
contain per-frame view-position fields. No VR90 or broad performance acceptance.

The existing CustomDepthWorldUnits debug-material compiler error is retained in logs.
New trial material compilation returned no errors. Client cleanup202 followed restored
motion and did not prevent subsequent native calls. Both editor owners are closed.

## Resume

Read GAME-STATE and coast-diagnostic-v001/AUTHORING.md. Keep both launchers on AAA75.
Investigate the remaining pillar seam with matched optical and substrate controls;
the continuous outer collar/angular skirt is a separate unresolved visual issue.
Preserve the accepted cliffs and jetty. No final AAA/reference acceptance is claimed.
'''
report+=f"\nThe archive has {len(e['entries'])} hash-verified raw records; {len(e['viewed_images'])} image copies are explicitly marked as viewed.\n"
(A/'README.md').write_text(report,encoding='utf-8')
print('AAA76 continuation and audit saved.')
