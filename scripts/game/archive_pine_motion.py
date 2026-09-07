"""Verify and archive native editor forest diagnosis, including failed controls."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import math
import shutil
import subprocess
import zipfile
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'gates/pine-forest-motion'
OUT=ROOT/'docs/audits/2026-09-08-pine-motion'
CONTENT=ROOT/'unreal/SeaplaneVR/Content'


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def write(p,value):
    p.write_text(json.dumps(value,indent=2),encoding='utf-8')


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def csv_summary(p):
    rows=list(csv.reader(p.open()))
    metadata=dict(zip(rows[-1][::2],rows[-1][1::2]))
    assert metadata['[HasHeaderRowAtEnd]']=='1'
    # UE appends newly encountered columns during capture. Its final header is
    # authoritative; the initial columns must remain an identical prefix.
    header=rows[-2]
    assert header[:len(rows[0])]==rows[0] and len(set(header))==len(header)
    raw=rows[1:-2]
    assert len(raw)>200 and 5.5<float(metadata['[captureduration]'])<6.5
    samples=raw[5:-5]
    stats={}
    for key in ['FrameTime','GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass',
            'GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']:
        index=header.index(key)
        assert all(len(row)>index for row in samples)
        a=np.array([float(row[index] or 0) for row in samples])
        assert np.isfinite(a).all() and a.min()>=0
        stats[key]=dict(median=float(np.median(a)),p95=float(np.percentile(a,95)),min=float(a.min()),max=float(a.max()))
    assert stats['GPUTime']['min']>0
    return dict(file=p.name,sha256=sha(p),raw_frames=len(raw),kept_frames=len(samples),
        discard_first_and_last_frames=5,stats=stats,metadata=metadata)


OUT.mkdir(parents=True,exist_ok=True)
assert not (OUT/'evidence.zip').exists(),'Preserve completed archive'
runs=['pine-motion-inspect-1','pine-motion-inspect-2','pine-motion-profile-1','pine-motion-profile-2',
    'pine-motion-profile-3','pine-motion-visual-1','pine-motion-visual-2','pine-motion-visual-3','pine-motion-cost-1']
receipts={name:read(ROOT/'gates/mcp'/name/'result.json') for name in runs}
for name in ['pine-motion-profile-3','pine-motion-visual-3','pine-motion-cost-1']:
    r=receipts[name]
    assert r['result']=='DIAGNOSTIC_PASS' and not r['restore_errors'] and not r['dirty_after']
    assert r['restored_camera']==r['original_camera']
    before=json.loads(gzip.decompress((ROOT/'gates/mcp'/name/'world-before.json.gz').read_bytes()))
    after=json.loads(gzip.decompress((ROOT/'gates/mcp'/name/'world-after.json.gz').read_bytes()))
    assert before==after and len(before['actors'])==334
assert receipts['pine-motion-visual-2']['result']=='FAIL'
assert len(list((ROOT/'gates/mcp/pine-motion-visual-1').glob('frame-*.png')))==1
assert read(WORK/'native-1/editor-exit.json')['normal_exit']
assert read(WORK/'native-1/editor-exit.json')['process_absent']
expected=read(ROOT/'gates/pine-forest-trial/content-after-fresh.json')
actual={p.relative_to(CONTENT).as_posix():sha(p) for p in CONTENT.rglob('*') if p.is_file() and p.suffix in ['.uasset','.umap']}
assert len(actual)==1215 and actual==expected
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/p)==value for p,value in unrelated.items())
builder='unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
assert (ROOT/builder).read_bytes().startswith(subprocess.check_output(['git','show','67b76ae3:'+builder],cwd=ROOT))

profiles={name:[csv_summary(CONTENT.parent/'Saved/Profiling/CSV'/(name+'-'+str(i)+'.csv'))
    for i in range(count)] for name,count in [('pine-motion-profile-3',3),('pine-motion-cost-1',6)]}
cost=profiles['pine-motion-cost-1']
deltas=[cost[i]['stats']['GPUTime']['median']-cost[i+1]['stats']['GPUTime']['median'] for i in [0,2,4]]
summary=dict(scope='Monoscopic D3D11 SM5 WindowsEditor RTX3070; whole scene, no play/physics/stereo/native90 acceptance',
    viewport_pixels=[2038,788],screen_percentage_during_diagnosis=100,
    static_distances_m=[30,80,180],profiles=profiles,visibility_pair_gpu_median_differences_ms=deltas,
    visibility_control='Visible minus hidden64-tree HISM,3pairs at80m; no per-tree or whole-island extrapolation',
    actual_per_instance_lod_unobserved=True)
write(OUT/'performance.json',summary)

visual=ROOT/'gates/mcp/pine-motion-visual-3'
frames=[]
for row in read(visual/'capture-times.json'):
    name=row['name']
    meta=read(visual/(name+'.json'))
    location=[meta['cameraLocation'][k] for k in ['x','y','z']]
    requested=[row['requested_camera']['location'][k] for k in ['x','y','z']]
    assert math.dist(location,requested)<0.00001 and meta['cameraFOV']==90
    assert not meta['labeledActors'] and meta['grid']['spacingCm']==0
    with Image.open(visual/(name+'.png')) as image:
        assert image.size==(2038,788)
    frames.append(dict(name=name,distance_m=math.dist(location,[12300,-19400,4600])/100,
        native_png_sha256=sha(visual/(name+'.png')),host_request_seconds=row['request_host_seconds']))
assert len(frames)==46 and frames[0]['distance_m']<31 and frames[-1]['distance_m']>179
assert all(b['distance_m']>=a['distance_m']-0.001 for a,b in zip(frames,frames[1:]))
assert len(set(x['engine_frame'] for x in receipts['pine-motion-visual-3']['samples']))>1000
write(OUT/'motion.json',dict(frames=frames,scope='46 samples of a moving editor camera; ~1.5fps image sampling cannot pass continuous or stereo LOD smoothness',
    automatic_foliage_lod=True,known_excluded_controls={'visual-1':'Reentrant Slate during screenshot shader preparation;69requests/onefile. Native restoration PASS is not visual PASS.',
        'visual-2':'Reentry fixed; screenshot preparation stalls9-10s perframe. Twoimages; correctly FAIL.'}))
for distance,label in [(30,'near'),(80,'middle'),(180,'far')]:
    row=min(frames,key=lambda x:abs(x['distance_m']-distance))
    shutil.copyfile(visual/(row['name']+'.png'),OUT/(label+'.png'))
write(OUT/'preservation.json',dict(result='DIAGNOSTIC_AND_PRESERVATION_PASS',actors=334,packages=1215,
    all_package_bytes_unchanged=True,unrelated_preserved=unrelated,full_world_restored=True,
    visual_trial_cycles_still=2,maximum_visual_trial_cycles=3,no_scene_asset_or_config_saves=True,
    map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap']))
files=list(WORK.rglob('*'))
for name in runs:
    files+=list((ROOT/'gates/mcp'/name).rglob('*'))
files+=[ROOT/'scripts/game/pine_forest_motion.py',ROOT/'scripts/game/capture_pine_motion.ps1',Path(__file__),ROOT/builder]
files+=[CONTENT.parent/'Saved/Profiling/CSV'/row['file'] for value in profiles.values() for row in value]
files=sorted(set(p for p in files if p.is_file()))
inventory={p.relative_to(ROOT).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for p in files:
        archive.write(p,p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as archive:
    for name,row in inventory.items():
        data=archive.read(name)
        assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
write(OUT/'index.json',dict(files=inventory,evidence_zip_sha256=sha(OUT/'evidence.zip')))
print(json.dumps(dict(files=len(files),bytes=sum(x['bytes'] for x in inventory.values()),gpu_visible_minus_hidden_ms=deltas,
    all1215packages_unchanged=True,archive=str(OUT)),indent=2))
