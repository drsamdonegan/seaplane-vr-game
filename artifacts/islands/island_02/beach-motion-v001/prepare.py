"""Continuous per-frame native camera sequence; UE DUMPMOVIE records each rendered frame."""
from pathlib import Path
import json,hashlib,subprocess,math,sys
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-delivery-v001');kind=sys.argv[1];assert kind in ('pilot','shore')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if not (H/'baseline.json').exists():
 b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='progress: AAA176 delivered reviewed beach material and verified new selected package',saved=read(P/'production-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors']);b['pins']['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']=b['saved']['map_sha256'];(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
b=read(H/'baseline.json');s=b['saved'];package=read(Path(s['package']));assert sha(Path(s['package']))==s['package_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
run='runtime-aaa177-'+kind+'-movie-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run;assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True);(out/'Binaries').mkdir()
count=30 if kind=='pilot' else 720;poses=[]
def world(v):x,y,z=v;return [234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
def mix(a,b,u):return [x+(y-x)*u for x,y in zip(a,b)]
for i in range(count):
 if kind=='pilot':local=mix([4,230,2.8],[0,228,2.8],i/(count-1));target=[-15,215,-.8]
 else:
  segment=min(i//240,2);u=(i%240)/240;u=u*u*(3-2*u)
  points=[[32,209,2.6],[5,215,2.6],[-22,214,2.6],[-12,205,2.6]];aims=[[18,231,2.5],[0,234,4],[-60,164,12],[0,105,8]];local=mix(points[segment],points[segment+1],u);target=mix(aims[segment],aims[segment+1],u)
 p=world(local);aim=world(target);d=[aim[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0];command='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);poses.append(dict(index=i,position_cm=p,rotation_deg=rot,local_m=local,target_local_m=target,camera_command=command))
 lines=[command]
 if i+1<count:lines.append('DEFER EXEC '+str(out/'Binaries'/f'step{i+1:04}.txt').replace('\\','/'))
 (out/'Binaries'/f'step{i:04}.txt').write_text('\n'.join(lines)+'\n')
commands=['log LogCsvProfiler Warning','csv.Benchmark 0']
def at(frame,text):commands.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay');at(120,poses[0]['camera_command']);at(148,'csvprofile STARTFILE='+run);at(150,'csvprofile FRAMES='+str(count+30));at(155,'EXEC '+str(out/'Binaries/step0000.txt').replace('\\','/'));at(200+count,'QUIT');(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(kind=kind,run=run,poses=poses,expected_camera_calls=count+1,csv_frames=count+30,fixed_fps=30,camera_step_frames=1,nominal_motion_seconds=(count-1)/30,package_path=s['package'],package_sha256=s['package_sha256'],map_sha256=s['map_sha256'],commands={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (out/'Binaries').glob('*.txt')},scope='Packaged monoscopic diagnostic camera with one pose per rendered frame and fixed1/30s simulation timestep. DUMPMOVIE captures every rendered viewport frame. Offline capture wall time is not game performance or actual flight/taxi; no stereo/user acceptance.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(H/(kind+'-plan.json')).write_text(json.dumps(plan,indent=2)+'\n');print(run)
