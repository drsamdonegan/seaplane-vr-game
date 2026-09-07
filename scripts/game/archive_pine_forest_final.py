"""Retain the completed third forest trial and its verified restoration."""
from pathlib import Path
import gzip, hashlib, json, math, shutil, subprocess, zipfile
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-pine-forest-final'
WORK=ROOT/'gates/pine-forest-final'
CONTENT=ROOT/'unreal/SeaplaneVR/Content'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')

OUT.mkdir(parents=True,exist_ok=True)
assert not (OUT/'evidence.zip').exists(),'Preserve completed evidence'
profile=read(ROOT/'scripts/game/pine_forest_trial.json')
assert profile['phase']=='PARKED' and profile['visual_cycles_used']==3
assert profile['final_candidate']['stage']=='RESTORED'
runs=['pine-final-inspect-1','pine-final-apply-1','pine-final-view-1','pine-final-cost-1',
      'pine-motion-visual-final3','pine-final-restore-1','pine-final-fresh-audit-1']
receipts={n:read(ROOT/'gates/mcp'/n/'result.json') for n in runs}
assert all(r['result']!='FAIL' for r in receipts.values())
restore=receipts['pine-final-restore-1'];fresh=receipts['pine-final-fresh-audit-1']
assert restore['result']=='PINE_FINAL_RESTORE_PASS' and fresh['result']=='PINE_FINAL_AUDIT_PASS'
assert restore['pid']!=fresh['pid'] and not fresh['candidate_referencers']
assert restore['actors']==fresh['actors']==334 and not restore['dirty_after'] and not fresh['dirty_after']
for name in ['pine-final-cost-1','pine-motion-visual-final3']:
    r=receipts[name]
    assert r['result']=='DIAGNOSTIC_PASS' and not r['restore_errors']
    assert r['restored_camera']==r['original_camera'] and r['dirty_after']==r['dirty_before']
    before=json.loads(gzip.decompress((ROOT/'gates/mcp'/name/'world-before.json.gz').read_bytes()))
    after=json.loads(gzip.decompress((ROOT/'gates/mcp'/name/'world-after.json.gz').read_bytes()))
    assert before==after
for name in ['native-1','fresh-1']:
    r=read(WORK/name/'editor-exit.json');assert r['normal_exit'] and r['process_absent']
expected=read(ROOT/'gates/pine-cluster-native/content-after-save.json')
actual={p.relative_to(CONTENT).as_posix():sha(p) for p in CONTENT.rglob('*') if p.suffix in ['.uasset','.umap']}
assert actual==restore['packages']==fresh['packages'] and len(actual)==1220
changed=[k for k in actual if actual[k]!=expected[k]]
assert changed==['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
assert actual[changed[0]]==profile['final_candidate']['restored_map_sha256']
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/k)==v for k,v in unrelated.items())
builder='unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
assert (ROOT/builder).read_bytes().startswith(subprocess.check_output(['git','show','815ccedf:'+builder],cwd=ROOT))
cost=read(WORK/'cost-summary.json')
csvs=[]
for row in cost['profiles']:
    p=CONTENT.parent/'Saved/Profiling/CSV'/row['file'];assert sha(p)==row['sha256'];csvs.append(p)
assert len(csvs)==6 and all(1<v<1.2 for v in cost['pairs_ms'])
visual=ROOT/'gates/mcp/pine-motion-visual-final3';frames=[]
for row in read(visual/'capture-times.json'):
    name=row['name'];meta=read(visual/(name+'.json'))
    pos=[meta['cameraLocation'][k] for k in ['x','y','z']]
    requested=[row['requested_camera']['location'][k] for k in ['x','y','z']]
    assert math.dist(pos,requested)<.00001 and meta['cameraFOV']==90
    assert not meta['labeledActors'] and meta['grid']['spacingCm']==0
    with Image.open(visual/(name+'.png')) as im:assert im.size==(2038,788)
    frames.append(dict(name=name,distance_m=math.dist(pos,[12300,-19400,4600])/100,sha256=sha(visual/(name+'.png'))))
assert len(frames)==48 and frames[0]['distance_m']<31 and frames[-1]['distance_m']>179
assert all(b['distance_m']>=a['distance_m']-.001 for a,b in zip(frames,frames[1:]))
write(OUT/'motion.json',dict(frames=frames,scope='48 native monoscopic samples, approximately1.5fps; no continuous/stereo/actual per-instance LOD acceptance'))
shutil.copyfile(visual/'native-047.png',OUT/'rejected-far.png')
shutil.copyfile(ROOT/'gates/mcp/pine-motion-visual-3/native-045.png',OUT/'saved-partial-far.png')
shutil.copyfile(WORK/'cycle-3-rim/rim-flight-wide.png',OUT/'rejected-rim.png')
write(OUT/'performance.json',cost)
write(OUT/'preservation.json',dict(result='REJECTED_THIRD_TRIAL_RESTORED_AND_FRESH_VERIFIED',actors=334,
    packages=1220,changed_packages=changed,unchanged_non_map_packages=1219,map_sha256=actual[changed[0]],
    pose_errors=restore['preservation_after'],candidate_referencers=[],visual_cycles_used=3,
    maximum_visual_cycles=3,unrelated_preserved=unrelated,AAA_accepted=False))
files=list(WORK.rglob('*'))+csvs
for n in runs:files+=list((ROOT/'gates/mcp'/n).rglob('*'))
files+=[ROOT/builder,Path(__file__)]+[ROOT/'scripts/game'/n for n in
    ['pine_forest_final.py','pine_forest_trial.py','pine_forest_trial.json','pine_forest_motion.py','capture_pine_motion.ps1','capture_environment_views.ps1']]
files+= [ROOT/'gates/mcp/pine-motion-visual-3/native-045.png',ROOT/'gates/mcp/pine-motion-visual-3/native-045.json',
          ROOT/'gates/pine-cluster-native/content-after-save.json']
files=sorted(set(p for p in files if p.is_file()))
inventory={p.relative_to(ROOT).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for n,row in inventory.items():
        data=z.read(n);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
write(OUT/'index.json',dict(files=inventory,evidence_zip_sha256=sha(OUT/'evidence.zip')))
print(json.dumps(dict(payloads=len(files),bytes=sum(v['bytes'] for v in inventory.values()),archive=str(OUT))))
