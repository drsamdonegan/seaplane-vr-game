"""Persist the reviewed source candidate; never promote or change runtime selectors."""
from pathlib import Path
import json, hashlib, shutil
H=Path(__file__).parent; R=H.parents[3]
A=R/'docs/audits/new-island/2026-09-22-beach-limestone'
N=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v): p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
A.mkdir(exist_ok=True)
reviewed=[('aaa100-beach-original-1','beach_detail.png'),('aaa100-beach-candidate-1','beach_detail.png'),('aaa100-beach-candidate-2','beach_detail.png'),('aaa100-beach-no-ao-2','beach_detail.png'),('aaa100-combined-beach-1','beach_detail.png'),('aaa100-combined-close-1','pebble_close.png'),('aaa100-original-close-1','pebble_close.png'),('aaa100-combined-shore-1','shore.png'),('aaa100-fresh-close-4','pebble_close.png')]
reviewed += [('aaa100-pebble-motion-1',f'native-{i:03}.png') for i in (3,21,40)]
images=[]
for folder,name in reviewed:
    src=N/folder/name; dest=A/(folder+'-'+name); shutil.copy2(src,dest)
    images.append(dict(source=str(src),audit=dest.relative_to(R).as_posix(),sha256=sha(src),actually_inspected=True))
write(H/'visual-review.json',dict(result='RETAIN_SCANNED_GEOMETRY_WITH_MATCHING_CONTACT_FOR_INTEGRATION',images=images,reference='docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg',findings=['Scanned silhouettes are more varied and weathered than the original rounded stones. One original rounded prototype remains.','Rebuilt contact atlas removes old mismatched dark halos while retaining ground contact.','Fresh editor19292 close view matches the reviewed candidate.','Motion frames003/021/040 show coherent ground contact and stable stone shapes; only these three of42 captured frames were actually inspected.','Shore composition, short barrel jetty and reflected cliff light remain intact.','Sparse repetitive grass and fine grass aliasing remain visible; this narrow stone pass does not resolve whole beach quality.'],rejected=['Candidate01 planar-cut stone caps look artificial.','No-contact diagnostic ground is never a shipping material.'],production_promoted=False,whole_goal_accepted=False))
packages=[]
for row in read(H/'import02-proof.json')['meshes']:
    p=R/'unreal/SeaplaneVR/Content'/(row['mesh'].split('.')[0].removeprefix('/Game/')+'.uasset')
    packages.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p)))
packages+=read(H/'contact-candidate.json')['packages']
write(H/'candidate.json',dict(result='SAVED_FRESH_VERIFIED_CANDIDATE',packages=packages,scope='Four dry-beach HISM mesh references plus terrain material slots1 and3.1855 instance poses,625actor world otherwise exact. Preview overrides were restored; production map unchanged.',source='BeachLimestone02.blend',source_sha256=sha(H/'BeachLimestone02.blend'),contact_source='BeachContactScanned02.blend',contact_source_sha256=sha(H/'BeachContactScanned02.blend'),fresh_editor_pid=19292,production_promoted=False,whole_goal_accepted=False))
raw=[]
for root in (N,R/'gates/mcp'):
    for folder in sorted(root.glob('aaa100-*')):
        if folder.is_dir():
            for p in sorted(folder.rglob('*')):
                if p.is_file(): raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
