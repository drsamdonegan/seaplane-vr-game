"""Verify the executed camera/setting protocol, then compare whole-frame GPU cost."""
from pathlib import Path
import csv,hashlib,json,math,re,shutil,statistics
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
OUT=R/'gates/journey-package/runtime-aaa191-foliage-velocity-1'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(OUT/'review-plan.json');shutdown=read(OUT/'result.json')
assert shutdown['result']=='PACKAGED_DIAGNOSTIC_EXITED' and shutdown['exit_code']==0
assert sha(OUT/'Binaries/commands.txt')==plan['commands_sha256']
for path,expected in plan['protected'].items(): assert sha(Path(path))==expected,path
log=(OUT/'game.log').read_text(errors='replace')
calls=[s for s in log.splitlines() if "Called 'SetInitialLocationAndRotation " in s]
assert len(calls)==6
startup_log=log.split(calls[0],1)[0]
queries={}
for name in plan['queries']:
    hits=re.findall(r'\[\s*50\]'+re.escape(name)+r' = "([^"]+)"',startup_log)
    assert len(hits)==1,(name,hits)
    queries[name]=hits[0]
assert queries['r.Velocity.EnableVertexDeformation']=='2'
assert queries['r.VelocityOutputPass']=='0'
settings=re.findall(r'\]\s*r\.Velocity\.EnableVertexDeformation = "([^"]+)"',log)
assert settings==['2','2','2','0','0','2','2','2','2','0','0','2','2','2','2'],settings
assert 'Fatal error:' not in log and 'Engine exit requested' in log
views=[]
metrics=['FrameTime','GPUTime','GameThreadTime','RenderThreadTime','GPU/Prepass',
 'GPU/RenderVelocities','GPU/ShadowDepths','GPU/Basepass','GPU/Translucency',
 'GPU/Distortion','GPU/Postprocessing','RHI/DrawCalls','GPUMem/LocalUsedMB']
for spec,line in zip(plan['views'],calls):
    q=spec['pose'];assert q['camera_command'].removeprefix('ke DebugCameraController ') in line
    assert '(1 succeeded)' in line
    src=OUT/'User/Saved/Profiling/CSV'/spec['csv']
    with src.open(newline='',encoding='utf-8-sig') as f: raw=list(csv.reader(f))
    assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2]
    rows=[dict(zip(header,x)) for x in raw[1:-2]];assert len(rows)==600
    metadata=raw[-1]
    for key,value in [('systemresolution.resx','1600'),('systemresolution.resy','900'),('rhiname','D3D11')]:
        assert metadata[metadata.index('['+key+']')+1]==value
    pitch,yaw,_=map(math.radians,q['rotation_deg'])
    forward=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
    maxpos=max(abs(float(row['View/'+axis])-q['position_cm'][i]) for row in rows for i,axis in enumerate(['PosX','PosY','PosZ']))
    maxdir=max(abs(float(row['View/'+axis])-forward[i]) for row in rows for i,axis in enumerate(['ForwardX','ForwardY','ForwardZ']))
    assert maxpos<.02 and maxdir<.001,(spec['name'],maxpos,maxdir)
    values={key:[float(row[key]) for row in rows] for key in metrics}
    values['GPU/DepthAndVelocity']=[a+b for a,b in zip(values['GPU/Prepass'],values['GPU/RenderVelocities'])]
    summary={key:dict(median=statistics.median(v),p95=sorted(v)[math.ceil(len(v)*.95)-1],
        minimum=min(v),maximum=max(v)) for key,v in values.items()}
    shot=OUT/'Frames'/(spec['name']+'.png');assert shot.exists()
    shutil.copyfile(src,H/src.name);shutil.copyfile(shot,H/shot.name)
    views.append(dict(name=spec['name'],phase=spec['phase'],samples=len(rows),metrics=summary,
        maximum_position_error_cm=maxpos,maximum_forward_error=maxdir,
        csv=src.name,csv_sha256=sha(src),image=shot.name,image_sha256=sha(shot)))
comparisons=[]
for i,index in [(0,719),(3,360)]:
    a,b,c=views[i:i+3];delta={}
    for key in values:
        baseline=(a['metrics'][key]['median']+c['metrics'][key]['median'])/2
        candidate=b['metrics'][key]['median'];change=baseline-candidate
        drift=abs(a['metrics'][key]['median']-c['metrics'][key]['median'])
        delta[key]=dict(baseline=baseline,candidate=candidate,reduction=change,
            reduction_percent=100*change/baseline if baseline else None,
            bracket_drift=drift,bracket_drift_percent=100*drift/baseline if baseline else None)
    comparisons.append(dict(view=f'approach_{index:03d}',metrics=delta))
result=dict(result='VELOCITY_CAMERA_SETTING_AND_TIMING_VERIFIED',shutdown=shutdown,
    baseline_queries=queries,setting_sequence=settings,views=views,comparisons=comparisons,
    protected=plan['protected'],production_changed=False,scope=plan['scope'])
(H/'timing-summary.json').write_text(json.dumps(result,indent=2)+'\n')
for c in comparisons:
    print(c['view'],json.dumps({k:c['metrics'][k] for k in ['GPUTime','GPU/Prepass','GPU/RenderVelocities','GPU/DepthAndVelocity']}))
print('queries',json.dumps(queries))
