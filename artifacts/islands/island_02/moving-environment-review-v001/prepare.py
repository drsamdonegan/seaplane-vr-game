"""Current-package full orbit and offshore-to-jetty diagnostic camera paths."""
from pathlib import Path
import math,json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];run='runtime-aaa153-motion-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H.with_name('integrated-view-audit-v001')/'baseline.json')
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in b['saved']['packages'].items():assert sha(R/p)==d
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==b['saved']['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==b['saved']['built_data_sha256']
b.update(parent=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),previous_turn='PROGRESS: nine new current-package views reviewed; three exterior wash variants rejected; actual shoreline data retained. Production restored.')
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
t=read(H.with_name('massing-v035')/'runtime-config.json')['world_transform'];angle=math.radians(t['yaw_deg'])
def world(v):
 x,y,z=v;return [t['location_cm'][0]+100*(x*math.cos(angle)-y*math.sin(angle)),t['location_cm'][1]+100*(x*math.sin(angle)+y*math.cos(angle)),t['location_cm'][2]+100*z]
knots=[[0,-120,3],[0,-20,3],[0,55,2.6],[0,105,2.6],[0,160,2.2],[6,195,1.7],[5,212,1.6]]
def path(u):
 f=max(0,min(1,u))*(len(knots)-1);i=min(int(f),len(knots)-2);v=f-i;a,b,c,d=[knots[max(0,min(len(knots)-1,j))] for j in (i-1,i,i+1,i+2)]
 return [.5*(2*b[k]+(-a[k]+c[k])*v+(2*a[k]-5*b[k]+4*c[k]-d[k])*v*v+(-a[k]+3*b[k]-3*c[k]+d[k])*v*v*v) for k in range(3)]
cmd=['log LogCsvProfiler Warning','csv.Benchmark 0'];poses=[];shots=[];groups=[]
def at(frame,text):cmd.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay')
for name,count,start,warm in [('orbit',121,400,120),('traverse',181,1400,1200)]:
 group=[]
 for i in range(count):
  u=i/(count-1)
  if name=='orbit':
   a=-math.pi/2+2*math.pi*u;p=[250*math.cos(a),165+250*math.sin(a),150];aim=[0,165,22]
  else:
   p=path(u);ahead=path(min(1,u+.1));mix=max(0,(u-.85)/.15);aim=[ahead[k]*(1-mix)+[0,234,2.2][k]*mix for k in range(3)]
  local=p;p=world(p);q=world(aim);d=[q[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
  frame=warm if i==0 else start+i*5
  c='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);at(frame,c)
  record=dict(group=name,index=i,frame=frame,local_m=local,position_cm=p,rotation_deg=rot);group.append(record);poses.append(record)
  label='%s%03d'%(name,i);capture=start+3 if i==0 else frame+3;at(capture,'SHOT SHOWUI filename='+str(out/(label+'.png')).replace('\\','/')+' -nosuffix');shots.append(dict(name=label,group=name,pose_index=i,position_cm=p,rotation_deg=rot,capture_frame=capture))
 frames=(count-1)*5+60;at(start-2,'csvprofile STARTFILE='+run+'-'+name);at(start,'csvprofile FRAMES='+str(frames));groups.append(dict(name=name,poses=group,csv_frames=frames,csv_name=run+'-'+name+'.csv'))
at(2440,'QUIT');(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(cmd)+'\n')
plan=dict(views=shots,poses=poses,groups=groups,expected_camera_calls=len(poses),scope='Current packaged monoscopic diagnostic camera: full360degree aerial orbit and offshore-through-arch-to-jetty path.302native captures,1620CSVframes expected. Camera movement is frame-stepped; screenshots can stall rendering. Not player/aircraft movement, flight/taxi controls, continuous realtime footage, VR or frame-pacing acceptance.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(H/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');print(out)
