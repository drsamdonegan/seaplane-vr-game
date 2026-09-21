"""Persist the shrub candidate, evidence limits and next integration step."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];N=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-22-shrub-detail'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert read(H/'fresh-native-verification.json')['result']=='SHRUB_SAVED_ASSETS_FRESH_VERIFIED'
assert read(N/'aaa104-fresh-editor-close-1/result.json')['result']=='SHRUB_DIAGNOSTIC_RESTORED_CLOSED'
assert read(N/'aaa104-shrub-timing-1/result.json')['result']=='SHRUB_DETAIL1_TIMING_RESTORED'
assert read(N/'aaa104-shrub-motion-1/result.json')['result']=='SHRUB_DETAIL1_MOTION_RESTORED'
assert read(H/'source-closed.json')['result']=='SHRUB_SOURCE_CLOSED'
source=read(H/'manifest.json');assert sha(H/'ShrubSprays01.blend')==source['blend_sha256']
for dep in source['dependencies']:assert sha(dep['path'])==dep['sha256']
reviewed=['aaa104-shrub-auto-1/shrub_close.png','aaa104-shrub-model1-1/shrub_close.png','aaa104-shrub-model2-1/shrub_close.png','aaa104-baseline-whole-1/whole_island.png','aaa104-candidate-close-1/shrub_close.png','aaa104-candidate-inner-1/inner_wall.png','aaa104-candidate-whole-1/whole_island.png','aaa104-shrub-motion-1/native-004.png','aaa104-shrub-motion-1/native-020.png','aaa104-shrub-motion-1/native-037.png','aaa104-fresh-close-1/shrub_close.png']
write(H/'visual-review.json',dict(result='RETAIN_FINE_SHRUB_SPRAYS_FOR_INTEGRATION',actually_inspected=[dict(path=str(N/p),sha256=sha(N/p)) for p in reviewed],observations=['Existing automatic and forced-model2 foliage shows oversized coarse lobes; forced-model1 has finer sprays.','Candidate replaces only intermediateLOD2 foliage with2437 original small sprig cards, preserving fine scale without using the22874triangle near model.','Close and fresh-reopen captures retain readable small foliage; broad lagoon and aerial composition remain consistent.','Motion39frames captured; only004/020/037 actually inspected. This does not establish continuous temporal or stereo acceptance.','Sparse repeated ledge tree silhouettes and wider grouping remain unfinished.'],production_promoted=False,whole_goal_accepted=False))
A.mkdir(exist_ok=True)
copies={'close-before.png':reviewed[0],'close-candidate.png':reviewed[-1],'inner-candidate.png':reviewed[5],'whole-candidate.png':reviewed[6],'motion-004.png':reviewed[7],'motion-020.png':reviewed[8],'motion-037.png':reviewed[9]}
for name,p in copies.items():shutil.copyfile(N/p,A/name)
groups=read(H/'inspection.json')['groups'];changes=[]
for group in groups:
 index=group['mesh'].split('.')[-1][-2:];native=read(H/('native-import-'+index+'.json'));changes.append(dict(component=group['component'],old_mesh=group['mesh'],new_mesh=native['mesh'],instances=group['instances'],lod_distance_scale=group['scale'],forced_lod_model=0))
write(H/'candidate.json',dict(result='SAVED_SOURCE_AND_FRESH_NATIVE_CANDIDATE',source=str(H/'ShrubSprays01.blend'),source_sha256=source['blend_sha256'],changes=changes,production_map_sha256=read(H/'baseline.json')['saved']['map_sha256'],new_assets=read(H/'fresh-native-verification.json')['rows'],scope='Only six component mesh references change;1009instance transforms/material overrides/custom data and all other625actor fields exact. LOD2 only in3new assets. Production not promoted.',whole_goal_accepted=False))
raw=[]
for root in (N,R/'gates/mcp'):
 for folder in sorted(root.glob('aaa104-*')):
  if folder.is_dir():
   for p in sorted(folder.rglob('*')):
    if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence.json',dict(files=raw,scope='Originaldiagnostic/native/source/motion/timing receipts. CLI verifier first used venv without numpy, then needed scripts/game import path; both corrected before candidate assignment.'))
note='''**AAA104 — finer cliffside shrub candidate reviewed; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA103 checkpointa8699e80 delivered23 smaller ledge trees.
H104=artifacts/islands/island_02/shrub-detail-review-v001. Actual close comparison identified
the coarse automatic shrub as its existing intermediateLOD2:48 large bough cards. Positive
HISM forced model1/2 selectsLOD1/2 directly inUE5.8; regular static-mesh semantics differ.

ShrubSprays01.blend ac04d9f5 saved/reopened through Blender19648. Three variants replace
onlyLOD2foliage with2437 small cards selected from the original2437sprigs, one plane per
sprig, with cyclic plane selection. LOD2 now8285triangles versus3513original and22874near.
Its3402woodtriangles are exact; sourceLOD0/1/3 arrays remain exact. No textures changed.
Three ShrubDetail_V1Trial native duplicates imported onlyLOD2; source/native oriented
triangle bijection passes. NativeLOD0/1/3 buffers, bounds/build/screens/materials exact.
Native17328 reviewed sixmesh assignments across1009plants, preserving exact625actor
world apart from those references. Fresh8680 verifies all saved asset buffers/settings
and the actual close image. All editor/Blender owners and listeners released.

Actual close/inner/aerial views improved fine leaf scale and retain broad composition.
Motion39frames captured;004/020/037 actually inspected, not a full temporal/stereo proof.
ABAB600frames/phase GPUmedians17.6117/17.6727/17.5733/17.68995ms; added+.061/+.11665ms.
Raw maximum FrameTime751.0311ms/GPU719.9428ms occurred in first baseline phase and remains
unresolved; later phase maximaFrameTime21.654/22.394/21.332ms. Same near camera/editormono,
not90Hz, VR, full-scene cost or gameplay acceptance. No hashing overlapped timed capture.

Candidate retained FOR INTEGRATION; production map530337ad/BuiltData148e438f and both
new-island-cliffside-growth-1 launchers remain unchanged. Current playable includes the
delivered moving cliff caustics, beach stones,23 smaller trees,15coastal rocks and short
rickety18.5m jetty. All prior work and unrelated combat files preserved.

Next: integrate candidate.json sixmesh references with rollback, save/reopen production,
review affected close/broad views and package/current runtime before selecting new build.
Reuse saved3assets and source; do not repeat diagnostic forcedLOD or source authoring.
Measure broad runtime cost and retain raw tails. This helper deliberately has no promotion.
Then continue coherent shrub/shore grouping; repeated isolated silhouettes and beach grass
remain unfinished. NI-V56-BED-01 entrancecontrast, initialstreaming, playedarrival/taxi/escape,
stereo budgets and final user review remain open. FullAAA01..08 goal stays ACTIVE.
Read H104/AUTHORING.md and docs/audits/new-island/2026-09-22-shrub-detail/.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text(note,encoding='utf-8')
state=R/'docs/goals/GAME-STATE.md';text=state.read_text(encoding='utf-8');a=text.index('**AAA104 LIVE');b=text.index('**AAA103 —',a);text=text[:a]+note+'\n'+text[b:];text=text.replace('**NI-AAA priority: AAA103 cliffside trees delivered; coherent vegetation transitions next.**','**NI-AAA priority: AAA104 finer shrubs retained for integration; full art goal active.**');state.write_text(text,encoding='utf-8')
prompt=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=prompt.read_text(encoding='utf-8');i=text.index('**AAA103 —');prompt.write_text(text[:i]+note+'\n'+text[i:],encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA104 fine intermediate shrub foliage

Read RESUME.md and candidate.json. This is a retained candidate, not production delivery.

Official Blender MCP source.py inspect writes original arrays; author preserves all wood
and all LOD0/1/3 arrays and makes onlyLOD2 foliage from original fine cards. Consecutive
triangles sharing a position/UV fan anchor reconstruct7311cards in2437triplets. The selected
plane cycles0/1/2 by sprig index. No card enlargement, new atlas, density placement or tint.
It saves/reopens and checks exact arrays; twelve FBX/NPZ exports use existing crown exporter.

Official serial Unreal SHRUB_DETAIL1_ operations: OPEN inspects exact production, IMPORT_00,
IMPORT_01,IMPORT_02 duplicate existing assets and replace onlyLOD2. These imports already
exist and must not be repeated. verify-native.py uses systemPython (numpy), matches oriented
triangles including positions/UVs/normals. VERIFY_SAVED_ASSETS checks every saved render buffer,
materials, screen sizes and build settings against import receipts in a fresh editor.
SELECT_ALL previews six component references; poses/customdata/material overrides exact.
VIEW_* uses views.json. Optional finite MOTION_START_WALL or TIMING_START restores camera/
settings and exact preview. RESTORE/CLOSE reload unchanged production; no map save available.

Launch a fresh sole owner with launch-owned.ps1 -SessionName aaa104-shrub-detail-N only after
existing owners/listeners are confirmed gone. Canonical gate1/editor-process.json is updated
by launcher, so historical gate1 PID must come from archived run receipts. Three nativeowners
24340 diagnostic,17328 author/review,8680 freshverify and Blender19648 all closed.

39 motion frames exist; only004/020/037 visually inspected. Close ABAB adds .061/.11665ms
median GPU, but firstbaseline raw hitch719.94msGPU remains. This is partial mono evidence.
Do not claim stable90Hz or full temporal/VR acceptance. Broad runtime timing comes with
integration. Retain old current package until candidate passes delivery checks.
''',encoding='utf-8')
print(json.dumps(dict(result='SHRUB_CANDIDATE_PERSISTED',raw_files=len(raw),images=len(copies),whole_goal_accepted=False)))
