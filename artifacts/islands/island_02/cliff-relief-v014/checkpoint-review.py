"""Archive the metric diagnosis and rejected native field without changing production."""
from pathlib import Path
import ast, hashlib, json, subprocess, zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;P=S.with_name('cliff-relief-v013')
C=R/'gates/mcp/aaa03-cliff-relief-native-14';BC=R/'gates/mcp/aaa03-cliff-relief-source-13'
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');O=R/'docs/audits/new-island/2026-09-16-physical-cliff-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='ea8ed6e5b68095b72ec0bbc52d3486503e157b8c'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R)
live=read(C/'closed-readback.json');assert not live['owners'] and not live['listeners']
assert read(C/'package-current.json')['result']=='CURRENT_REVIEW_PACKAGE_STILL_EXACT'
close=Path('D:/SeaplaneVR-Authoring/new-island/native/aaa03-relief14-editor-close-1')
assert read(close/'result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
assert read(BC/'close-result.json')['structuredContent']['result']['result']=='CLEAN_METRIC_CLIFF_SOURCE_CLOSE'
for row in read(C.parent/'new-island-v35-c26-review-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256']
selectors=read(C.with_name('aaa03-cliff-relief-native-12')/'selectors-unchanged.json')
for row in selectors:
    assert sha(Path(row['path']))==row['sha256']
    assert read(Path(row['path']))['packaged_build']==row['packaged_build']
write(C/'selectors-unchanged.json',selectors)
review=read(O/'visual-review.json');assert len(review['images'])==8 and len(review['motion']['viewed'])==3 and not review['retained']
assert sha(S/'DriftwoodCove_CliffRelief.blend')==review['source_sha256']
assert sha(P/'DriftwoodCove_CliffRelief.blend')=='cb7a617f03575b812b1bd59b6dbea97a9c4c75bd5d397f1bf800ccf8c531b196'
assert review['restoration']['all_previous_packages_exact']==2778
for record in read(S/'native-packages/manifest.json')['packages'].values():assert sha(S/'native-packages'/record['archive'])==record['sha256']

state=R/'docs/goals/GAME-STATE.md';t=state.read_text(encoding='utf-8')
a=t.index('**Current continuation / AAA-03 physical relief correction in progress; V35/c26 canonical.**')
b=t.index('**Previous continuation / AAA-03 matched internal closure;',a)
t=t[:a]+'''**Current continuation / AAA-03 physical-depth trial reviewed; V35/c26 canonical.**
Previous goal turn ea8ed6e5 is PROGRESS: 67 scoped files / 27 LFS objects verified.
All 822 approved plants / 21 prototypes remain exact; do not restart tree replacement.
Canonical V35/c26 and map cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1
are preserved. Seven unrelated tracked edits and both public selectors remain exact.
V13 source-only diagnosis (no native import) showed that the retained island composition
compresses authored radial relief: finite median normal transfer 0.314609 / 0.698445
metres per chart metre in sectors04/05. Its source is cb7a617f03575b812b1bd59b6dbea97a9c4c75bd5d397f1bf800ccf8c531b196.
V14 corrects this by solving the stable radial chart for post-composition normal depth.
Blender23272/controller aaa03-cliff-relief-source-13 saved/reopened V14 source
b8fe9c610963109afa32a980b73ad13d322603b7745213cc54bf6f164fdc55be, then closed cleanly.
Two closed positive-volume solids, 422342 triangles, 402 matching perimeter edges and
8384 identical opposite-wound cap faces. All plants, 840 poses, 838 other objects,
external caps, originalZ and geometry below3m exact. Independent saved original-vertex
depth error max0.000006031m. Finite edge errors0.123326/0.132510m are NOT global or2cm
passes. Source joins, root checks and finite geometry screen pass; no global crossing
proof. Two FBX and43 first-hit rays exported. V13/V14 cross-section chart actually viewed.
Fresh Unreal7524/controller aaa03-cliff-relief-native-14 discovery and INSPECT preceded
IMPORT/APPLY/CHECK. Both native meshes match source exactly.43contacts pass (maximum
error0.000879458cm),7route sweeps,822plants,static jetty,529homeactors/1697protected
packages pass. Editor water_valid=false is not dynamic-water/bobbing acceptance.
All eight matched detail/flank/wide/join stills actually viewed, plus frames000/026/052
from53 sparse native captures along26m. Compactref6 and V12 detail re-inspected.
V14 makes physical depth visible, but every bed becomes a long black recess separating
smooth slab faces; striping dominates even at lagoon distance. No obvious open shared
join crack in the inspected view. Untouched low geometry/external transitions unfinished.
Decision REJECT_CONTINUOUS_STRIPED_BEDDING; no rollout or new GPU benchmark. V11 timings
do not apply. Motion samples do not establish continuous video, gameplay or stereo.
Diagnosis: identical toe/lip profiles and an everywhere-positive exposure clamp prevent
bed lines from terminating. Keep the metric solver; change this visible field model.
World restored exactly. Six new saved packages archived outside Content, external
referencers checked absent, then removed through Unreal MCP. All2778 preexisting Content
packages byte-exact. Unreal7524 normal close confirmed by clean receipt, LogExit and
empty fresh owners/listeners. Close transport ReadError resolved by independent proof.
Strict full current review package source/cooked/staged/archive correspondence PASS.
Both public launchers still select lagoon-ripples1-1. No source/native owner remains.
Next independent art action: fracture-controlled finite ledge ends and groups of beds
merging into broad broken faces, with exposure able to reach zero. One continuous shared
field; no independent polygon offsets, additive slit noise or rectangular block grid.
Inspect both final-metre profiles AND a2D exposure/relief map before another native trial,
then the same four Unreal views before any full-wall rollout. Do not just increase depth
again or undo the metric correction. No user/device input is required for this art work.
Separate package startup foreground-readiness question is still unanswered; automatic
goal continuation is not readiness. Reuse reserved new-island-v35-c26-review-2 only when
ready; inspect actual startup capture and select public launchers only after PASS.
Full NI-AAA, user visual review, played arrival and final delivery remain open.
[Physical-depth comparison and next action](../audits/new-island/2026-09-16-physical-cliff-review/README.md).
[V13 diagnosis](../../artifacts/islands/island_02/cliff-relief-v013/README.md).
[V12 comparison](../audits/new-island/2026-09-16-angular-cliff-review/README.md).

'''+t[b:];state.write_text(t,encoding='utf-8')
p=S/'README.md';t=p.read_text();a=t.index('Native review in progress:')
p.write_text(t[:a]+'''## Native review completed; field rejected

Eight matched stills and frames000/026/052 of53 sparse motion captures were inspected.
Depth is now visible, but repeated continuous dark bed recesses dominate even the
lagoon-wide image. The field fails the reference comparison and is not rolled out.
Preserve the metric-depth correction; next use finite fracture-controlled ledge exposure
that can reach zero, with broad broken faces across groups of beds. Inspect a2D field
map as well as final cross-sections before the next native trial.

43contacts pass (maximum0.000879458cm),7routes,822plants,static jetty,529homeactors and
1697protected packages pass. Source/native geometry agrees exactly. No dynamic water,
gameplay, stereo or GPU performance acceptance is claimed. Source edge errors above
the0.02m target remain explicitly reported. Three motion samples are not continuous video.

Six trial assets were archived under native-packages, checked for external references
and removed through Unreal MCP after exact world restoration. All2778 old packages are
byte-exact. Blender23272 and Unreal7524 closed normally; no owners/listeners remain.
The current review package strictly revalidates. Public selectors are unchanged pending
the foreground startup check. NI-AAA remains active.

Full evidence: docs/audits/new-island/2026-09-16-physical-cliff-review/README.md.
''')
p=P/'README.md';t=p.read_text();t=t.replace('Blender23272/controller aaa03-cliff-relief-source-13 is reused\nfor V14 after opening the clean canonical c26 source. No second process was launched.','Blender23272/controller aaa03-cliff-relief-source-13 was reused\nfor V14 after opening clean canonical c26, then closed normally. No second process\nwas launched. V14 native review rejected its continuous striped bedding while retaining\nthe independently verified physical-depth correction; see the V14 README.');p.write_text(t)

raw={}
for version in ('013','014'):
    p=R/f'gates/mcp/prepare-cliff-relief-v{version}.py';raw['preparation/'+p.name]=p
for prefix,folder in [('source-controller',BC),('native-controller',C)]:
    for p in folder.iterdir():
        if p.is_file() and p.name not in ('staged-paths.json','verify-checkpoint.py') and not p.name.startswith('checkpoint-'):raw[prefix+'/'+p.name]=p
for folder in B.glob('aaa03-relief14-*'):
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
for folder in (P,S,O):
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(R).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
write(O/'manifest.json',dict(result='PHYSICAL_CLIFF_NATIVE_REVIEW_CHECKPOINT',files=files,raw_files=len(raw),all2778_prior_packages_exact=True,all822_approved_plants_exact=True,review_build_still_current=True,boot_pass=False,canonical_rollout=False,full_AAA_complete=False))
attrs=R/'.gitattributes';t=attrs.read_text()
for version in ('013','014'):
    prefix=f'artifacts/islands/island_02/cliff-relief-v{version}';assert prefix not in t
    t+=f'\n{prefix}/** -text whitespace=cr-at-eol\n'
    for pattern in ('*.blend','*.fbx','*.npz','*.png','*.zip','*.uasset','native-expectations.json','source-before.json','source-readback.json','profile-review.json'):t+=f'{prefix}/**/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
audit='docs/audits/new-island/2026-09-16-physical-cliff-review';assert audit not in t
t+=f'{audit}/** -text whitespace=cr-at-eol\n'
for pattern in ('*.png','*.zip'):t+=f'{audit}/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
attrs.write_text(t)
paths=set(files)|{(O/'manifest.json').relative_to(R).as_posix(),'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=R,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=R).decode().strip('\0').split('\0');assert set(staged)==paths
write(C/'staged-paths.json',staged);print(json.dumps(dict(result='PHYSICAL_CLIFF_REVIEW_STAGED',files=len(staged),raw_files=len(raw))))
