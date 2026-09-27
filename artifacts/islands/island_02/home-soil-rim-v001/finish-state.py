"""Persist the accepted environment revision and the remaining art queue."""
from pathlib import Path
import json,hashlib,datetime
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');source=read(H/'source-manifest.json');delivery=read(H/'delivery.json');assert read(H/'closure-audit.json')['result']=='SCOPED_DELIVERY_CLOSED'
block=f'''**AAA232 DELIVERED — clean tree bases along the larger island cliffs.**
H232 = artifacts/islands/island_02/home-soil-rim-v001 (D-backed).
Native isolation corrected the initial diagnosis: the large slit/oval marks were
scanned soil skirts on mature trees projecting through the rock, not terrain holes.
Hiding trees removed them; disabling tree shadows retained them. Source topological
and clay checks found no boundary holes at those marks. A separate thin soil cap
still exists. The constrained terrain relaxation study was not accepted or shipped.
Five home-only root material clones mask the two low scanned soil atlas charts
below 45 local cm. Applied to 21 home tree groups. All original material graph nodes,
bark outputs, normal correction and root/crown motion remain exact; 66 source LOD
sections checked. All geometry, planting, lights and small-island bindings unchanged.
Six loaded native views and six actual packaged views personally reviewed. Large
projecting soil patches removed; small root fragments, thin terrain ledges, repeated
trunks and bare forest-floor transitions remain art work. Whole NI-AAA incomplete.
Source HomeSoilRim01.blend saved/reopened; all 189 H231 source objects exact.
Source SHA {source['sha256']}.
Journey saved/reopened: 685 actors, only 21 root material overrides changed.
Map SHA {saved['map_sha256']}.
Both normal launchers select {delivery['archive']}.
Package SHA {delivery['package_sha256']}. Repair launchers unchanged.
Blenders 1616/11396 and editors 21204/25664/14944 closed; dispatcher restored.
All 56 protected files exact. No flight tests. Foreign aircraft/audio/combat work
and shared index preserved. Native/build slot released in H232/native-slot-release.json.
H232/NEXT.md owns continuation. Next: a bounded coherent soil/cliff rim reconstruction
with source-ground refitting if needed; improve forest-floor/trunk variation and
remaining broad geology. Keep both-island NI-D15 art priority and reference style.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA232 ACTIVE');end=s.index('**AAA231 DELIVERED',start);p.write_text(s[:start]+block+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';p.write_text('# Resume NI-AAA — both-island environment art\n\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE. NI-D15: no flight tests. Both islands should be beautiful, natural environments following the original seven and compact six references. The accepted smaller-island lagoon, limestone cliffs, natural arch, clear water, beach and short rickety barrel jetty remain the benchmark. References are not to scale.\n\n'+block+'\nRead H232/source-manifest.json, saved-manifest.json, root-mask-verification.json, visual-review.json, delivery.json and closure-audit.json before continuing. Do not replay closed H232 mutations.\n\nNext art priorities:\n\n1. Refine the actual thin soil/cliff rim coherently in source. Geometry01 is a rejected study. The prominent oval marks were tree-base soil skirts, already corrected; do not mistake them for missing cliff triangles. Preserve planted ground contacts or refit them coherently if terrain changes.\n2. Improve exposed trunk repetition and forest-floor transitions with natural ground and rock pockets, preserving the wooded rise and open gaps.\n3. Review broader cliff-shape variation and both islands against the references. No broad clearings, detached giant props or radial bulges.\n\nNative processes and build ownership are released. Aircraft explicitly returned the slot after H231; survey live owners before resuming. Preserve foreign aircraft, audio, combat and repair work and the shared index. Judge fully loaded images: initial persisted H232 images were still loading bark textures; accepted root-clean and delivered images own the appearance. Keep the playable package current after each accepted source/native batch.\n',encoding='utf-8')
(H/'NEXT.md').write_text('# H232 delivered; continue NI-AAA art\n\n'+block+'\nNative slot is free after this closed batch. Survey ownership before another native call. The aircraft task explicitly returned the slot after H231 and has not requested a further batch. No flight tests.\n\nDo not replay H232 mutators: native-slot-release.json closes them. Do not ship geometry01.npz; it is a rejected diagnostic study. Source clay proves a thin cap remains, but the large photographed slit-like fragments were tree-base soil cards. Keep this distinction after compaction.\n',encoding='utf-8')
release=dict(result='ENVIRONMENT_NATIVE_BUILD_SLOT_RELEASED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision='H232',map_sha256=saved['map_sha256'],source_sha256=source['sha256'],package_sha256=delivery['package_sha256'],archive=delivery['archive'],native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'native-slot-release.json').write_text(json.dumps(release,indent=2)+'\n')
print('H232 continuation and native release recorded.')
