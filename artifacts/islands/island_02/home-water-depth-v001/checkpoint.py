from pathlib import Path
import json,re,sys
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');final='--delivered' in sys.argv
status='DELIVERED' if final else 'SAVED; PACKAGE IN PROGRESS'
block=f'''**AAA212 {status} — natural home offshore water transitions.**
Previous turn PROGRESS:83aedf32db40fa504cc316924c304ad68200390a.
H212=artifacts/islands/island_02/home-water-depth-v001 (D-backed).
The remaining sharp offshore colour polygon came from mismatched entrance/shelf
side joins. X-only taper now transitions over worldY60..75m; beyond75m both sides
and terminal edge match126shared edges/127points to7.1e-15m.3140vertices move,
max14m horizontally, minimum depth1.424m. All heights/topology/UVs and inner channel
worldY<=60m exact; OuterShelf/DeepSeabed unchanged. Three mesh bindings only among
677actors. Four distance levels and384static contacts PASS(max0.003059cm).
Source saved/reopened SHAb0bbb1cf035c7f123106e5d592004ebe5ccdeaaab9da60245a2d5c8420271f98.
Map saved/reopened SHA{saved['map_sha256']}.
Ten final native views inspected; sharp offshore polygon gone. Diagnostic atlas,
scene-depth-only, forced LOD0 and cavity bypass did not solve it; production water
unchanged. All temporary diagnostic assets discarded in Unreal, visibility restored.
H212 atlas PNG predates the final geometry and is NOT a production input.
Editors15728/24216 and Blender15736 CLOSED. Dispatcher restored; OWNER=None.
'''
if final:
 d=read(H/'delivery.json');audit=read(H/'closure-audit.json');assert audit['result']=='SCOPED_DELIVERY_CLOSED'
 block+=f'''Build home-water-depth-1 PASS; full archive integrity finalized. Six actual packaged
scenery views reviewed. Runtime runtime-aaa212-scenery-1 exited0; all owners closed.
Both launchers select {d['archive']}.
Package SHA{d['package_sha256']};
selector SHA{d['selectors'][0]['sha256']}.
19unrelated files and{len(read(H/'original-assets.json'))}original assets exact. closure-audit PASS.
NI-AAA ACTIVE/incomplete; no wholeAAA/user/headset/performance approval. No flight.
Next: H212/NEXT-ART.md — natural home tree-root bases, retaining accepted canopy.
Some inner-channel underwater shapes remain outside this offshore change. Do not
repeat completed depth/LOD/optics diagnostics or H211/H212 geometry joins.

'''
else:
 block+='''Build home-water-depth-1 is running. H211 package/selectors remain current until
native build/final archive PASS, six actual packaged views reviewed and selection.
Next: finish H212 package delivery; run prepare-runtime, launch-runtime, finish-delivery,
inspect all delivered PNGs, record packaged review, restore19unrelated hashes,
select both launchers, closure audit, checkpoint --delivered and scoped commit.
No further asset mutations during build. Goal ACTIVE/incomplete. No flight testing.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8-sig');start=s.index('**AAA212 ');end=s.index('**AAA211 ',start);p.write_text(s[:start]+block+s[end:],encoding='utf-8')
if final:
 p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8-sig');start=s.index('H211 home-seabed-v001');end=s.index('Latest user direction',start)
 intro='''H212 home-water-depth-v001 is DELIVERED. The home offshore entrance sides now join
the shelf exactly, removing the broad sharp underwater colour polygon. Ten native
and six actual packaged scenery views reviewed. Both launchers select home-water-depth-1;
all owners closed; closure audit PASS. Read H212/NEXT-ART.md and current GAME-STATE.
Next priority: natural home tree-root bases and ground contact, retaining accepted canopy.

'''
 s=s[:start]+intro+s[end:];s=s.replace('H211/NEXT-ART.md owns the remaining underwater colour facets and home root skirts;','H212/NEXT-ART.md supersedes H211 for remaining art priorities and home root skirts;');p.write_text(s,encoding='utf-8')
print('Checkpoint:',status)
