"""Preserve a rejected art experiment, its evidence, and a clean playable baseline."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent
C=R/'gates/mcp/aaa03-cliff-relief-native-12';BC=R/'gates/mcp/aaa03-cliff-relief-source-12'
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');O=R/'docs/audits/new-island/2026-09-16-angular-cliff-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='f56a624312192b2bd963699f46aeeaadb810c2c6'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R)
live=read(C/'closed-readback.json');assert not live['owners'] and not live['listeners']
assert read(C/'package-current.json')['result']=='CURRENT_REVIEW_PACKAGE_STILL_EXACT'
close=Path('D:/SeaplaneVR-Authoring/new-island/native/aaa03-relief12-editor-close-1')
assert read(close/'result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
assert read(BC/'close-result.json')['structuredContent']['result']['result']=='CLEAN_ANGULAR_CLIFF_SOURCE_CLOSE'
for row in read(C.parent/'new-island-v35-c26-review-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256']
selectors=read(C.with_name('aaa03-cliff-relief-native-11')/'selectors-unchanged.json')
for row in selectors:
    assert sha(Path(row['path']))==row['sha256']
    assert read(Path(row['path']))['packaged_build']==row['packaged_build']
write(C/'selectors-unchanged.json',selectors)
review=read(O/'visual-review.json');assert len(review['images'])==8 and len(review['motion']['viewed'])==3 and not review['retained']
assert sha(S/'DriftwoodCove_CliffRelief.blend')==review['source_sha256']
assert review['restoration']['all_previous_packages_exact']==2778
for record in read(S/'native-packages/manifest.json')['packages'].values():assert sha(S/'native-packages'/record['archive'])==record['sha256']
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**Current continuation / AAA-03 joined cliff native review complete; V35/c26 canonical.**');b=t.index('**Previous continuation / AAA-03 matched internal closure;',a)
t=t[:a]+'''**Current continuation / AAA-03 angular plane trial reviewed and rejected; V35/c26 canonical.**
Previous goal turnf56a6243 is PROGRESS:52scoped files/18LFSobjects verified. Fresh
owners/listeners empty; compactref6 and V11 detail/join re-viewed. V12 preserves the
joined topology method but replaces independent bed-front jitter with continuous shared
fracture planes spanning several correlated beds, without cell offsets or additive pits.
Source: cliff-relief-v012/DriftwoodCove_CliffRelief.blend SHA
19c5560dade4d8890e8f92116aba55fa9740e8671f7d0f8f78dce4ae0fcf64bd.
Blender11892/controller aaa03-cliff-relief-source-12 saved/reopened exact, then closed
cleanly. Two closed consistently wound positive-volume solids,170736triangles total,
262exact shared perimeter edges and8202identical opposite-wound cap faces. All822plants,
840poses,838other objects, external caps, originalZ and below3m remain exact. Maximum
displacement2.145291m. Finite edge errors0.032949/0.033016m are not global or2cm passes.
BVH screen zero nonadjacent candidates after neighbour exclusions, zero narrow-phase
tests; not a global intersection theorem. BothFBX exported with47visible source rays.
Unreal15640/controller aaa03-cliff-relief-native-12 completed fresh discovery,
INSPECT/IMPORT/APPLY/CHECK. Native/source geometry matches exactly.47contacts pass
(max0.001843cm),7routes,822plants/roots,static jetty contacts,529homeactors and
1697protected packages pass. Editor water_valid=false is not dynamic-water acceptance.
All eight fresh matched detail/flank/wide/join captures actually viewed. V12 removes
most repeated slits but becomes too smooth/homogeneous; bedding reads mainly as texture,
macro face orientation/relief too weak. No visible open crack at inspected shared join.
Unchanged low band/external ends remain jagged. Decision REJECT_SHALLOW_FACE_MODEL;
no rollout.53sparse motion frames along26m path;000/026/052 viewed and confirm weak
relief. Not continuous video, gameplay, stereo or90Hz evidence. New paired GPU tests
deferred because the art comparison already fails; V11 timings do not apply toV12.
Motion callback completed and restored camera/CVars/world/dirty set/package bytes.
Canonical world then exactly restored; six new saved trial packages archived outside
Content, checked for no external references, removed through Unreal MCP. All2778prior
Content packages byte-exact. Unreal15640 closed normally; clean receipt,LogExit and
empty fresh owner/listener readback verified. MCP close ReadError independently
resolved by those receipts; do not retry close. Strict current review package source,
cooked/staged/archive verification PASS again. Both public selectors remain old
lagoon-ripples1-1; seven unrelated tracked edits byte-exact.
Next art step: retain shared joins/caps but author visibly projecting ledges and distinct
face orientations. V12bed projection0.24–0.55m is further weakened by exposure/transition;
increase effective relief and steepen the face/ledge cross-section, with coherent beds
and varied terminations. Inspect actual geometry cross-sections and face angles before
the next native pilot; do not merely add noise or repeat independent front offsets.
Recompare these cameras before any full-wall propagation. Native trials may use the
proved archive/remove workflow without invalidating the existing package. No user or
device input is needed for this independent art work. The separate foreground-startup
readiness question remains unanswered: reuse reserved new-island-v35-c26-review-2 only
when ready, inspect actual screenshot and select/archive launchers only on PASS.
Full NI-AAA, user review, played arrival and final delivery remain open.
[Eight matched views, motion samples and next action](../audits/new-island/2026-09-16-angular-cliff-review/README.md).
V11 findings remain in [the joined review](../audits/new-island/2026-09-16-joined-cliff-review/README.md).

'''+t[b:];state.write_text(t)
p=S/'README.md';t=p.read_text();a=t.index('## Native review in progress')
p.write_text(t[:a]+'''## Native review completed; candidate rejected

Eight matched before/after stills and frames000/026/052 from53sparse motion captures
were inspected. Most repeated slit-like pockets disappear, but the wall becomes too
smooth, with shallow bedding and weak broad face orientations. This is not suitable
for full-wall rollout. Keep the joined topology, increase effective ledge depth and
distinct face orientations, and inspect cross-sections before the next native trial.

Native/source geometry agrees exactly.47contacts,7routes,822plants,static jetty contacts,
529homeactors and1697protected packages pass. Maximum contact error0.001843cm. Dynamic
water/jetty behaviour, gameplay and headset performance were not tested. GPU benchmarks
were deferred because the visible candidate already fails the art comparison.

Six saved trial packages were archived under native-packages, checked for external
references and removed through Unreal MCP after exact canonical-world restoration.
All2778previous packages are byte-exact. Blender11892 and Unreal15640 closed normally;
fresh owner/listener checks are empty. The complete existing review package revalidates
as current; public selectors remain unchanged pending the user's foreground startup.

Full comparisons, findings and limits:
docs/audits/new-island/2026-09-16-angular-cliff-review/README.md.
The NI-AAA goal remains active. No canonical rollout or final art acceptance is claimed.
''')
raw={'preparation/prepare-cliff-relief-v012.py':R/'gates/mcp/prepare-cliff-relief-v012.py'}
for prefix,folder in [('source-controller',BC),('native-controller',C)]:
    for p in folder.iterdir():
        if p.is_file() and p.name not in ('staged-paths.json','verify-checkpoint.py') and not p.name.startswith('checkpoint-'):raw[prefix+'/'+p.name]=p
for folder in B.glob('aaa03-relief12-*'):
    for p in folder.rglob('*'):
        if p.is_file():raw['native/'+folder.name+'/'+p.relative_to(folder).as_posix()]=p
for p in close.iterdir():
    if p.is_file():raw['native-close/'+p.name]=p
archive=O/'raw.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in sorted(raw.items()):z.write(p,name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist())==set(raw)
    for name,p in raw.items():
        with z.open(name) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==sha(p)
files={}
for folder in (S,O):
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(R).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
write(O/'manifest.json',dict(result='ANGULAR_CLIFF_NATIVE_REVIEW_CHECKPOINT',files=files,raw_files=len(raw),all2778_prior_packages_exact=True,all822_approved_plants_exact=True,review_build_still_current=True,boot_pass=False,canonical_rollout=False,full_AAA_complete=False))
attrs=R/'.gitattributes';t=attrs.read_text();prefix='artifacts/islands/island_02/cliff-relief-v012';audit='docs/audits/new-island/2026-09-16-angular-cliff-review';assert prefix not in t and audit not in t
t+=f'\n{prefix}/** -text whitespace=cr-at-eol\n'
for pattern in ('*.blend','*.fbx','*.npz','*.zip','*.uasset','native-expectations.json','source-before.json','source-readback.json'):t+=f'{prefix}/**/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
t+=f'{audit}/** -text whitespace=cr-at-eol\n'
for pattern in ('*.png','*.zip'):t+=f'{audit}/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
attrs.write_text(t)
paths=set(files)|{(O/'manifest.json').relative_to(R).as_posix(),'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=R,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=R).decode().strip('\0').split('\0');assert set(staged)==paths
write(C/'staged-paths.json',staged);print(json.dumps(dict(result='ANGULAR_CLIFF_REVIEW_STAGED',files=len(staged),raw_files=len(raw))))
