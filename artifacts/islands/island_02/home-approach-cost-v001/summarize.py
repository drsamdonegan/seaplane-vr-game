"""Verify actual per-frame camera sequence, then compare matched route sections."""
from pathlib import Path
import csv, hashlib, json, math, re, statistics, shutil
from PIL import Image

R=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=R/'artifacts/islands/island_02/home-approach-cost-v001'
OUT=R/'gates/journey-package/runtime-aaa186-home-approach-1'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

plan=read(OUT/'review-plan.json'); result=read(OUT/'result.json')
assert result['result']=='PACKAGED_APPROACH_CAPTURE_PASS' and result['exit_code']==0
assert sha(Path(plan['package_path']))==plan['package_sha256']
for name,digest in plan['commands'].items():assert sha(OUT/'Binaries'/name)==digest,name
log=(OUT/'game.log').read_text(errors='replace')
calls=[x for x in log.splitlines() if "Called 'SetInitialLocationAndRotation " in x]
assert len(calls)==plan['expected_camera_calls']
expected_calls=([plan['poses'][0]]+plan['poses'])*len(plan['phases'])
for line,q in zip(calls,expected_calls):
    assert q['camera_command'].removeprefix('ke DebugCameraController ') in line and '(1 succeeded)' in line
settings=[int(m[1]) for m in re.finditer(r'r.ScreenPercentage = "(\d+)"\s+LastSetBy: Console',log)]
assert settings==[100,50,100],settings
metrics=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/ShadowProjection','GPU/Prepass',
         'GPU/Translucency','GPU/Postprocessing','RHI/DrawCalls','RHI/PrimitivesDrawn',
         'TextureStreaming/DesiredDataLoadedPercent']
phases=[];max_pos=0;max_forward=0
for phase in plan['phases']:
    name=phase['name'];file=OUT/'User/Saved/Profiling/CSV'/(plan['run']+'-'+name+'.csv')
    raw=list(csv.reader(file.open(newline='',encoding='utf-8-sig')))
    assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1']
    header=raw[-2];rows=[dict(zip(header,row)) for row in raw[1:-2]]
    assert len(rows)==phase['csv_frames']==750
    metadata=raw[-1]
    assert metadata[metadata.index('[systemresolution.resx]')+1]=='1600'
    assert metadata[metadata.index('[systemresolution.resy]')+1]=='900'
    indices=[0]*5+list(range(720))+[719]*25
    for row,index in zip(rows,indices):
        q=plan['poses'][index]
        error=max(abs(float(row['View/'+k])-q['position_cm'][j]) for j,k in enumerate(['PosX','PosY','PosZ']))
        assert error<.02,(name,index,error);max_pos=max(max_pos,error)
        pitch,yaw,_=map(math.radians,q['rotation_deg'])
        v=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
        error=max(abs(float(row['View/'+k])-v[j]) for j,k in enumerate(['ForwardX','ForwardY','ForwardZ']))
        assert error<.001,(name,index,error);max_forward=max(max_forward,error)
        assert all(math.isfinite(float(row[k])) and float(row[k])>=0 for k in metrics)
    blocks=[]
    for start in range(0,720,120):
        # Exclude 10 initial/final frames and +/-5 frames around all sparse shots.
        usable=[i for i in range(start,start+120) if 10<=i<710 and all(abs(i-s)>5 for s in phase['shot_indices'])]
        assert len(usable)>=85
        stats={}
        for key in metrics:
            vals=sorted(float(rows[i+5][key]) for i in usable)
            stats[key]=dict(median=statistics.median(vals),p95=vals[math.ceil(.95*len(vals))-1],min=min(vals))
        blocks.append(dict(start_pose=start,end_pose=start+119,frames=len(usable),statistics=stats))
    images=[]
    for i in phase['shot_indices']:
        p=OUT/'Frames'/f'{name}-{i:04}.png'
        with Image.open(p) as im:assert im.size==(1600,900);im.verify()
        images.append(dict(pose=i,path=str(p),sha256=sha(p)))
        shutil.copyfile(p,H/p.name)
    shutil.copyfile(file,H/file.name)
    phases.append(dict(name=name,screen_percentage=phase['screen_percentage'],csv=file.name,sha256=sha(file),rows=750,blocks=blocks,images=images))
comparisons=[]
for i in range(6):
    a,b,c=[p['blocks'][i] for p in phases]
    baseline={k:statistics.mean([a['statistics'][k]['median'],c['statistics'][k]['median']]) for k in metrics}
    candidate={k:b['statistics'][k]['median'] for k in metrics}
    differences={k:baseline[k]-candidate[k] for k in metrics}
    drift=100*abs(a['statistics']['GPUTime']['median']-c['statistics']['GPUTime']['median'])/baseline['GPUTime']
    comparisons.append(dict(start_pose=a['start_pose'],end_pose=a['end_pose'],baseline=baseline,half_resolution=candidate,reductions=differences,gpu_reduction_percent=100*differences['GPUTime']/baseline['GPUTime'],gpu_bracket_drift_percent=drift))
report=dict(result='PACKAGED_APPROACH_POSES_AND_COST_VERIFIED',package_sha256=plan['package_sha256'],map_sha256=plan['map_sha256'],phases=phases,comparisons=comparisons,verified_frames=2250,distinct_route_poses=720,maximum_position_error_cm=max_pos,maximum_forward_error=max_forward,screen_percentage_log_values=settings,scope=plan['scope'],production_changed=False,whole_goal_accepted=False)
(H/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps([{k:v for k,v in c.items() if k not in ('baseline','half_resolution','reductions')}|dict(gpu_full=c['baseline']['GPUTime'],gpu_half=c['half_resolution']['GPUTime'],full_primitives=c['baseline']['RHI/PrimitivesDrawn'],half_primitives=c['half_resolution']['RHI/PrimitivesDrawn'],basepass=c['baseline']['GPU/Basepass'],shadow=c['baseline']['GPU/ShadowDepths']) for c in comparisons],indent=2))
