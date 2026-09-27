"""Persist this scoped delivery and the remaining art queue for context recovery."""
from pathlib import Path
import json,datetime
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED';d=read(H/'delivery.json');s=read(H/'saved-manifest.json');assert not (H/'native-slot-release.json').exists()
release=dict(result='RELEASED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_thread='01a099e6-8286-7080-9e11-e1a188f77df7',next_owner_thread='01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',scope='H229 measured upper cliff structure source/native/package batch closed',map_sha256=s['map_sha256'],source_sha256=a['source_sha256'],package_sha256=d['package_sha256'],archive=d['archive'],native_processes=0,protected_files_exact=56,repair_launchers_unchanged=True,whole_goal_accepted=False,flight_tests=False)
(H/'native-slot-release.json').write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
block=f'''**AAA229 DELIVERED — quieter irregular upper cliffs on the larger island.**
H229 = artifacts/islands/island_02/home-cliff-structure-v001 (D-backed).
Matched plain-material native views diagnosed modeled horizontal bands. One measured
section was tested, restored and extended across the existing upper cliff wall.
Final scanned erosion replaces 85% of the old regular relief. 56,857 vertices move
at most 2.098 m; 110,461 soil vertices, 5,496 boundary vertices, all Z coordinates
and 95 other objects remain exact. Three back-turning lip joins are preserved with
a 3 m transition; geometry gates unchanged.
Source HomeCliffStructure02.blend saved/reopened; SHA {a['source_sha256']}.
338,069 oriented imported triangles and UVs exact; normal error below 0.38 degrees.
Five LODs retain the existing screen thresholds. 1,190 static contact rays pass;
no flight tests.
Four candidate, three persisted and six packaged actual views personally reviewed.
Local improvement accepted: reduced rounded ridge repetition. The upper/lower
cliff transition and forest edge still need art work; full NI-AAA is incomplete.
Journey saved/reopened with 682 actors; only three upper mesh bindings changed. Map SHA
{s['map_sha256']}.
Normal main/playtest launchers select {d['archive']}.
Package SHA {d['package_sha256']}. Repair launchers untouched.
Diagnostic clay/first trial assets removed through MCP. Blenders 22972/25956 and
editors 16048/4004/4960 closed cleanly. Final MCP close ReadError was server shutdown;
exit 0 and saved close receipt confirmed. All 56 protected files exact; dispatcher
restored. Generated build order logs retained; originals restored byte-exact.
Native/build slot RELEASED to aircraft task; H229/native-slot-release.json owns
handoff. Obtain fresh explicit release before another authoring batch. Shared index
and foreign aircraft/audio/combat/repair work remain separate. H229/NEXT.md owns
continuation. Next: soften the visible upper/lower geology transition and improve
natural forest-edge/ground composition, using the compact island as the benchmark.
Do not revive giant detached props, radial bulges, broad clearings or flight tests.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA229 SAVED');end=text.index('**AAA228 REJECTED',start);p.write_text(text[:start]+block+text[end:],encoding='utf-8')
resume='''# Resume NI-AAA — both-island environment art

Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.
NI-D15: no flight tests. Both islands should become beautiful natural environments
following the original seven and compact six references, with the smaller accepted lagoon,
cliffs, arch, clear water, beach and short rickety barrel jetty as the benchmark.

H229 home-cliff-structure-v001 is DELIVERED. Read its NEXT.md, wall-source-manifest,
saved-manifest, visual-review, delivery and closure-audit JSON files. The latest
upper source is HomeCliffStructure02.blend, derived from H227 HomeWoodedRelief03.
The larger upper cliff now has quieter irregular measured erosion. H227's wooded
rise, 567 fitted plants, three glade rocks and H225 eastern crest remain intact. Both normal
launchers select home-cliff-structure-1. Full NI-AAA remains incomplete.

All native apps closed, dispatcher restored, 56 protected files exact. Native/build
ownership RELEASED to aircraft task; obtain a fresh explicit release before another
Blender/Unreal batch. Do not replay H229's closed mutators. Source analysis can run
independently. Preserve unrelated aircraft/audio/combat/repair work and shared index.

Next: refine the visible upper/lower cliff transition, then the wooded terrain's
exposed-earth and forest-edge composition. H229 removes repetitive upper ridges but
does not yet match the references' irregular large limestone structure. Make one
coherent source/native comparison at a time; judge actual wide/close pictures.
Do not repeat H228's detached props/radial bulges or H226's giant slabs or H224's
broad clearings. Review both islands and deliver accepted saved improvements.
'''
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(resume,encoding='utf-8')
(H/'NEXT.md').write_text(('# H229 delivered — next environment art pass\n\n'+resume.split('\n',1)[1]+'\n'+block).rstrip()+'\n',encoding='utf-8');print('Recorded scoped delivery and explicit native release.')
