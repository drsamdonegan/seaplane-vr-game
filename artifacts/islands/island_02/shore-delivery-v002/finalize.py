"""Retain qualified integration candidate, keeping the current delivery intact."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
b=read(H/'baseline.json');saved=b['saved']
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
for p,d in {**saved['packages'],**read(H/'candidate-packages.json')['packages'],**read(H/'lod-saved.json')['packages']}.items():assert sha(R/p)==d,p
assert sha(Path(saved['source']['source']))==saved['source']['sha256'];assert sha(Path(saved['package']))==saved['package_sha256'];assert sha(Path(b['prior_full_package_check']))==b['prior_full_package_check_sha256']
assert not subprocess.check_output(['git','status','--porcelain','--','artifacts/islands/island_02/shore-integration-v001'],text=True).strip()
owners=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); if($p.Count){throw 'GPU owner remains'}; $l=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in 8000,9876}); if($l.Count){throw 'Listener remains'}; 'OWNERS_RELEASED'"],text=True).strip();assert owners=='OWNERS_RELEASED'
root=Path('D:/SeaplaneVR-Authoring/new-island/art-native');assert read(root/'aaa144-close-2/result.json')['result']=='SHORE_DELIVERY_RESTORED_CLOSED';assert read(root/'aaa144-fresh-lods-1/result.json')['result']=='SAVED_SHORE_DISTANCE_VERIFIED'
assert read(H/'lod0-proof.json')['result']=='SHORE_DISTANCE_LOD0_EXACT';assert read(H/'berth-ShoreGrade01.json')['result']=='EDITOR_BERTH_ENVELOPE_CLEAR';assert read(H/'routes-ShoreGrade01.json')['result']=='EDITOR_ARCH_AND_TURN_CLEAR'
assert read(H/'aaa144-distance-motion-1-complete.json')['result']=='SHORE_DELIVERY2_MOTION_RESTORED'
perf=read(root/'aaa144-overhead-perf-1/result.json');assert perf['result']=='SHORE_DELIVERY_TIMING_RESTORED' and not perf['restore_errors']
for phase in perf['phases']:shutil.copyfile(phase['csv'],H/Path(phase['csv']).name)
files=[];runs=sorted(root.glob('aaa144-*'))
for folder in runs:
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  dest=H/(folder.name+'--'+p.relative_to(folder).as_posix().replace('/','--'))
  if dest.exists():assert sha(dest)==sha(p),dest
  else:shutil.copyfile(p,dest)
  files.append(dict(source=str(p),retained=dest.name,sha256=sha(p)))
write(H/'raw-evidence.json',dict(result='INTEGRATED_CANDIDATE_EVIDENCE_RETAINED',runs=len(runs),files=files))
write(H/'preservation.json',dict(result='INTEGRATED_CANDIDATE_PRESERVATION_PASS',current_map=saved['map_sha256'],current_packages=23,prior_candidate_assets=11,new_distance_assets=1,unrelated=19,external=31,selectors_exact=2,historical_stage_restored=True,owners=owners,prior_full_package_audit=b['prior_full_package_check'],scope='Current selected packages/map/BuiltData/source/package receipt and candidate hashes checked. Previous full archive audit linked, not rerun.',whole_goal_accepted=False))
block='''**AAA144 - integrated shoreline candidate QUALIFIED; NI-AAA ACTIVE.**
H144=artifacts/islands/island_02/shore-delivery-v002; read REVIEW.md.
PROGRESS: H141/H142 grade/atlas/392stone shifts and H143 depth450 materials combined.
New ShoreDistance_V1Trial mesh3045530/1522764/761382triangles at current2/1.5/0.85
thresholds. All LOD0 positions/indices/normals/UV0/tangents/colours exact; collision0
and defaults exact. Reduced render UVs present. Aggregate bounds expand<=2.062cm.
Source metadata tag lost during duplicate: strict apply stopped, partial scene
audited exact, restored, tag repaired from verified source and saved; strict retry passed.
All625world fields outside declared integration exact.4644berth and10route sweeps
clear with positive controls. Beach/overhead viewed;42distance-motion frames retained,
000/014/028/041 opened. Sampled views only, not continuous/played/stereo acceptance.
Overhead600frame ABA GPU medians12.9059/12.96375/13.2222ms; candidate between originals.
Extreme raw timing spikes remain; no pacing or90Hz pass. Packaged timing still needed.
Eleven prior candidate assets and new mesh verified in fresh editors. Two owners
4892/23072 closed; original world restored, listeners released. Currentmap/23packages,
11prior assets,19unrelated/31external and2selectors exact. Old shore-integration-v001
name collision restored exactly before native operations; new stage/prefix unique.
NEXT production save/reopen with rollback and sourcebbca346d/new mesh/water/depth450
bindings in manifest, then cook/package affected near/far/approach views, moving
review and performance before launcher adoption. Reuse saved LODs; do not regenerate
or rerun unchanged source fingerprints. Current playable remains canopy-distance-1.
Final user visual acceptance, actual played arrival/berth and stereo performance open.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA144');z=t.index('**AAA143',a);p.write_bytes((t[:a]+block+t[z:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
p=R/'.gitattributes';t=p.read_bytes();rule=b'artifacts/islands/island_02/shore-delivery-v002/** -text whitespace=cr-at-eol'
if rule not in t:
 t+=b'\n'+rule+b'\n'
 for ext in ['png','gz']:t+=('artifacts/islands/island_02/shore-delivery-v002/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n').encode()
 t+=b'artifacts/islands/island_02/shore-delivery-v002/*.log -text -whitespace\n';p.write_bytes(t)
print(json.dumps(dict(result='INTEGRATED_CANDIDATE_RETAINED',runs=len(runs),files=len(files),owners=owners)))
