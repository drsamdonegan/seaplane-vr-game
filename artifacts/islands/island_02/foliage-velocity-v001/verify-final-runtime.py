"""Verify final package defaults, native startup and camera samples."""
from pathlib import Path
import csv,hashlib,json,math,re,shutil,statistics
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
OUT=R/'gates/journey-package/runtime-aaa191-velocity-delivery-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(OUT/'review-plan.json');result=read(OUT/'result.json');assert result['exit_code']==0
assert result['result']=='PACKAGED_DIAGNOSTIC_EXITED'
assert sha(Path(plan['package_receipt']))==plan['package_sha256']
assert sha(OUT/'Binaries/commands.txt')==plan['commands_sha256']
log=(OUT/'game.log').read_text(errors='replace');calls=[s for s in log.splitlines() if "Called 'SetInitialLocationAndRotation " in s]
assert len(calls)==3;startup=log.split(calls[0],1)[0]
queries={}
expected=read(H/'timing-summary.json')['baseline_queries'];expected['r.Velocity.EnableVertexDeformation']='0'
for q in plan['queries']:
 hits=re.findall(r'\[\s*50\]'+re.escape(q)+r' = "([^"]+)"',startup)
 assert len(hits)==1,(q,hits);queries[q]=hits[0]
assert queries==expected,(queries,expected)
assert re.search(r'\[\s*50\]r\.Velocity\.EnableVertexDeformation = "0"\s+LastSetBy: SystemSettingsIni',startup)
settings=re.findall(r'\]\s*r\.Velocity\.EnableVertexDeformation = "([^"]+)"',log)
assert settings==['0']*5,settings
assert 'Fatal error:' not in log and 'JOURNEY_BOOT_REFUSED' not in log
assert 'one_possessed_explorer=true one_independent_aircraft=true' in log
gangway=re.search(r'GANGWAY_STATE state=(\d+) progress_deg=([-\d.]+) reason=([^\r\n]*)',log)
assert gangway and gangway[1]=='0'
assert 'Pinned hinge and bidirectional aircraft binding required' not in log
rival=re.search(r'RIVAL_READY parts=(\d+) airborne=true\s+patrol_center=([^\r\n]+)',log)
assert rival and int(rival[1])>0
views=[]
for spec,line in zip(plan['views'],calls):
    q=spec['pose'];assert q['camera_command'].removeprefix('ke DebugCameraController ') in line and '(1 succeeded)' in line
    src=OUT/'User/Saved/Profiling/CSV'/spec['csv']
    with src.open(newline='',encoding='utf-8-sig') as f:raw=list(csv.reader(f))
    assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2]
    rows=[dict(zip(header,row)) for row in raw[1:-2]];assert len(rows)==600
    meta=raw[-1]
    for k,v in [('systemresolution.resx','1600'),('systemresolution.resy','900'),('rhiname','D3D11')]:assert meta[meta.index('['+k+']')+1]==v
    pitch,yaw,_=map(math.radians,q['rotation_deg']);forward=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
    ep=max(abs(float(row['View/'+axis])-q['position_cm'][i]) for row in rows for i,axis in enumerate(['PosX','PosY','PosZ']))
    ed=max(abs(float(row['View/'+axis])-forward[i]) for row in rows for i,axis in enumerate(['ForwardX','ForwardY','ForwardZ']))
    assert ep<.02 and ed<.001
    summary={k:statistics.median(float(row[k]) for row in rows) for k in ['GPUTime','FrameTime','GPU/Prepass','GPU/RenderVelocities','GPU/ShadowDepths','GPU/Basepass']}
    image=OUT/'Frames'/(spec['name']+'.png');assert image.exists()
    shutil.copyfile(image,H/('delivered-'+image.name));shutil.copyfile(src,H/src.name)
    views.append(dict(name=spec['name'],frames=600,metrics_median_ms=summary,maximum_camera_position_error_cm=ep,
        maximum_camera_direction_error=ed,csv_sha256=sha(src),image_sha256=sha(image)))
config=read(H/'delivery-config.json');assert sha(Path(config['config']))==config['after_sha256']
for row in read(H/'unrelated-before.json')+read(H/'external-before.json'):assert sha(R/row['path'])==row['sha256'],row['path']
proof=dict(result='DELIVERED_DEFAULT_SETTING_STARTUP_AND_VIEWS_VERIFIED',exit_code=0,
    queries=queries,setting_sequence=settings,setting_source='SystemSettingsIni',views=views,
    initial_player_and_aircraft=True,initial_gangway=gangway[0],rival=rival[0],
    package_sha256=plan['package_sha256'],scope=plan['scope'],whole_goal_accepted=False)
(H/'delivery-runtime.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({k:v for k,v in proof.items() if k not in ['queries','scope']}))
