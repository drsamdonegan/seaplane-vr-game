from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-woodland-review';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED';assert read(H/'isolated-fresh-23144.json')['result']=='UNDERSTOREY2_FRESH_VERIFIED';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
note='''**AAA91 — woodland understorey study saved; NI-AAA ACTIVE / PROGRESS.**
Previous turn PROGRESS: AAA90 camp geometry delivered. Fresh aerial/waterline/canopy
views compared with compact reference4 identify bare woodland margins as a remaining
gap.420low shrubs now form irregular patches in a saved source/native study, using
the existing three SmallPlants meshes/materials. All1337previous plants, accepted
cliffs, compact arch,15coastal rocks,18.5m/82board jetty and controls remain exact.

Source woodland-review-v001/DriftwoodCove_Understorey01.blend saved/reopened via
Blender2252, SHA1776b9a7890193e210933ff4a0069f4f04fc3f63dc545f3d4f3f190ee8c68ac4.
266159LOD0root vertex samples fitted below terrain;420native centre rays match
within0.002652cm. Source bounds avoid travel prisms. Lower-LOD root footprints are
not certified by that proof. No mesh geometry, material or shader edit.

First L_Understorey01 appended into existing groups and costs+0.8272/+1.0366ms
at fixed aerialABAB; REJECT this layout for promotion. Selected L_Understorey02 uses
3separate HISM batches with distance scale0.2,420identical poses,625actors/1757plants.
New batches hidden/visibleABAB GPU14.8054/15.0510/14.7196/15.0511ms, increments
0.2456/0.3315ms and48draws. Different experiment from first map-switch test;
not total batch-overhead or headset90Hz proof. Raw hitches retained.

Selected map /Game/SeaplaneVR/Islands/Island02/Understorey_V1Trial/L_Understorey02,
SHA0ebbbd7009be9742d2b37ba01592babb88c9aef66b14128a7ec68f0e7c436b6e.
Saved/reopened25464; fresh23144 checked full world,420poses, materials and distance
settings. Original/selected motion captures38/36frames,3actual samples inspected
each; no full temporal pass. Two close cameras rejected for foliage/rock obstruction;
overhead shrub373 and fresh waterline inspected. First fresh waterline request wrote
no PNG during shader compilation; second completed. Existing engine debug shader
CustomDepthWorldUnits compiler errors recur; authored materials unchanged.

Production map7dcc5ee2/BuiltData148e438f and both AAA90camp-geometry launchers unchanged.
No shrub promotion/package claimed. Blender2252 and Unreal23756/25464/23144 closed.
569pins,31external,19unrelated files and prior checkpoints preserved. No blocker.

**Next:** selected Understorey02 lower-LOD root/contact and close distance-transition
review, then integrate only its3batches with rollback, affected route checks and a
verified current package/startup/moving review. No replay of source author/APPLY or
the expensive Understorey01. Read woodland-review-v001/AUTHORING.md; serial tool
prefix ART_ROCK_PATCH_WOODLAND_REVIEW1_ISOLATED_, OPEN then LOAD_TRIAL. Fresh owner PID
must be recorded in gates/mcp/aaa91-canopy-review-1/editor-process.json. No PROMOTE
helper yet. Low growth improves aerial margins modestly; waterline gain is subtle.
Broader canopy/leaf shape, beach, light, NI-V56-BED-01, played arrival/taxi/escape and
final reference/stereo/performance remain open. This is not final AAA acceptance.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Woodland transition study\n\n'+note,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA90 ',start);p.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA91 understorey study saved; root/transition review before delivery.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA90 ');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
review=read(H/'isolated-review.json');review['remaining']=['Lower-LOD root footprints and close transition before promotion.','Broader foliage shape, pale substrate, beach/water/light and whole-goal acceptance.'];review['fresh_reopen']='23144 full world/poses/materials/distance settings verified; fresh shrub and waterline2 images inspected';(H/'isolated-review.json').write_text(json.dumps(review,indent=2)+'\n')
viewed=[]
def retain(run,name):
 src=B/run/(name+'.png');dest=A/(run+'-'+name+'.png');shutil.copyfile(src,dest);viewed.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
for run,name in [('aaa91-aerial-before-1','aerial'),('aaa91-waterline-before-1','waterline'),('aaa91-canopy-before-1','canopy'),('aaa91-aerial-after-1','aerial'),('aaa91-shrubs-after-1','shrubs'),('aaa91-waterline-after-1','waterline'),('aaa91-shrubs-open-after-1','shrubs_open'),('aaa91-shrubs-top-after-1','shrubs_top'),('aaa91-isolated-aerial-1','aerial'),('aaa91-fresh-shrubs-1','shrubs_top'),('aaa91-fresh-waterline-2','waterline')]:retain(run,name)
for run,nums in [('aaa91-motion-approach-1',(0,18,37)),('aaa91-isolated-motion-1',(0,18,35))]:
 for n in nums:retain(run,'native-%03d'%n)
(A/'viewed-images.json').write_text(json.dumps(viewed,indent=2)+'\n')
for name in ('source-manifest.json','isolated-manifest.json','isolated-review.json','performance-summary.json','aaa91-isolated-timing-1-performance-summary.json','isolated-fresh-23144.json','preservation.json','ownership-released.json'):shutil.copyfile(H/name,A/name)
raw=[]
for folder in list(B.glob('aaa91-*'))+[R/'gates/mcp/aaa91-canopy-review-1',R/'gates/mcp/aaa91-woodland-source-1']:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
(H/'raw-evidence.json').write_text(json.dumps(raw,indent=2)+'\n')
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pat in ('artifacts/islands/island_02/woodland-review-v001/*.blend','artifacts/islands/island_02/woodland-review-v001/*.gz','artifacts/islands/island_02/woodland-review-v001/*.csv','docs/audits/new-island/2026-09-21-woodland-review/*.png'):
 line=pat+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(retained_images=len(viewed),raw_files=len(raw))))
