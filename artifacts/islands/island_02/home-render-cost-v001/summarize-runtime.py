"""Validate complete native CSVs at the requested camera poses and retain scoped timings."""
from pathlib import Path
import csv, hashlib, json, math, statistics, sys
from PIL import Image
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
run=R/'gates/journey-package'/sys.argv[1]
build_run=sys.argv[2] if len(sys.argv)>2 else 'new-island-sky-seam-1'
manifest=sys.argv[3] if len(sys.argv)>3 else 'production-manifest.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
camera_source=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Engine/Private/PlayerCameraManager.cpp')
camera_code=camera_source.read_text()
assert 'ViewPitchMin = -89.9f;' in camera_code and 'ViewPitchMax = 89.9f;' in camera_code
assert 'ViewRotation.Pitch = FMath::ClampAngle(ViewRotation.Pitch, InViewPitchMin, InViewPitchMax);' in camera_code
camera_limits=dict(source=str(camera_source),sha256=sha(camera_source),pitch_min=-89.9,pitch_max=89.9,scope='Engine debug-camera pitch clamp; requested pose is retained separately. All600actual forward vectors must match effective pose within original .001 tolerance.')
plan=read(run/'review-plan.json');results=[]
metrics=['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/ShadowProjection','GPU/Translucency','GPU/Postprocessing','RHI/DrawCalls','GPUMem/LocalUsedMB','TextureStreaming/DesiredDataLoadedPercent','PhysicalUsedMB']
for view in plan['views']:
 name=view['name'];p=run/'User/Saved/Profiling/CSV'/(run.name+'-'+name+'.csv')
 data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=data[-2]
 assert header[:len(data[0])]==data[0] and data[-1][:2]==['[HasHeaderRowAtEnd]','1']
 # UE appends columns when a stat first appears during capture. Earlier rows omit
 # those trailing columns; every metric used here must actually exist in every row.
 rows=data[1:-2];assert len(rows)==600 and all(len(data[0])<=len(row)<=len(header) for row in rows)
 optional={'GPU/ShadowDepths','GPU/ShadowProjection'} if view['diagnostic_settings']['ShowFlag.DynamicShadows']==0 else set()
 required=[m for m in metrics if m not in optional]+['View/PosX','View/PosY','View/PosZ','View/ForwardX','View/ForwardY','View/ForwardZ']
 assert all(header.index(k)<min(map(len,rows)) for k in required)
 def values(k):return [float(row[header.index(k)]) for row in rows]
 for i,k in enumerate(['View/PosX','View/PosY','View/PosZ']):assert max(abs(v-view['position_cm'][i]) for v in values(k))<.02
 effective_rotation=list(view['rotation_deg']);effective_rotation[0]=max(-89.9,min(89.9,effective_rotation[0]))
 pitch,yaw,_=map(math.radians,effective_rotation);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
 for i,k in enumerate(['View/ForwardX','View/ForwardY','View/ForwardZ']):assert max(abs(v-direction[i]) for v in values(k))<.001
 assert min(values('GPUTime'))>0
 metadata=data[-1];assert metadata[metadata.index('[systemresolution.resx]')+1]=='1600' and metadata[metadata.index('[systemresolution.resy]')+1]=='900'
 stats={}
 for k in metrics:
  if k in optional and k not in header:
   stats[k]=None;continue
  vals=values(k);assert all(math.isfinite(v) for v in vals);ordered=sorted(vals);stats[k]=dict(median=statistics.median(vals),p95=ordered[math.ceil(.95*len(ordered))-1],maximum=max(vals))
 shots={}
 for suffix in ['','-camera-proof']:
  shot=run/(name+suffix+'.png')
  if not shot.exists():continue
  with Image.open(shot) as im:
   assert im.size==(1600,900);shots[shot.name]=dict(sha256=sha(shot),size=im.size)
 results.append(dict(view=view,effective_rotation_deg=effective_rotation,frames=len(rows),csv_sha256=sha(p),statistics=stats,shots=shots))
record=dict(result='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED',run=run.name,map_sha256=read(H/manifest)['map_sha256'],package_sha256=sha(R/'gates/journey-package'/('build-'+build_run)/'package.json'),views=results,scope='600 frames per stationary diagnostic camera, 1600x900 monoscopic D3D11/SM5 on RTX3070. Native CSV confirms actual view pose. Deferred commands/logging may affect frame/CPU times; no input/flight/VR/90Hz acceptance.',whole_goal_accepted=False)
record['camera_limits']=camera_limits
record['disabled_pass_metadata']='The shadow-off diagnostic can omit GPU shadow columns because those render passes do not execute. Absent columns remain null; no zero timing is invented.'
(run/'metrics.json').write_text(json.dumps(record,indent=2))
print(json.dumps({x['view']['name']:{k:x['statistics'][k] for k in ['GPUTime','FrameTime','GPU/Basepass','GPU/ShadowDepths']} for x in results},indent=2))
