from pathlib import Path
import json,sys
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');final='--delivered' in sys.argv
status='DELIVERED' if final else 'SAVED; PACKAGE IN PROGRESS'
block=f'''**AAA213 {status} — natural home tree bases.**
Previous turn PROGRESS:7a1cb326887eb7a09244826f304cbebef9ce6734.
H213=artifacts/islands/island_02/home-root-natural-v001 (D-backed).
Pale angular tree feet are scanned soil skirts. Blender fits3611of3785home roots
to9actual terrain meshes;174difficult supports/slopes remain unchanged.122fits
also narrow the low root region. Original displacement bounds retained.
Source HomeRootContacts01.blend saved/reopened SHA
7b74e82c0d2983ec711b819edbd7e070b49aa86a0c53c5e33a67fc0baa45fb19.
Seven source evaluations agree with native root deformation/normals; geometry at
local65cm and above exact. Only custom data on21tree groups changes among677actors.
All poses/crowns/materials/distance levels/other scenery exact. No new native assets.
Map saved/reopened SHA{saved['map_sha256']}.
Twelve current native views inspected. Reviewed beach and foreground woodland
platforms gone; unresolved pale bases remain deeper in the glade. All original
native mesh/material packages exact. Editors16964/8796 and Blender20092 CLOSED.
Dispatcher restored. Historical completed build gates retained byte-for-byte on D
at original junction paths; two relocation receipts in H213. No files deleted.
'''
if final:
 d=read(H/'delivery.json');assert read(H/'closure-audit.json')['result']=='SCOPED_DELIVERY_CLOSED'
 block+=f'''Build home-root-natural-1 PASS with full archive integrity finalized. Six actual
packaged scenery images inspected; runtime-aaa213-scenery-1 exited0. All owners closed.
Both launchers select {d['archive']}.
Package SHA{d['package_sha256']};
selector SHA{d['selectors'][0]['sha256']}.
19unrelated files and{len(read(H/'original-assets.json'))}original native assets exact. closure-audit PASS.
NI-AAA ACTIVE/incomplete. No wholeAAA/user/headset/performance approval. No flight.
Next: H213/NEXT-ART.md — inspect174unresolved root contacts individually, then
woodland floor/bark and both-island beach/water transitions. Preserve crowns and
H211/H212 seabed joins. Do not repeat the completed bulk source/native fit.

'''
else:
 block+='''Build home-root-natural-1 is the current delivery action. H212 launchers remain
selected until archive PASS and six actual packaged images reviewed. No further
Content/script/config mutations during the build. Next: prepare-runtime, launch-runtime,
finish-delivery, inspect all six PNGs, record-packaged-review, restore-build-logs,
select-delivery, audit-closure, checkpoint --delivered and scoped commit.
Goal ACTIVE/incomplete; no flight tests. Inspect build/session process ownership.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8-sig');start=s.index('**AAA213 ');end=s.index('**AAA212 ',start);p.write_text(s[:start]+block+s[end:],encoding='utf-8')
if final:
 p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8-sig');start=s.index('H212 home-water-depth-v001');end=s.index('Latest user direction',start)
 intro='''H213 home-root-natural-v001 is DELIVERED. 3,611 home tree roots now meet the actual
terrain without their old pale scanned-soil platforms. 174 difficult supports remain
unchanged and need individual inspection. Twelve native and six actual packaged
scenery images reviewed. Both launchers select home-root-natural-1; all owners
closed; closure audit PASS. Read H213/NEXT-ART.md and current GAME-STATE.
Next: remaining root contacts, woodland ground/bark, then beach/water transitions.

'''
 s=s[:start]+intro+s[end:];s=s.replace('H212/NEXT-ART.md owns remaining art priorities and home root skirts. H212 repaired','H213/NEXT-ART.md owns the remaining art priorities. H212 repaired');p.write_text(s,encoding='utf-8')
print('Checkpoint:',status)
