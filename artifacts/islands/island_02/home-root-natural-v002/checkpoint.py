"""Publish a durable delivered-stage handoff after the closure audit passes."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=read(H/'closure-audit.json');assert a['result']=='SCOPED_DELIVERY_CLOSED';d=read(H/'delivery.json');source=read(H/'source-final-manifest.json');originals=read(H/'original-assets.json');state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');start=s.index('**AAA214 IN PROGRESS');end=s.index('**AAA213 DELIVERED',start)
block=f'''**AAA214 DELIVERED — remaining home tree-base planting pass.**
Previous turn PROGRESS:090d98c148b3677a71072dc6cab1f6bde17226cc.
H214=artifacts/islands/island_02/home-root-natural-v002 (D-backed).
174 remaining root controls fitted: 78 keep position, 96 move onto nearby supports.
The 3,611 H213 fits stay exact. Five home-only material copies increase conservative
displacement bounds with identical graphs. Crown geometry/yaw/scale/counts/LODs
and all other scenery fields retained across 677 actors. Original {len(originals)} assets exact.
Final source HomeRootContacts02Final.blend saved/reopened SHA
{source['sha256']}.
Fit-final.json rows own runtime parameters; its h214 block retains search history.
All 21 final control hashes agree with the saved native world. Seven initial and
one final Blender evaluations verify root geometry/normals; upper geometry exact.
Map saved/reopened SHA{a['map_sha256']}.
The first g7/142 fit remained visibly suspended despite query support; LOD0 did
not resolve it. Lower rock-face trial rejected. Final visible-rim-correction.json
places it on wooded soil. Largest whole-tree translation 11.15 m. 18 current native
and 9 diagnostic views reviewed. Broader eastern cliff soil/rock joins and other
awkward contacts remain unfinished; sampled fits are not blanket visual acceptance.
Editors 19504/21164 and Blender 10424/5644 CLOSED. Dispatcher restored.
Build home-root-natural-2 PASS including finalized archive integrity. Six actual
packaged scenery images inspected; runtime-aaa214-scenery-1 exited0.
Both launchers select {d['archive']}.
Package SHA{d['package_sha256']};
selector SHA{d['selectors'][0]['sha256']}.
19 unrelated files exact; closure-audit PASS. All native/build/runtime owners closed.
A PowerShell5 preflight failed before native launch; retained empty gate
build-home-root-natural-2-preflight1. PowerShell7 delivery completed successfully.
NI-AAA ACTIVE/incomplete; no wholeAAA/user/headset/performance approval. No flight.
Next: H214/NEXT-ART.md. Inspect the larger island's exposed eastern rim soil/rock
joins in root_outer_wide and root_rim, then both-island beach/water transitions.
Do not repeat bulk root fitting or prior offshore depth/optics work. Extensive
close forest exploration is outside this goal; prioritize visible landscape gaps.

'''
state.write_text(s[:start]+block+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('H213 home-root-natural-v001');end=s.index('Latest user direction NI-D15',start)
s=s[:start]+'''H214 home-root-natural-v002 is DELIVERED. Remaining 174 home root settings fitted;
96 trees move to supports and 78 retain poses. The 3,611 H213 controls remain exact.
All 3,785 have numerical fits, but the eastern rim still has visibly artificial
soil/rock joins and other awkward contacts; do not claim blanket visual acceptance.
Eighteen current native and six actual packaged views reviewed. Both launchers
select home-root-natural-2; all owners closed and closure audit PASS.
Final source is HomeRootContacts02Final.blend + fit-final.json. Lower rock-face
trial rejected; visible-rim-correction.json owns g7/142. See H214/NEXT-ART.md.
Next: larger-island eastern rim joins, then both-island beach/water transitions.
Do not repeat completed bulk root fitting or make deep forest detail the priority.

'''+s[end:];s=s.replace('H213/NEXT-ART.md owns the remaining art priorities.','H214/NEXT-ART.md owns the remaining art priorities.');p.write_text(s,encoding='utf-8')
print('Delivered stage and exact next art queue checkpointed')
