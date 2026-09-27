"""Record the completed local art delivery without claiming the whole AAA goal."""
from pathlib import Path
import json,datetime
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED'
d=read(H/'delivery.json');s=read(H/'saved-manifest.json')
release=dict(result='RELEASED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_thread='01a099e6-8286-7080-9e11-e1a188f77df7',next_owner_thread='01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',scope='H227 wooded terrain and fitted vegetation source/native/package batch closed',map_sha256=s['map_sha256'],source_sha256=a['source_sha256'],package_sha256=d['package_sha256'],archive=d['archive'],native_processes=0,protected_files_exact=56,repair_launchers_unchanged=True,whole_goal_accepted=False,flight_tests=False)
(H/'native-slot-release.json').write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
block=f'''**AAA227 DELIVERED — wooded rise and fitted vegetation on the larger island.**
H227 = artifacts/islands/island_02/home-wooded-relief-v001 (D-backed).
The lower asymmetric rise is accepted as a local improvement after seven native,
three persisted and six packaged scenery views. It retains a continuous woodland
and the accepted eastern rock crest. The initial steep 89 m proposal was rejected.
The final terrain peaks at 72.74 m, with at most 20.66 m lift. Boundaries, XY,
lower coast and terrain at x >= 208 m under the crest remain exact.
459 large trees, 108 smaller plants and three existing glade rocks follow the new
ground. 329 root custom-data records were fitted within existing material bounds.
All 338,069 oriented source/native triangles and UVs match; normal error < 0.38 deg.
Five LODs retain existing screen thresholds. 2,372 static contact rays passed,
including every affected root; 576,828 soil-chart samples were checked in source.
Source HomeWoodedRelief03.blend SHA {a['source_sha256']}.
Journey saved/reopened with 682 actors; map SHA {s['map_sha256']}.
Only three ground mesh bindings, scoped instance data and three rocks changed.
Blender 16280 and editor 16252 closed cleanly; dispatcher restored. Editor close
MCP ReadError was server shutdown, confirmed by the clean receipt and exit code 0.
home-wooded-relief-2 package integrity and all six actual packaged views passed.
Both NORMAL main/playtest launchers select {d['archive']}.
Package SHA {d['package_sha256']}.
All 56 protected files remain exact; separate repair workshop launchers unchanged.
The first build attempt failed before native launch under PowerShell 5; the successful
replacement used pwsh. Generated build logs were retained and original logs restored.
Native/build slot RELEASED to aircraft task; H227/native-slot-release.json owns handoff.
No flight tests or new performance/headset acceptance. Full NI-AAA remains incomplete.
Next: break up the larger island's uniform outer cliff silhouette with restrained
rock shoulders, then improve exposed earth/understory transitions on the wooded rise.
Use the saved H227 terrain as authority. Do not repeat oversized slabs or broad
clearings. The accepted smaller island remains the style benchmark. H227/NEXT.md owns
continuation; obtain a fresh explicit native release before another authoring batch.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA227 SAVED');end=text.index('**AAA226 REJECTED',start);p.write_text(text[:start]+block+text[end:],encoding='utf-8')
(H/'NEXT.md').write_text('''# H227 delivered — next environment art pass

The current source, map and playable package are identified by source-manifest.json,
saved-manifest.json, delivery.json and closure-audit.json. All native processes are
closed. Native ownership is released; obtain a fresh explicit release from the
aircraft task before another Blender or Unreal authoring session.

The lower wooded rise is a local improvement, not full AAA acceptance. Continue with
the larger island's outer silhouette: uneven limestone shoulders, broken tops and
more convincing terrain-to-rock transitions. Use HomeWoodedRelief03.blend as the
upper-ground authority and retain the accepted eastern crest. Match the large forms
to the references before adding fine detail. Preserve dense woodland; do not repeat
the rejected oversized slabs or broad clearings.

Then refine exposed earth patches with restrained supported rock and understory
groups. Review aerial, coast and close views together. Keep the smaller island's
accepted lagoon, arch, water and beach as the benchmark. Continue saving and reviewing
actual Unreal scenery. No flight tests or pilot tuning.

'''+block,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';p.write_text('''# Resume NI-AAA — both-island environment art

Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.
NI-D15: no flight tests. Beautiful, natural environments on BOTH islands are the goal.

H227 home-wooded-relief-v001 is DELIVERED. Read its NEXT.md, source-manifest.json,
saved-manifest.json, visual-review.json, delivery.json and closure-audit.json.
The larger island now has a lower asymmetric wooded rise, 567 fitted trees/plants
and three fitted glade rocks. Source/native geometry, five LODs and static contacts
passed. Seven native, three persisted and six packaged views were personally reviewed.
Both normal launchers select home-wooded-relief-2. Separate repair launchers are
unchanged. All 56 protected files remain exact; native apps are closed and the scoped
dispatcher is restored. Native ownership is RELEASED to the aircraft task; obtain
a fresh explicit release before another authoring session. Source preparation can
continue independently. Preserve foreign aircraft/audio/combat work and the index.

This is a local art improvement. Full NI-AAA is incomplete. Next improve the larger
island's uniform outer cliff silhouette, then exposed earth/understory transitions.
Use the H227 source terrain and retain H225's accepted eastern rock crest. Do not
revive H226's oversized rock slabs or H224's broad forest clearings. The smaller
island's accepted lagoon, cliffs, arch, clear water, beach and short rickety barrel
jetty remain the visual benchmark. Review actual scenery and deliver saved changes;
do not return to flight testing or pilot tuning.
''',encoding='utf-8')
p=H/'NEXT.md';p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n',encoding='utf-8')
print('Delivery state recorded; native release manifest written.')
