"""Persist the scoped scenery delivery and release the native authoring slot."""
from pathlib import Path
import json,datetime
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
d=read(H/'delivery.json');s=read(H/'saved-manifest.json');assert not (H/'native-slot-release.json').exists()
release=dict(result='RELEASED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_thread='01a099e6-8286-7080-9e11-e1a188f77df7',next_owner_thread='01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',scope='H231 irregular forest-edge source/native/package batch closed',map_sha256=s['map_sha256'],source_sha256=a['source_sha256'],package_sha256=d['package_sha256'],archive=d['archive'],native_processes=0,protected_files_exact=a['protected_files_exact'],repair_launchers_unchanged=True,whole_goal_accepted=False,flight_tests=False)
(H/'native-slot-release.json').write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
block=f'''**AAA231 DELIVERED — natural shrub pockets along the larger forest edge.**
H231 = artifacts/islands/island_02/home-forest-edge-v001 (D-backed).
An 18-shrub study was reviewed with loaded textures, restored and extended across
the outer wooded rim (-51..79 degrees). Final 92 shrubs form 31 irregular clusters;
15 proposals omitted near existing plants and 1 rejected for incomplete ground.
Reuses 3 accepted smaller-island CompactShrubs01 meshes, materials and culling.
39,548 soil-chart samples fit across all 4 LODs; 1,104 static native ground rays pass
(max 0.0064 cm error). No flight tests. Existing canopy, cliffs and shoreline exact.
Blender source HomeForestEdge02.blend saved/reopened from H230; all 96 original
objects exact. Source SHA {a['source_sha256']}.
Six candidate, 3 persisted and 6 actual packaged views personally reviewed. Close
views show varied low planting amongst mature trunks; open gaps and wooded coast
silhouette remain. Southern close views expose pre-existing slit-like soil/cliff
rim gaps and thin projecting soil edges (also visible in the baseline). These
remain priority defects; repeated trunks/bare forest floor still need refinement.
Whole NI-AAA incomplete. Smaller-island lagoon, arch, beach and jetty retained.
Journey saved/reopened with 685 actors: 3 new shrub groups, original 682 actors exact.
Map SHA {s['map_sha256']}.
Both normal launchers select {d['archive']}.
Package SHA {d['package_sha256']}. Repair launchers unchanged.
Blenders 3812/4640 and editors 15404/16040/19440 closed; dispatcher restored.
All {a['protected_files_exact']} protected files exact; generated order logs retained and originals restored.
Native/build slot RELEASED to aircraft task; H231/native-slot-release.json owns
handoff. Obtain fresh explicit release before another native batch. Foreign
aircraft/audio/combat/repair work and shared index preserved. H231/NEXT.md owns
continuation. Next: correct the existing southern soil/cliff rim continuity in
source, then improve forest-floor transitions and remaining broader geology.
No flight tests, broad clearings, detached giant props or radial cliff bulges.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA231 ACTIVE');end=text.index('**AAA230 DELIVERED',start);p.write_text(text[:start]+block+text[end:],encoding='utf-8')
resume='''# Resume NI-AAA — both-island environment art

Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.
NI-D15: no flight tests. Both islands should be beautiful natural environments
following the original seven and compact six references. The accepted smaller
island lagoon, limestone cliffs, natural arch, clear water, beach and short rickety
barrel jetty remain the benchmark. References are not to scale.

H231 home-forest-edge-v001 is DELIVERED. Read NEXT.md, source02-manifest,
placement02, saved-manifest, visual-review, delivery and closure-audit. Latest
combined source HomeForestEdge02.blend derives from H230 HomeCliffJoin02.blend.
It preserves all 96 prior objects and adds 92 small-island shrubs as a placement
layer across 31 irregular outer forest-rim pockets. Native meshes/materials reused;
3 new HISM actors in Journey, original 682 actors unchanged. Both normal launchers
select home-forest-edge-1. Whole NI-AAA remains incomplete.

All native apps closed; dispatcher restored; protected files exact. Native/build
ownership RELEASED to aircraft task. Obtain fresh explicit release before a new
Blender/Unreal batch; do not replay closed H231 mutators. Offline source analysis
can continue independently. Preserve foreign work and the shared Git index.

Next art priorities:

1. Correct existing thin projecting soil edges and slit-like gaps at the larger
   island soil/cliff rim. See wide-before-forest_edge_south.png and identical
   defect in wide02-forest_edge_south.png; this predates the shrub pass. Inspect
   which source triangles and root/soil surfaces produce the joins before edits.
   Offline southern-rim-ray-survey identifies upper soil triangle 23050 at the
   projecting tip near sector -39; it excludes foliage/WPO and is a starting point
   for native isolation, not proof of the complete cause.
   Retain grounded plant bases or refit affected plants coherently in source.
2. Refine exposed mature-trunk repetition and forest-floor transitions with
   coherent ground/rock pockets. Preserve the wooded rise and open gaps.
3. Review remaining smooth upper/lower cliff contrast and both islands' beach,
   water and vegetation against the references. Small lagoon remains benchmark.

Judge actual loaded close and wide pictures. First pilot captures showing blue
trees/black cliffs were still compiling textures; baseline-loaded, loaded, wide02
and delivered images hold the actual appearance. Keep the playable package current
after each accepted source/native batch. No flight tests or pilot tuning.
'''
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(resume,encoding='utf-8')
(H/'NEXT.md').write_text('# H231 delivered — next environment art pass\n\n'+resume.split('\n',1)[1]+'\n'+block.rstrip()+'\n',encoding='utf-8')
print('Recorded scoped delivery and explicit native release.')
