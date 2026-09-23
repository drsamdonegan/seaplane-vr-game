"""Short current-package glide with a bounded rolling EXEC queue."""
from pathlib import Path
import json,math,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-facet-delivery-v001');run='runtime-aaa161-facet-motion-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),previous_turn='PROGRESS: AAA160 exact WaterFacet01 saved/fresh/package delivered; current package sun-motion review next.',saved=read(P/'production-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors'])
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in b['saved']['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==b['saved']['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==b['saved']['built_data_sha256']
package_path=R/'gates/journey-package/build-new-island-water-facet-1/package.json';package=read(package_path);assert package['result']=='PASS';assert sha(package_path)==b['saved']['package_sha256']
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256'],row['path']
b.update(package_sha256=sha(package_path),archive_payload_files_verified=len(package['package_files']))
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True);(out/'Binaries').mkdir()
t=read(H.with_name('massing-v035')/'runtime-config.json')['world_transform'];angle=math.radians(t['yaw_deg'])
def world(v):
 x,y,z=v;return [t['location_cm'][0]+100*(x*math.cos(angle)-y*math.sin(angle)),t['location_cm'][1]+100*(x*math.sin(angle)+y*math.cos(angle)),t['location_cm'][2]+100*z]
poses=[];shots=[]
for i in range(121):
 u=i/120;local=[13.6+.8*u,163,2.4];p=world(local);aim=world([local[0]-2.139250866583472,local[1]+.3056072666548,0]);d=[aim[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 c='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);name=f'glide{i:03d}'
 poses.append(dict(index=i,position_cm=p,rotation_deg=rot,local_m=local,camera_command=c))
 shots.append(dict(name=name,pose_index=i,position_cm=p,rotation_deg=rot))
 lines=[c,'DEFER '*2+'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix']
 if i<120:lines.append('DEFER '*5+'EXEC '+str(out/'Binaries'/f'step{i+1:03d}.txt').replace('\\','/'))
 (out/'Binaries'/f'step{i:03d}.txt').write_text('\n'.join(lines)+'\n')
cmd=['log LogCsvProfiler Warning','csv.Benchmark 0','t.MaxFPS 30']
def at(frame,text):cmd.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay');at(120,poses[0]['camera_command']);at(398,'csvprofile STARTFILE='+run);at(400,'csvprofile FRAMES=660');at(402,'EXEC '+str(out/'Binaries/step000.txt').replace('\\','/'));at(1120,'QUIT')
(out/'Binaries/commands.txt').write_text('\n'.join(cmd)+'\n')
plan=dict(views=shots,poses=poses,expected_camera_calls=122,csv_frames=660,target_fps_cap=30,nominal_camera_step_frames=5,nominal_glide_seconds=20,queue_design='Startup has8deferred commands. Each of121step files contains one camera command, one screenshot after2frames and at most one next EXEC after5frames. No preloaded302pose command backlog.',commands={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (out/'Binaries').glob('*.txt')},scope='Current packaged mono diagnostic camera,0.8m sun-facing lateral glide.121native sampled screenshots and660CSVframes; camera steps0.667cm. FPS capped30 to allow light animation to develop. Screenshot stalls can lengthen duration. Not continuous full-frame footage, performance profiling, player/aircraft movement or stereo acceptance.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(H/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(json.dumps(dict(run=str(out),poses=121,commands_bytes=sum(v['bytes'] for v in plan['commands'].values()),archive_files_verified=len(package['package_files']))))