reject=H/'DriftwoodCove_BeachLimestone01.blend'
raw.append(dict(path=str(reject),bytes=reject.stat().st_size,sha256=sha(reject),scope='Rejected full-master duplicate retained on D only; excluded from scoped Git checkpoint. Reproduction code and export proofs retained.'))
write(H/'raw-evidence.json',dict(files=raw,scope='Includes unsuccessful and partial operations as well as successes. No failed receipt erased.'))
note='''**AAA100 — natural beach stone candidate saved and freshly reviewed; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: AAA99 delivered shoreline-aware reflected light, checkpoint241043af.
H100=artifacts/islands/island_02/beach-limestone-v001. Three prototypes now use existing
CC0 boulder_01 scanned outlines, fitted to original bounds; one rounded prototype retained.
672/924/924/924triangles. All1855 placements and6654 other Blender master objects preserved.
BeachLimestone02.blend6c29c14a is a107KB supplementary library, not a master reimport.
The existing24cm limestone material/palette is retained. Planar-cut candidate01 was rejected.

Old AO halos were causally isolated by a temporary no-AO diagnostic. Matching4096x2048
CUDA contact bake now uses the new1855 casters and exact receiver mesh/UV. Contact source
807135ab/texturec6801e79; native material graph34d10774 has only the connected atlas changed.
2671pixel/357vertex instructions,10samplers unchanged; zero material compile errors.
The no-AO diagnostic remains unassigned. Never promote it or rejected candidate01.

Combined candidate02 plus contact was actually reviewed at beach detail, close and shore.
42 moving native frames retained;003/021/040 inspected. Fresh editor19292 verified all four
render buffers (exact triangles/positions, normal error<.355degrees), contact graph/packages
and a fresh actual close view. Both625actor previews restored and editors closed.
ABAB600frames each GPU medians7.13570/7.10095/7.21055/7.16440ms, paired-.03475/-.04615ms.
No meaningful measured cost increase; no speedup or90Hz/VR claim. Raw first-phase70.0277ms
frame maximum retained. Raw timing receipt says four references, but executed helper and
summary confirm the actual tested scope was four mesh plus two ground-material references.

Production map2134beaf/BuiltData148e438f and both new-island-beach-light-1 launchers remain
unchanged. This candidate is NOT integrated or packaged. All authoring owners released.
Next: integrate the seven saved candidate assets with exactly those six overrides, save,
fresh-review, then build/package and verify source/cook/archive dependency closure plus
actual runtime beach views before switching launchers. Reuse candidate.json and full-world
comparison; do not repeat existing imports or Blender bakes. Maintain rollback and all
accepted cliffs, caustics,1757plants,15giant rocks,18.5m jetty,home and gameplay.

After delivery, continue coherent beach/shore vegetation composition and material grading.
Sparse grass remains; NI-V56-BED-01 entrance contrast, initial streaming, played arrival/
taxi/escape, stereo90Hz and user visual acceptance remain open. Full AAA01..08 stays active.
See H100/AUTHORING.md and docs/audits/new-island/2026-09-22-beach-limestone/.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA100 beach limestone study

The original low rounded stones looked repetitive at walking height. Source02 reuses the
existing CC0 PolyHaven boulder_01 scan LOD3, rotates and fits three copies to the old prototype
bounds, retaining one original rounded variant. The original master remains authoritative
for1855 placements and all6654 protected objects. See source02-manifest and provenance in
artifacts/environment/polyhaven-source/boulder_01/provenance.json. No new download was used.

Author through source-scan.py and official Blender MCP only. The supplementary four-object
library is BeachLimestone02.blend. Source01 clipped planes are rejected; its393MB full-master
duplicate remains only in the D-backed raw folder, with hash in raw-evidence.json. Native
V1Trial meshes and the no-contact diagnostic are unassigned. These are not integration inputs.

Geometry changed contact footprints. The no-AO diagnostic proved stale old atlas halos;
contact-bake.py rebuilt the atlas with unchanged receiver/UV,32samples,seed4101,AOdistance.30m.
Source-to-bake pose matrix drift<=3.577e-7 is pre-existing Blender serialization (exact
translations), documented in bake-pose-diagnosis. Within the loaded bake every pose stayed
exact. The new material copies the old graph and parameters, replacing only TextureSample_14.

Failure history retained: a low contact-ray start also missed on original geometry, fixed
with the previously established5m probe; scalar setter returned false after applying0,
confirmed by readback and narrowly saved; one ground-inspection raced an unfinished host
edit; verification hit a Path/string output-filename bug after read-only checks and was
fixed with parentheses. No failed receipt is treated as a passing result or deleted.

Native operations use serial Unreal MCP via BEACH_LIMESTONE1_ routing. For fresh review:
launch-owned.ps1 with a fresh numbered owner, discover/describe NewIslandTools, OPEN,
VERIFY_CANDIDATE, SELECT_COMBINED, VIEW_PEBBLE_CLOSE, inspect actual pixels, CLOSE.
Existing source/import/bake operations are completed and must not be repeated blindly.
No new toolset/C++/Blueprint was added. No promotion operation exists in this study helper.

visual-review.json lists the12 actually inspected native images. It does not claim all42
motion frames were inspected. performance-summary.json measures combined geometry/contact,
despite the raw perf helper receipt's old four-reference scope text; executed-helper.py
records the actual select_pair operation. CPU/GPU tails are retained. Desktop diagnostics
do not establish stereo performance, played arrival or full AAA acceptance.

candidate.json contains the seven integration assets and their exact bytes. Production and
launchers remain AAA99. Use RESUME.md for the next stage and preservation.json for protected
content. This is a source/art candidate checkpoint, not delivery of a changed playable map.
''',encoding='utf-8')
(A/'README.md').write_text(note+'\nOnly the twelve images listed in visual-review.json were actually inspected in this study.\n',encoding='utf-8')
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8')
start=s.index('**AAA100 LIVE');end=s.index('**AAA99 —',start)
s=s[:start]+note+'\n'+s[end:]
s=s.replace('**NI-AAA priority: AAA99 shoreline-aware cliff light delivered.**','**NI-AAA priority: integrate freshly reviewed AAA100 beach stones and matching contact.**',1)
state.write_text(s,encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA99 —');p.write_text(s[:i]+note+'\n'+s[i:],encoding='utf-8')
attrs=R/'.gitattributes';s=attrs.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/beach-limestone-v001/*.gz','artifacts/islands/island_02/beach-limestone-v001/*.csv','artifacts/islands/island_02/beach-limestone-v001/*.png','artifacts/islands/island_02/beach-limestone-v001/*.npz','docs/audits/new-island/2026-09-22-beach-limestone/*.png'):
    line=pattern+' filter=lfs diff=lfs merge=lfs -text'
    if line not in s:s+='\n'+line+'\n'
attrs.write_text(s,encoding='utf-8')
previous=(H.with_name('beach-light-delivery-v001')/'verify-preservation.py').read_text()
previous=previous.replace("'aaa98-beach-light-checkpoint/head-verified.json'):","'aaa98-beach-light-checkpoint/head-verified.json','aaa99-beach-light-delivery-checkpoint/head-verified.json'):")
(H/'verify-preservation.py').write_text(previous,encoding='utf-8')
print('Recorded reviewed candidate, raw evidence, resume queue and scoped preservation verifier.')
