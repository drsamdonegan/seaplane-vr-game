"""Persist scoped art delivery and honest remaining work, then release native ownership."""
from pathlib import Path
import json,datetime
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED';d=read(H/'delivery.json');s=read(H/'saved-manifest.json');assert not (H/'native-slot-release.json').exists()
release=dict(result='RELEASED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_thread='01a099e6-8286-7080-9e11-e1a188f77df7',next_owner_thread='01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',scope='H230 coherent cliff join source/native/package batch closed',map_sha256=s['map_sha256'],source_sha256=a['source_sha256'],package_sha256=d['package_sha256'],archive=d['archive'],native_processes=0,protected_files_exact=a['protected_files_exact'],repair_launchers_unchanged=True,whole_goal_accepted=False,flight_tests=False)
(H/'native-slot-release.json').write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
block=f'''**AAA230 DELIVERED — softer, coherent larger-island cliff join.**
H230 = artifacts/islands/island_02/home-cliff-join-v001 (D-backed).
Matched close/coast views confirmed a continuous dark groove at the upper/lower
meeting zone. A small joined source section improved it, was restored, and its
two trial assets removed through MCP before extending the treatment across the
outer coast (-56 to 82 degrees, heights 12–25 m). Both meshes share one correction
and filtered measured limestone field, smoothly limited to 2 m to protect undercuts.
81,228 lower and 28,673 upper vertices moved at most 1.993 m. Original orientation
and area gates pass. All 110,461 soil vertices, external boundaries, all Z values
and 94 other source objects remain exact; 4,301 shared edge vertices move together.
Source HomeCliffJoin02.blend saved/reopened; SHA {a['source_sha256']}.
All 911,130 oriented native triangles and UV0 values match source; five LODs per
mesh retain existing screen thresholds. {a['cliff_contact_rays']:,} static contact rays pass. No flight tests.
Four candidate, three persisted and six actual packaged views personally reviewed.
The horizontal join is substantially quieter; short crevices and a smoother upper
face remain. Forest-edge trunk band and broader geology variation still need art.
Full NI-AAA is incomplete. Small island's accepted lagoon, arch and beach retained.
Journey saved/reopened with 682 actors; only six lower/upper mesh bindings changed.
Map SHA {s['map_sha256']}.
Both normal main/playtest launchers select {d['archive']}.
Package SHA {d['package_sha256']}. Repair launchers unchanged.
Blenders 15000/22216 and editors 8996/13972 closed; dispatcher restored. All
{a['protected_files_exact']} protected files exact; generated order logs retained and originals restored.
Native/build slot RELEASED to aircraft task; H230/native-slot-release.json owns
handoff. Obtain fresh explicit release before another authoring batch. Foreign
aircraft/audio/combat/repair work and shared index preserved. H230/NEXT.md owns
continuation. Next: naturalize the larger island forest-edge/ground composition,
then judge remaining cliff variation and both-island water/beach/plant quality
against the reference images. No giant props, radial bulges or broad clearings.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA230 ACTIVE');end=text.index('**AAA229 DELIVERED',start);p.write_text(text[:start]+block+text[end:],encoding='utf-8')
resume='''# Resume NI-AAA — both-island environment art

Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.
NI-D15: no flight tests. Both islands should become beautiful natural environments
following the original seven and compact six references. The accepted smaller
island lagoon, limestone cliffs, natural arch, clear water, beach and short rickety
barrel jetty remain the benchmark. References are not to scale.

H230 home-cliff-join-v001 is DELIVERED. Read NEXT.md, wall-source-manifest,
saved-manifest, visual-review, delivery and closure-audit. Latest combined coast
and upper source: HomeCliffJoin02.blend, derived from H229 HomeCliffStructure02.
Larger-island horizontal cliff join is substantially softer in actual native and
packaged views. H227 wooded rise and fitted plants, H225 eastern crest, shoreline
rocks and accepted smaller-island scenery remain intact. Both normal launchers
select home-cliff-join-1. Full NI-AAA remains incomplete.

All native apps closed; dispatcher restored; protected files exact. Native/build
ownership RELEASED to aircraft task. Obtain a fresh explicit release before a new
Blender/Unreal batch; do not replay closed H230 mutators. Offline source analysis
can continue independently. Preserve foreign work and the shared Git index.

Next: break up the exposed uniform trunk/dark-soil band at the larger island's
forest edge using grounded, varied plants and small coherent soil/rock pockets.
Avoid broad clearings. Then review remaining smoother upper-cliff structure and
both islands' water, beach and planting against references. Make one coherent
source/native comparison at a time; judge actual wide and close pictures. Keep
the playable scenery delivery current after each accepted batch. No flight tests,
giant detached props, radial bulges or claims that the whole AAA goal is complete.
'''
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(resume,encoding='utf-8')
(H/'NEXT.md').write_text(('# H230 delivered — next environment art pass\n\n'+resume.split('\n',1)[1]+'\n'+block).rstrip()+'\n',encoding='utf-8')
print('Recorded scoped delivery and explicit native release.')
