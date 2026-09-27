"""Verify stable actual camera samples and summarize native GPU material-event snapshots."""
from pathlib import Path
from collections import defaultdict
import csv,json,re,math,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OUT=R/'gates/journey-package/runtime-aaa189-foliage-profile-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(OUT/'review-plan.json');shutdown=read(OUT/'result.json');assert shutdown['result']=='PACKAGED_DIAGNOSTIC_LOGGED_SHUTDOWN_PROCESS_ABSENT' and shutdown['logged_requested_exit_status']==0
family=read(H.with_name('near-leaf-family-v001')/'family-inputs.json')
near_leaf_ids={re.search(r'M_Leaves(\d+)_',row['materials'][1])[1] for row in family}
far_leaf_ids={re.search(r'M_Leaves(\d+)_',row['materials'][3])[1] for row in family}
assert not near_leaf_ids & far_leaf_ids
assert sha(Path(plan['package_receipt']))==plan['package_sha256'] and sha(OUT/'Binaries/commands.txt')==plan['commands_sha256']
log=(OUT/'game.log').read_text(errors='replace');calls=[line for line in log.splitlines() if "Called 'SetInitialLocationAndRotation " in line];assert len(calls)==2
verified=[]
for spec,line in zip(plan['views'],calls):
    q=spec['pose'];assert q['camera_command'].removeprefix('ke DebugCameraController ') in line and '(1 succeeded)' in line
    src=OUT/'User/Saved/Profiling/CSV'/spec['csv'];raw=list(csv.reader(src.open(newline='',encoding='utf-8-sig')));assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2];rows=[dict(zip(header,x)) for x in raw[1:-2]];assert len(rows)==300
    metadata=raw[-1];assert metadata[metadata.index('[systemresolution.resx]')+1]=='1600' and metadata[metadata.index('[systemresolution.resy]')+1]=='900'
    pitch,yaw,_=map(math.radians,q['rotation_deg']);forward=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
    maxpos=max(abs(float(row['View/'+axis])-q['position_cm'][i]) for row in rows for i,axis in enumerate(['PosX','PosY','PosZ']));maxdir=max(abs(float(row['View/'+axis])-forward[i]) for row in rows for i,axis in enumerate(['ForwardX','ForwardY','ForwardZ']))
    assert maxpos<.02 and maxdir<.001,(spec['name'],maxpos,maxdir)
    dest=H/spec['csv'];shutil.copyfile(src,dest);shot=OUT/'Frames'/(spec['name']+'.png');assert shot.exists();shutil.copyfile(shot,H/shot.name)
    verified.append(dict(view=spec['name'],samples=300,maximum_position_error_cm=maxpos,maximum_forward_error=maxdir,csv=dest.name,csv_sha256=sha(dest),image=shot.name,image_sha256=sha(shot),viewed=True))
profiles=[];current=None
for line in log.splitlines():
    if 'GPU Profile for Frame ' in line:
        current=dict(frame=int(re.search(r'GPU Profile for Frame (\d+)',line)[1]),events=[]);profiles.append(current)
    if current is None or 'LogRHI: Display: ' not in line:continue
    text=line.split('LogRHI: Display: ',1)[1]
    if 'Frame Time ' in text:current['frame_ms']=float(re.search(r': ([\d.]+)ms',text)[1])
    m=re.match(r'^( *)([\d.]+)%\s+([\d.]+)ms(?: \+ [\d.]+ Wait)?\s{3}(.+)$',text)
    if not m:continue
    spaces,pct,ms,name=m.groups();indent=len(spaces)-max(0,4-len(pct));assert indent%3==0,(indent,line);level=indent//3
    current['events'].append(dict(level=level,percent=float(pct),inclusive_ms=float(ms),name=name))
assert len(profiles)==2
for profile,spec in zip(profiles,plan['views']):
    assert profile['frame']==spec['profile_frame']+1
    stack=[];category=defaultdict(float);leaves=[];passes=[]
    for i,event in enumerate(profile['events']):
        while stack and stack[-1]['level']>=event['level']:stack.pop()
        parents=[x['name'] for x in stack];name=event['name'];event['ancestors']=parents
        if name in ('BasePass','ShadowDepths','RenderVelocities(Opaque)') or name.startswith('PrePass '):passes.append(dict(name=name,inclusive_ms=event['inclusive_ms']))
        if name.startswith(('/Game/','/Engine/')) or re.search(r' \(\d+ instances\)$',name):
            assert i+1==len(profile['events']) or profile['events'][i+1]['level']<=event['level'],'Sum only terminal material events'
            passname=next((x for x in parents if x in ('BasePass','ShadowDepths','RenderVelocities(Opaque)') or x.startswith('PrePass ')),'other')
            if '/LeafSilhouette_' in name:
                leaf_id=re.search(r'M_Leaves(\d+)_',name)[1]
                if leaf_id in near_leaf_ids:role='mature_near_leaves'
                elif leaf_id in far_leaf_ids:role='mature_distant_leaves'
                else:role='other_leaf_material'
            elif '/TreeBreeze_' in name:role='wood_and_roots'
            elif '/HomeRefresh_' in name or name.startswith('MI_Home'):role='home_terrain_water'
            else:role='other_material'
            category[(passname,role)]+=event['inclusive_ms'];leaves.append(dict(name=name,pass_name=passname,role=role,inclusive_ms=event['inclusive_ms']))
        stack.append(event)
    assert any(x['name']=='BasePass' for x in passes) and any(x['name']=='ShadowDepths' for x in passes)
    profile.update(view=spec['name'],passes=passes,material_group_ms=[dict(pass_name=k[0],role=k[1],summed_rounded_inclusive_ms=round(v,4)) for k,v in sorted(category.items())],largest_material_events=sorted(leaves,key=lambda x:x['inclusive_ms'],reverse=True)[:20],scope='One GPU material-event snapshot, with diagnostic instrumentation. Values rounded to0.01ms; terminal event sums are approximate and exclude parent overhead. Names can be truncated. This is not a measured optimization or headset frame budget.')
    (H/(spec['name']+'-gpu-events.json')).write_text(json.dumps(profile,indent=2)+'\n');profile.pop('events')
    print(spec['name'],profile['frame_ms'],json.dumps(profile['material_group_ms']))
result=dict(result='PACKAGED_CAMERA_AND_SCENE_PROFILE_EVIDENCE_VERIFIED',shutdown=shutdown,cameras=verified,profiles=profiles,package_sha256=plan['package_sha256'],scope=plan['scope'],production_changed=False,whole_goal_accepted=False)
(H/'package-summary.json').write_text(json.dumps(result,indent=2)+'\n')
