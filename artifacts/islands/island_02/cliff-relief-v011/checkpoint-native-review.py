"""Checkpoint native evidence only after exact world/package restoration and shutdown."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa03-cliff-relief-native-11';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');O=R/'docs/audits/new-island/2026-09-16-joined-cliff-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='4c55e728ef03cc20f12e1f82d0fc110fcbd73890'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R)
live=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"@{ owners=@(Get-Process -Name 'UnrealEditor*',blender,'SeaplaneVR*' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName); listeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue | Select-Object LocalPort,OwningProcess) } | ConvertTo-Json -Depth 4"],text=True));assert not live['owners'] and not live['listeners']
assert read(C/'package-current.json')['result']=='CURRENT_REVIEW_PACKAGE_STILL_EXACT'
assert read(Path('D:/SeaplaneVR-Authoring/new-island/native/aaa03-relief11-editor-close-1/result.json'))['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
removed=read(B/'aaa03-relief11-archive-remove-1/result.json');assert removed['result']=='TRIAL_ARCHIVED_COMPLETE_PACKAGE_SET_RESTORED'
for row in read(C.parent/'new-island-v35-c26-review-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256'],row
for row in read(C/'selectors-unchanged.json'):assert sha(Path(row['path']))==row['sha256']
review=read(O/'visual-review.json');assert len(review['images'])==8 and len(review['motion']['viewed'])==3 and review['retained'] is False
assert sha(H/'DriftwoodCove_CliffRelief.blend')==review['source_sha256']
for record in read(H/'native-packages/manifest.json')['packages'].values():assert sha(H/'native-packages'/record['archive'])==record['sha256']
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**Current continuation / AAA-03 joined cliff source ready for native comparison.**');b=t.index('**Previous continuation / AAA-03 matched internal closure;',a)
t=t[:a]+'''**Current continuation / AAA-03 joined cliff native review complete; V35/c26 canonical.**
Previous goal turn4c55e728 is PROGRESS:35scoped files/10LFS objects verified. Fresh
owners/listeners empty; compactref6 and V10 native detail re-viewed. The self-imposed
dependency on the pending package startup was removed safely: native V11 review used
six new saved packages in a temporary namespace, followed by full world restoration,
verified archival outside Content, removal of only those new unbound assets through
Unreal MCP, and strict revalidation of the original build. The user-readiness question
remains pending; no new response, blind startup retry or package-selection change.
Unreal20276/controller aaa03-cliff-relief-native-11 completed loopback discovery,
INSPECT/IMPORT/APPLY/CHECK and eight fresh matched detail/flank/wide/join captures.
All eight actually viewed. Native/source geometry matches;48contacts (see audit for
maximum error),7route sweeps,822plants/roots,static jetty contacts,529homeactors and
1697protected packages pass. Editor jetty water_valid=false is not a dynamic-water pass.
V11 source894ca10cdeaa90217132bf5f5e092668bd30e2d2ed22dca5589819d2979d0405 is unchanged.
It has228458triangles across two closed solids,280matching shared boundary edges and
8228matched opposite cap faces. All822plants/840poses and both external pilot caps exact.
The inspected middle-height join loses the old untouched strip with no obvious open
crack. Triangular breakup is reduced, but broad smooth faces, repeated dark slits,
perimeter fragments and soft/pitted geology remain visibly unlike the references.
Decision PRESERVE_JOINED_TOPOLOGY_REVISE_GEOLOGICAL_FACE_STRUCTURE; no canonical rollout.
Paired six-stage desktop GPU deltas are -0.0545/+0.0454/+0.05885ms flank and
+0.11115/+0.16795/+0.2129ms wide. Candidate GPU medians10.9781/11.008/10.94475ms flank,
10.56655/10.6158/10.629ms wide. Both mesh sets loaded: near-zero memory-counter changes
do not establish zero added resident memory.54sparse native frames captured on26m path;
000/027/053 viewed. Smooth faces/dark pockets persist with perspective; no obvious opening
in the viewed area. Not continuous video, stereo, played arrival or native90 evidence.
Diagnostics restore camera/CVars/world/dirty set/package bytes. Full canonical world
restored; six trial packages archived at cliff-relief-v011/native-packages then removed
after verifying no external package references. All2778prior packages exactly restored.
Unreal20276 closed normally. Clean close receipt,LogExit and fresh empty owners/listeners
verified. Expected MCP close ReadError independently verified; no retry or active callback.
Strict complete source/cooked/staged/archive verification of review build1 passes again.
Both public selectors stilloldlagoon-ripples1-1. Seven unrelated tracked edits byte-exact.
Next art step: retain V11's joined boundary/cap/refinement method, replace the exposed-face
field with shared angular fracture planes and correlated bedding defining larger stone
faces, then subordinate weathering to those forms. Avoid another independent short-front
noise tweak or outlined masonry cells. Judge the same native views and moving samples
before full-wall propagation. The scoped review/archive/restore workflow allows further
native trials without invalidating the existing package; no user/device input is needed
for this independent art work. When the user is ready, use reserved startup ID
new-island-v35-c26-review-2 on the existing package, inspect its actual screenshot, and
switch/archive launchers only on PASS. Full NI-AAA, final user review and delivery remain open.
[Eight matched views, motion samples and evidence](../audits/new-island/2026-09-16-joined-cliff-review/README.md).

'''+t[b:];state.write_text(t)
p=H/'README.md';t=p.read_text();a=t.index('## Review still required')
p.write_text(t[:a]+'''## Native review completed; art remains unfinished

The native trial inspected eight matched detail/flank/wide/join views and three selected
frames from a54-frame sparse camera path. Native geometry,48contacts,seven routes,
822plants and home preservation pass. The old internal strip is substantially removed,
but broad smooth faces and repeated dark slits remain unlike the reference limestone.
Keep the joined topology method and revise the exposed-face model before full-wall work.
The complete findings, cost evidence and limitations are in
`docs/audits/new-island/2026-09-16-joined-cliff-review/README.md`.

All six trial packages were saved, archived under native-packages, then removed through
Unreal MCP after exact canonical-world restoration and external-reference checks. All
2778 previous packages are byte-exact; the existing review build passes its complete
source/cook/staged/archive correspondence check again. This permits independent native
art reviews while its separate foreground startup check awaits user readiness. Neither
the canonical island nor either public launcher has been switched to this candidate.

The full NI-AAA goal remains active. No final visual, played-arrival, headset or startup
acceptance is claimed. The next source must emphasize angular connected rock faces and
correlated bedding, with small weathering subordinate to those forms.
''')
raw={}
for p in C.iterdir():
    if p.is_file() and not p.name.startswith('checkpoint-') and p.name not in ('staged-paths.json','verify-checkpoint.py'):raw['controller/'+p.name]=p
for folder in B.glob('aaa03-relief11-*'):
    for p in folder.rglob('*'):
        if p.is_file():raw['native/'+folder.name+'/'+p.relative_to(folder).as_posix()]=p
close=Path('D:/SeaplaneVR-Authoring/new-island/native/aaa03-relief11-editor-close-1')
for p in close.iterdir():
    if p.is_file():raw['native-close/'+p.name]=p
archive=O/'raw.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in sorted(raw.items()):z.write(p,name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist())==set(raw)
    for name,p in raw.items():
        with z.open(name) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==sha(p)
historical=read(H/'evidence-manifest.json');historical['snapshot_commit']='4c55e728ef03cc20f12e1f82d0fc110fcbd73890';historical['scope']='Historical saved-source checkpoint inventory. Subsequent native review and README changes are inventoried by docs/audits/new-island/2026-09-16-joined-cliff-review/manifest.json.';write(H/'evidence-manifest.json',historical)
files={}
for folder in (H,O):
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(R).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
write(O/'manifest.json',dict(result='JOINED_CLIFF_NATIVE_REVIEW_CHECKPOINT',files=files,raw_files=len(raw),all2778_prior_packages_exact=True,all822_approved_plants_exact=True,review_build_still_current=True,boot_pass=False,canonical_rollout=False,full_AAA_complete=False))
attrs=R/'.gitattributes';t=attrs.read_text();prefix='docs/audits/new-island/2026-09-16-joined-cliff-review';assert prefix not in t
t+='\nartifacts/islands/island_02/cliff-relief-v011/native-packages/*.uasset filter=lfs diff=lfs merge=lfs -text\n'+prefix+'/** -text whitespace=cr-at-eol\n'
for pattern in ('*.png','*.zip'):t+=f'{prefix}/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
attrs.write_text(t)
paths=set(files)|{(O/'manifest.json').relative_to(R).as_posix(),'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=R,check=True);subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=R).decode().strip('\0').split('\0');assert set(staged)<=paths
write(C/'staged-paths.json',staged);print(json.dumps(dict(result='JOINED_NATIVE_REVIEW_STAGED',files=len(staged),raw_files=len(raw))))
