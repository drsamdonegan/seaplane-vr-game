"""Archive the connected-face source work without promoting it to the game."""
from pathlib import Path
import json,hashlib,subprocess,shutil,zipfile,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;C=R/'gates/mcp/aaa03-cliff-cage-source-1';A=R/'docs/audits/new-island/2026-09-16-connected-cliff-cage';D=Path('D:/SeaplaneVR-Authoring/new-island/audits/2026-09-16-connected-cliff-cage')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='96822d0f6b6ed73342afe38b896bcb698e6b40b0'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R)
closed=json.loads((C/'closed-readback.json').read_text(encoding='utf-8-sig'));assert not closed['owners'] and not closed['listeners']
shutil.copyfile(C.with_name('aaa03-cliff-relief-native-15')/'package-current.json',C/'package-current.json');assert json.loads((C/'package-current.json').read_text())['result']=='CURRENT_REVIEW_PACKAGE_STILL_EXACT'
for row in json.loads((C.with_name('new-island-v35-c26-review-1')/'unrelated-before.json').read_text()):assert sha(R/row['path'])==row['sha256']
map_path=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';map_sha='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1';assert sha(map_path)==map_sha
for p in (R/'tools/psvr2/.local/machine.json',Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json')):assert sha(p)=='1c9be4328d1857899acc49ae47199bcfbbad729d1d2e15f32d766b6034fa6513'
assert not A.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{A}' -Target '{D}' | Out-Null"],check=True)
images=[('canonical-detail',S.with_name('cliff-cage-v001')/'before-detail-clay.png'),('cage1-detail',S.with_name('cliff-cage-v001')/'after-detail-clay.png'),('cage2-detail',S.with_name('cliff-cage-v002')/'after-detail-clay.png'),('cage3-detail',S/'after-detail-clay.png'),('canonical-wide',S/'before-wide-clay.png'),('cage3-wide',S/'after-wide-clay.png')]
for name,p in images:shutil.copyfile(p,A/(name+'.png'))
review=dict(result='CONNECTED_CAGE_SOURCE_FOUNDATION_ONLY',source_sha256='6be245fcad931e1f3e1b00ac4976fa4026f05542dff1f2b3d4e29c097d1cf1cf',images_actually_viewed=[n for n,p in images],finding='Cage3 removes scattered folds and sawtooth edges. The large triangular faces remain obviously coarse and the pilot fades/ends are unfinished. This is useful construction groundwork, not reference-matching limestone or an accepted game change.',technical='165750 triangles; both solids closed/positive; 7485 exact opposite-wound shared cap faces and 243 paired boundary edges. All822plants/840poses/838otherobjects exact. The finite geometry screen has zero remaining candidate nonadjacent pairs, not a global crossing proof.',limits='27 exterior triangles below 1e-7 square metres. Flat-normal outliers remain (35/18 faces above1degree; see normal-diagnostic.json for actual counts). Source renders only; no export, Unreal import/capture, motion, cost, gameplay or art acceptance.',next_action='Condition near-coincident newly inserted crease vertices in a fresh revision while protecting original positions, caps, roots and low shore. Diagnose actual short edges/triangle altitudes, perform topology-aware local collapse/snap, then recheck manifoldness/winding, plane distances/normals, UVs and exact shared closure. Preserve the exact-crease algorithm and monotone chart. Review the plain native base after source conditioning; replace conspicuous triangular tessellation with reference-led fracture masses and unequal connected bedding before any rollout. Do not return to additive per-bed zero-return shelf masks.',retained=False,full_AAA_complete=False)
# Use actual diagnostic counts, rather than the human-readable provisional summary.
nr=json.loads((S/'normal-diagnostic.json').read_text())['records'];review['flat_faces_above1degree']={r['name']:r['flat_faces_above1degree'] for r in nr};review['limits']='27 exterior triangles below 1e-7 square metres; flat-normal outliers remain (actual counts attached). Source renders only: no export, native import/capture, motion, cost, gameplay or art acceptance.'
(A/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n');(S/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
for revision in (1,2,3):
    p=S.with_name(f'cliff-cage-v{revision:03d}');status=json.loads((p/'review-status.json').read_text())
    (p/'README.md').write_text(f"# Connected cliff cage {revision}\n\nStatus: **{status['result']}**. This source is not retained in the game.\n\n"+{'1':'The physical Y/Z projection folds the inherited surface. Two plain detail views exposed slivers; chart projection and actual normal diagnostics are saved.','2':'Both final X/Y are interpolated through a monotone original-column chart. The initial cap parameterization failed and was replaced by actual-boundary projection. Planes improve, but one finite corner crossing remains; this source must not be imported.','3':'The mesh is cut along cage creases. Three implementation failures (reference coordinates, duplicate serialized points, and outer-wall eligibility) were diagnosed and corrected. Saved geometry, shared closure, roots and untouched-face checks pass. Very small triangles and normal outliers remain; the visible triangulated base is not final limestone. Historical failure JSON/NPZ remains alongside the successful manifest.'}[str(revision)]+"\n\nSee [the comparison and exact next action](../../../../docs/audits/new-island/2026-09-16-connected-cliff-cage/README.md). `export.py` and `contact-rays.py` are prepared but unrun. Blender source changes used the official MCP controller `aaa03-cliff-cage-source-1` (PID10436, now normally closed).\n")
readme='''# Connected cliff-face cage — source study

The new construction method removes the scattered folds and jagged face edges, but the result is still a coarse triangular base. It does not yet resemble the layered limestone reference and is not retained in the game.

| Canonical source | Cage3 source |
|---|---|
| ![Canonical detail](canonical-detail.png) | ![Cage3 detail](cage3-detail.png) |
| ![Canonical wider view](canonical-wide.png) | ![Cage3 wider view](cage3-wide.png) |

All six archived source images were actually viewed. The canonical detail was rendered in the Cage1 session with the same canonical source, camera, material and light recipe. Trees are hidden temporarily for these geometry studies. These are Blender CPU renders, not Unreal acceptance images.

## What changed

1. Cage1 established explicit shared final-space planes, but holding inherited Y coordinates folded the skin. Finite original-wall tests found329/1112 physical-projection sign reversals.
2. Cage2 interpolated both final X/Y through a fixed original-column chart. The shared cap needed actual-boundary projected coordinates; its initial failure is archived. The saved source removed visible slivers, but triangles spanning a multi-face corner intersected once.
3. Cage3 cuts wall triangles along the cage creases. The first implementations exposed an incorrect reference coordinate for a cap-centre point, duplicate float32 positions, and accidental outer-wall eligibility. The final version restricts cuts and flat shading to actually changed inner faces. It saves/reopens exactly and eliminates the observed crossing and jagged crease edges.

## Evidence and remaining defects

- Cage3 source SHA256: `6be245fcad931e1f3e1b00ac4976fa4026f05542dff1f2b3d4e29c097d1cf1cf`.
- Two closed positive-volume solids,165750 triangles;7485 identical opposite-wound shared cap faces and243 paired boundary edges. Both232-face external caps, originalZ and below3m remain exact.
- All822plants,840poses and838other objects remain exact. Independent root support passes. The finite geometry screen has zero candidate nonadjacent pairs after exclusions; this is not a global intersection theorem.
- Untouched outer/top/low faces preserve geometry, UVs, material roles and smoothing exactly (35850/35559 faces). Parent-interpolated UV error is at most0.000003391. A separate full clipped-edge UV seam check has not run; the inherited manifest's refinement flag applies to the earlier refinement substep.
- Verified plane-face distances are within0.000016312m, but small triangles have unstable geometric/shading normals. There are27 exterior triangles smaller than1e-7m²; actual normal counts and extrema are in the diagnostic JSON. These require conditioning before native import.
- Large triangular facets, unworked margins and missing geological bedding remain obvious. Plane correctness is groundwork, not art acceptance.
- No FBX export, Unreal mutation/capture, motion, performance, gameplay or final art approval. All three prepared exporters are unrun. Earlier revisions' engine evidence does not apply.
- Blender10436 closed normally; fresh owners/listeners are empty. Canonical V35/c26, both public selectors and seven unrelated tracked edits remain exact. The current review package's strict source/cooked/staged/archive verification still passes; its foreground startup remains pending.

## Resume

Condition near-coincident inserted crease points in a fresh revision. Inspect the recorded tiny faces and short edges; use topology-aware local collapse/snap while preserving original positions, roots, both external caps, shared closure and the low shore. Recheck winding/manifoldness, plane distances and actual normals, UVs and source persistence. Preserve the monotone chart and exact crease cuts. After this source defect is resolved, inspect a plain native comparison before secondary detail. Develop coherent fractured masses and unequal connected bedding; the conspicuous triangular lattice is not the final rock design. Do not return to the rejected additive shelf masks. Full AAA and playable delivery requirements remain open.
'''
for label in ('canonical-detail','cage3-detail','canonical-wide','cage3-wide'):readme=readme.replace('('+label+'.png)','('+A.as_posix()+'/'+label+'.png)')
(A/'README.md').write_text(readme)
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();anchor='**Current continuation / AAA-03 finite ledge trial rejected; V35/c26 canonical.**';assert t.count(anchor)==1
block='''**Current continuation / AAA-03 connected cage source; V35/c26 remains canonical.**
Previous goal turn96822d0f is PROGRESS:74scoped files/27LFS objects verified. This turn
uses sole Blender10436/controller aaa03-cliff-cage-source-1, now normally closed;
fresh owner/listener inventory is empty. No Unreal session or scene mutation this turn.
Read compact reference6 and actual canonical native detail. Cage1's final-Y/Z projection
folds; Cage2's monotone original-column chart fixes visible slivers but leaves one corner
crossing. Cage3 cuts the wall along explicit shared final-space cage edges. Fixed actual
cap parameterization, cap reference coordinates, duplicate float32 points and accidental
outer-wall cutter eligibility; failed receipts/cache remain archived, not hidden passes.
Cage3 saved/reopened source6be245fcad931e1f3e1b00ac4976fa4026f05542dff1f2b3d4e29c097d1cf1cf.
Two closed positive solids/165750triangles;7485 exact opposite cap faces/243 boundaryedges.
External caps, originalZ, below3m,822plants,840poses and838otherobjects exact. Roots pass.
Finite crossing screen has zero candidate nonadjacent pairs after exclusions; no global
intersection theorem. Untouched35850/35559faces preserve geometry/UV/roles/smoothing.
Parent UV interpolation error max0.000003391; full clipped-edge UV seam test is unrun.
All six source clay images actually viewed. Cage3 removes folds and sawtooth edges but
still shows a coarse triangular lattice and unfinished pilot transitions. Source foundation
only, NOT final/reference-matching art.27exterior triangles below1e-7m² and actual shading
normal outliers remain. No FBX export/native import/captures/motion/cost/gameplay claims.
Next: condition near-coincident inserted crease points in a fresh revision, using recorded
tiny-face/short-edge evidence and topology-aware local collapse/snap. Preserve original
positions/protected shore/caps/roots; recheck manifoldness/winding, planes/normals, UVs,
shared closure and persistence. Keep monotone chart and exact creases. Plain native base
comparison follows conditioning; then develop fractured masses and unequal connected
bedding, replacing conspicuous triangular facets. Do not resume rejected shelf masks.
Canonical mapcc4247d.../V35/c26, both public selectors and seven unrelated edits unchanged.
Strict current review-package verification PASS; foreground startup readiness still pending.
Automatic goal continuation is not readiness. FullNI-AAA and played delivery remain open.
[Connected cage evidence and next action](../audits/new-island/2026-09-16-connected-cliff-cage/README.md).

**Previous continuation / AAA-03 finite ledge trial rejected; V35/c26 canonical.**'''
state.write_text(t.replace(anchor,block))
attrs=R/'.gitattributes';lines=[]
for rev in (1,2,3):
    prefix=f'artifacts/islands/island_02/cliff-cage-v{rev:03d}/';lines.append(prefix+'** -text whitespace=cr-at-eol')
    for pattern in ('*.blend','*.npz','*.png','*.fbx','source-before.json','source-readback.json','source-scope-root-review.json'):lines.append(prefix+'**/'+pattern+' filter=lfs diff=lfs merge=lfs -text')
prefix='docs/audits/new-island/2026-09-16-connected-cliff-cage/';lines += [prefix+'** -text whitespace=cr-at-eol',prefix+'*.png filter=lfs diff=lfs merge=lfs -text',prefix+'*.zip filter=lfs diff=lfs merge=lfs -text']
with attrs.open('a',newline='') as out:out.write('\n'+'\n'.join(lines)+'\n')
raw={str(p.relative_to(C)).replace('\\','/'):p for p in C.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
raw['prepare-cliff-cage-v001.py']=R/'gates/mcp/prepare-cliff-cage-v001.py'
with zipfile.ZipFile(A/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in raw.items():z.write(p,name)
with zipfile.ZipFile(A/'raw.zip') as z:
    assert z.testzip() is None
    for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
paths=[]
for folder in [S.with_name(f'cliff-cage-v{r:03d}') for r in (1,2,3)]+[A]:
    paths += [p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.endswith('.blend1')]
for p in paths:
    if p.suffix=='.py':ast.parse(p.read_text())
manifest=dict(result='CONNECTED_CAGE_CHECKPOINT',raw_files=len(raw),source_only=True,map_sha256=map_sha,unrelated_exact=7,files=[dict(path=str(p.relative_to(R)).replace('\\','/'),sha256=sha(p),bytes=p.stat().st_size) for p in paths])
(A/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');paths += [A/'manifest.json',attrs,state]
relative=sorted(str(p.relative_to(R)).replace('\\','/') for p in paths);subprocess.run(['git','add','--',*relative],cwd=R,check=True);subprocess.run(['git','diff','--cached','--check'],cwd=R,check=True)
assert sorted(subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).splitlines())==relative
(C/'staged-paths.json').write_text(json.dumps(relative,indent=2)+'\n');print(json.dumps(dict(result='CONNECTED_CAGE_CHECKPOINT_STAGED',files=len(relative),raw_files=len(raw),audit=str(A))))
