"""Prepare a finite, unsaved packaged foliage diagnosis; never launches it."""
from pathlib import Path
import json,math
H=Path(__file__).parent;R=H.parents[3];OUT=H/'runtime-controls'
assert not (OUT/'launch.json').exists();(OUT/'Frames').mkdir(parents=True,exist_ok=True);(OUT/'Binaries').mkdir(exist_ok=True)
view=json.loads((H/'views.json').read_text())['home_shore_wide'];p=view['position_cm'];d=[b-a for a,b in zip(p,view['target_cm'])];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
commands=['log LogCsvProfiler Warning'];states=[]
def at(frame,command):commands.append('DEFER '*frame+command)
at(60,'ToggleDebugCamera');at(80,'ke DebugCameraController ToggleDisplay')
at(100,'ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]))
for variable in ['foliage.ForceLOD','foliage.DensityScale','foliage.MinimumScreenSize','r.AllowOcclusionQueries']:at(105,variable)
changes=[('baseline',[]),('no_occlusion',['r.AllowOcclusionQueries 0']),('close_lod',['r.AllowOcclusionQueries 1','foliage.ForceLOD 0']),('close_terrain',['foliage.ForceLOD -1','r.ForceLOD 0']),('rebuilt',['r.ForceLOD -1','foliage.RebuildFoliageTrees'])]
for i,(name,control) in enumerate(changes):
 frame=120+i*150
 for cmd in control:at(frame,cmd)
 at(frame+120,'SHOT filename='+(OUT/'Frames'/(name+'.png')).as_posix()+' -nosuffix')
 states.append(dict(name=name,commands=control,frame=frame+120))
at(900,'QUIT');(OUT/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(archive='D:/SeaplaneVR-Builds/home-low-shore-1/archive/Windows',states=states,position_cm=p,rotation=rot,scope='Temporary packaged foliage visibility diagnosis at a fixed close shore camera. No saved settings/assets, no aircraft controls or flight tests.',owner_guard='Do not launch until ENGINE-AUDIO-REVIEW releases the native slot.')
(OUT/'plan.json').write_text(json.dumps(plan,indent=2));print('Prepared only. Audio slot release required before launch.')
