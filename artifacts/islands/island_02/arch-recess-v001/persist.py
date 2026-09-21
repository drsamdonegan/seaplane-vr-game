"""Persist a rejected source/native experiment without changing production."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
prior=H.with_name('coast-substrate-v001')
s=(prior/'finalize.py').read_text(encoding='utf-8').replace('AAA77','AAA78').replace('aaa77','aaa78').replace('coast-substrate','arch-recess').replace('COAST_SUBSTRATE','ARCH_RECESS')
s=s.replace("assert read(H/'asset-verification-1856.json')['packages']==read(H/'asset-verification-23520.json')['packages']==read(H/'asset-hashes.json')", "assert read(H/'asset-verification-14368.json')['asset']==read(H/'asset-verification-5104.json')['asset']==read(H/'asset-hash.json')\nassert read(H/'water-verification-14368.json')['assets']==read(H/'water-verification-5104.json')['assets']==read(H/'water-hashes.json')")
s=s.replace('assert len(viewed)==10','assert len(viewed)==6')
s='\n'.join(line for line in s.splitlines() if "arch-sections.png" not in line)+'\n'
s=s.replace("base.glob('aaa78-arch-recess-native-*' if prefix=='control' else 'aaa78-*')", "base.glob('aaa78-arch-recess-*' if prefix=='control' else 'aaa78-*')")
s=s.replace("for row in entries:assert hashlib.sha256(z.read(row['file'])).hexdigest()==row['sha256']", "for row in entries:\n  with z.open(row['file']) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']")
(H/'finalize.py').write_text(s)
s=(prior/'checkpoint.py').read_text(encoding='utf-8').replace('aaa77','aaa78').replace('coast-substrate','arch-recess').replace('COAST_SUBSTRATE','ARCH_RECESS').replace('CoastSubstrate_V1Trial','ArchRecess_V1Trial')
s=s.replace("assert read(H/'asset-verification-1856.json')['packages']==read(H/'asset-hashes.json')", "assert read(H/'asset-verification-14368.json')['asset']==read(H/'asset-hash.json')\nassert read(H/'water-verification-14368.json')['assets']==read(H/'water-hashes.json')")
s=s.replace("'.csv','.npz','.png'", "'.csv','.npz','.png','.gz','.blend','.fbx'")
s=s.replace('Isolate submerged arch corners and preserve guarded recess proposal','Retain tested arch recess without promoting insufficient visual change')
# Existing dispatcher and attributes may have changed; stage only actual changes.
s=s.replace("names=sorted(p.relative_to(R).as_posix() for p in paths)", "names=sorted(p.relative_to(R).as_posix() for p in paths)")
(H/'checkpoint.py').write_text(s)
state='''**AAA78 — arch recess authored and tested; rejected for production. NI-AAA ACTIVE.**
Blender17608 saved/reopened a new ArchRecess01 source from the guarded AAA77
proposal. 1188 vertices/2753 faces move laterally at most1.199573m; protected
above-water faces, Z/topology/roles and8508 other objects remain exact. Serial
Unreal5104 imported the terrain and paired bathymetry; fresh14368 verified all
four saved native packages. Both restored the exact607-actor production world
and closed. All owners/listeners released. No production map/package changes.

Native position/UV/section/color fidelity passed; packed normals max.3891deg.
45 protected collision rays remain exact;8 changed shallow rays match source.
Six center/entrance/water-hidden stills show insufficient visible improvement:
the diagonal entrance boundary and pillar-aligned turquoise region remain.
Most displacement is around14m deep; shallow clearance gains max2.247cm.
Only21 combined atlas depth pixels and3 encoded pixels change. Do NOT promote
this candidate as a seam fix. No new motion/performance/played acceptance.

541 protected pin rows,31external files,19unrelated files and both selectors
remain exact. Production map8efd4147 and integrated-2 package stay selected.
User jetty request is already delivered:37m to18.5m,82split/uneven boards;
do not halve again. No C++/Blueprint change; combat remains unrelated work.
Evidence: artifacts/islands/island_02/arch-recess-v001/AUTHORING.md and
docs/audits/new-island/2026-09-21-arch-recess. Initial launch inventory carries
stale AAA77 metadata; baseline.json parentcab2c802 is authoritative; fresh
launch metadata is corrected. This pass narrows a failed geometry hypothesis,
not a delivered visual improvement or final AAA acceptance.

**Next:** identify the actual visible seam with native viewport pixels and
screen-to-world traces before more geometry changes. Editor viewport aspect
differs from1280x900 high-res captures; do not assume matching projection.
Separate water optics from visible substrate faces. Do not repeat the deep
corner recess just because technical checks pass. Keep accepted above-water
cliffs and current ColumnShelf03. Close canopy, beach/camp, coastal collar,
actual arrival/taxi and final reference/stereo acceptance remain open.

'''
for name in ('GAME-STATE.md','NEW-ISLAND-PROMPT.md'):
 p=R/'docs/goals'/name;t=p.read_text(encoding='utf-8');start=t.index('**AAA77 —');end=t.index('**AAA76 —',start);p.write_text(t[:start]+state+t[end:],encoding='utf-8')
A=R/'docs/audits/new-island/2026-09-21-arch-recess'
(A/'README.md').write_text((H/'AUTHORING.md').read_text(encoding='utf-8')+'\nNative verification owners:5104 and14368. Both closed after exact production\nrestoration. Source owner17608 closed. See preservation.json and raw archive.\n')
p=R/'.gitattributes';t=p.read_text(encoding='utf-8');t+='\n# AAA78 rejected arch recess source and native evidence\n'
for folder,exts in [('artifacts/islands/island_02/arch-recess-v001',['npz','png','gz']),('docs/audits/new-island/2026-09-21-arch-recess',['png','zip'])]:
 for ext in exts:t+=f'{folder}/*.{ext} filter=lfs diff=lfs merge=lfs -text\n'
p.write_text(t)
print('Persistence scripts and current state written; final verification pending.')
