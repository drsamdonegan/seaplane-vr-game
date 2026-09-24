"""Keep the failed field and complete evidence while production remains unchanged."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile,textwrap
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent
C=R/'gates/mcp/aaa03-cliff-relief-native-15';BC=R/'gates/mcp/aaa03-cliff-relief-source-15'
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');O=R/'docs/audits/new-island/2026-09-16-finite-ledge-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='dbe19fe29cad436a09ec270ecfe9d9e74ade03d0'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R)
live=read(C/'closed-readback.json');assert not live['owners'] and not live['listeners']
assert read(C/'package-current.json')['result']=='CURRENT_REVIEW_PACKAGE_STILL_EXACT'
close=Path('D:/SeaplaneVR-Authoring/new-island/native/aaa03-relief15-editor-close-1')
assert read(close/'result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
assert read(BC/'close-result.json')['structuredContent']['result']['result']=='CLEAN_FINITE_LEDGE_SOURCE_CLOSE'
for row in read(C.parent/'new-island-v35-c26-review-1/unrelated-before.json'):assert sha(R/row['path'])==row['sha256']
selectors=read(C.with_name('aaa03-cliff-relief-native-14')/'selectors-unchanged.json')
for row in selectors:
    assert sha(Path(row['path']))==row['sha256']
    assert read(Path(row['path']))['packaged_build']==row['packaged_build']
write(C/'selectors-unchanged.json',selectors)
review=read(O/'visual-review.json');assert len(review['images'])==8 and not review['retained']
assert sha(S/'DriftwoodCove_CliffRelief.blend')==review['source_sha256']
assert review['restoration']['all_previous_packages_exact']==2778
for record in read(S/'native-packages/manifest.json')['packages'].values():assert sha(S/'native-packages'/record['archive'])==record['sha256']

state=R/'docs/goals/GAME-STATE.md';t=state.read_text()
a=t.index('**Current continuation / AAA-03 finite exposed ledges in native review; V35/c26 canonical.**')
b=t.index('**Previous continuation / AAA-03 matched internal closure;',a)
note='''**Current continuation / AAA-03 finite ledge trial rejected; V35/c26 canonical.**
Previous goal turn dbe19fe2 is PROGRESS: 107 scoped files / 37 LFS paths / 36 objects verified.
All 822 approved plants / 21 prototypes remain unchanged. Do not restart tree replacement.
Canonical V35/c26 map remains cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1.
V15 keeps the V14 post-composition metric solver, permits exposure to reach zero in
continuous fracture zones, and varies bed-face slopes. The raw field comparison and
final saved cross-section plots were actually viewed. Raw exposure is zero in 35.0%
of samples; strong horizontal run median 4.4 m/max 16.5 m versus V14 45.3/45.3 m.
These are chart diagnostics before blur/fades/composition, not rendered shadow bounds.
Blender9748/controller aaa03-cliff-relief-source-15 saved/reopened source
73116db15add3530715ce6483f298b79cc03d16afce26e86bbebdecc68847c06, then closed cleanly.
Two closed positive-volume solids / 262188 triangles, 283 matching perimeter edges,
8195 opposite-wound identical cap faces; all plants, 840 poses, 838 other objects,
external caps, originalZ and below3m exact. Independent original-vertex depth error
max 0.000006128 m. Finite edge errors 0.041783/0.051369 m are NOT 2cm or global passes.
Join, roots and finite geometry screen pass; no global crossing theorem. Two FBX and
48 first-hit rays exported. No geometry below the fixed shore band changed.
Unreal22496/controller aaa03-cliff-relief-native-15: fresh discovery/INSPECT, import,
apply and check passed. Both native meshes match source positions exactly. All48contacts
pass (max0.001863896cm), seven routes, 822 plants, static jetty, 529homeactors and
1697protected packages pass. Editor water_valid=false is not dynamic-water acceptance.
All eight fresh matched detail/flank/wide/join stills were actually inspected. V15 ends
the long bands but keeps obvious dark shelf stacks on a smooth/melted backdrop. This
remains conspicuous at lagoon distance. No obvious open join in the inspected view;
low wall/external transitions remain unfinished. REJECT_MASKED_SHELF_MODEL; no rollout.
Motion and GPU studies were not run because the four still comparisons reject the shape.
Previous revision motion/timings do not apply. No gameplay/stereo or final art approval.
Read the prior scan studies: 2026-09-14 inner-cliff, 2026-09-10 bedding/cleanup and
2026-09-11 eastern-scan/opposite-cliff. They already cover stretched projections and
attached full scans; do not restart those unchanged methods or alter the home island.
Six saved trial packages were archived outside Content, checked for external references
and removed via Unreal MCP after exact world restoration. All2778 original packages
are byte-exact. Both source/native owners closed normally; fresh owners/listeners empty.
Unreal close transport ReadError resolved by clean receipt and LogExit. Process-only
cache used existing D review-build cache; no global cache/config setting changed.
Existing CustomDepthWorldUnits/FDebugViewModePS SM5 X8000 compile failure appears here
and in V14. It is not a successful compile; no new island material/BP/C++ was changed.
Strict complete source/cooked/staged/archive current package check PASS. Seven unrelated
tracked files and both public launcher selectors remain byte-exact, old lagoon-ripples1-1.
Next independent art step: replace the additive bed-field model with an explicit connected
3D rock-face cage in this same two-section window. Shared control vertices and planar
faces establish several adjoining fractured masses in final island coordinates, rather
than modifying a smooth wall with repeated per-layer profiles. Preserve heights,
external boundaries, shared caps, low shore, all plants and route envelopes. Check actual
saved face planarity and shading normals, then a plain-material source/native comparison
before adding secondary bedding. Do not spend another cycle on exposure/depth tuning.
The source/native and final full AAA gates remain unchanged; this is not an easier goal.
Separate foreground-startup question remains unanswered. Reserved new-island-v35-c26-review-2
requires actual user readiness; automatic continuation is not readiness. Select the new
public package only after startup PASS and actual capture inspection. Art work can continue
independently. Full NI-AAA, played arrival, user visual review and final delivery remain open.
[V15 comparison and next action](../audits/new-island/2026-09-16-finite-ledge-review/README.md).
[V14 metric diagnosis](../audits/new-island/2026-09-16-physical-cliff-review/README.md).

'''
state.write_text(t[:a]+note+t[b:])
(S/'README.md').write_text('''# Finite exposed limestone ledges — V15

V15 retains the verified post-composition depth solver and paired internal caps, permits
bed exposure to reach zero, and varies face slopes across several beds. The raw field
and saved cross-section plots were inspected before native import.

Saved/reopened Blender source SHA256:
`73116db15add3530715ce6483f298b79cc03d16afce26e86bbebdecc68847c06`.
Two closed positive-volume solids total 262,188 triangles. Their common boundary has
283 identical edges and 8,195 identical opposite-wound cap faces. All 822 plants,
840 poses, external caps, original heights and geometry below 3 m remain exact.
Independent original-vertex normal-depth error is at most 0.000006128 m. Final sampled
edge errors remain 0.041783/0.051369 m, above 0.02 m; no global bound is claimed.

## Native result: rejected

'''+textwrap.fill(review['summary'],90)+'\n\n'+'''Eight matched stills were viewed. The stopped bands still read as stacked dark shelves
on a smooth backdrop, including at lagoon distance. Motion/performance were not run.
Both native meshes match source exactly; 48 first-hit contacts (max 0.001863896 cm),
seven routes, all approved plants, static jetty and home preservation pass. These are
not dynamic water, played flight, stereo or final art acceptance.

Six saved trial packages were archived here, checked for outside references and removed
via MCP after canonical world restoration. All 2,778 old packages remain byte-exact.
Blender9748 and Unreal22496 closed normally. The complete existing package revalidates;
public launchers remain unchanged pending startup. The pre-existing SM5 engine debug
material compile error is retained in the raw logs and explicitly reported in the audit.

## Next geometry model

'''+textwrap.fill(review['next_action'],90)+'\n\nFull comparisons: docs/audits/new-island/2026-09-16-finite-ledge-review/README.md.\n')

raw={'preparation/prepare-cliff-relief-v015.py':R/'gates/mcp/prepare-cliff-relief-v015.py'}
for prefix,folder in [('source-controller',BC),('native-controller',C)]:
    for p in folder.iterdir():
        if p.is_file() and p.name not in ('staged-paths.json','verify-checkpoint.py') and not p.name.startswith('checkpoint-'):raw[prefix+'/'+p.name]=p
for folder in B.glob('aaa03-relief15-*'):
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
write(O/'manifest.json',dict(result='FINITE_LEDGE_NATIVE_REVIEW_CHECKPOINT',files=files,raw_files=len(raw),all2778_prior_packages_exact=True,all822_approved_plants_exact=True,review_build_still_current=True,boot_pass=False,canonical_rollout=False,full_AAA_complete=False))
attrs=R/'.gitattributes';t=attrs.read_text();prefix='artifacts/islands/island_02/cliff-relief-v015';audit='docs/audits/new-island/2026-09-16-finite-ledge-review';assert prefix not in t and audit not in t
t+=f'\n{prefix}/** -text whitespace=cr-at-eol\n'
for pattern in ('*.blend','*.fbx','*.npz','*.png','*.zip','*.uasset','native-expectations.json','source-before.json','source-readback.json','profile-review.json'):t+=f'{prefix}/**/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
t+=f'{audit}/** -text whitespace=cr-at-eol\n'
for pattern in ('*.png','*.zip'):t+=f'{audit}/{pattern} filter=lfs diff=lfs merge=lfs -text\n'
attrs.write_text(t)
paths=set(files)|{(O/'manifest.json').relative_to(R).as_posix(),'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=R,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=R).decode().strip('\0').split('\0');assert set(staged)==paths
write(C/'staged-paths.json',staged);print(json.dumps(dict(result='FINITE_LEDGE_REVIEW_STAGED',files=len(staged),raw_files=len(raw))))
