"""Independent fixed-camera diagnostic using the latest audio delivery."""
from pathlib import Path
import json, math
H=Path(__file__).parent
OUT=H/'runtime-lods'
assert not (OUT/'launch.json').exists()
(OUT/'Frames').mkdir(parents=True,exist_ok=True)
(OUT/'Binaries').mkdir(exist_ok=True)
v=json.loads((H/'views.json').read_text())['home_shore_wide']
p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])]
rot=[math.degrees(math.atan2(d[2],math.hypot(*d[:2]))),math.degrees(math.atan2(d[1],d[0])),0]
commands=['log LogCsvProfiler Warning'];states=[]
def at(f,c):commands.append('DEFER '*f+c)
at(60,'ToggleDebugCamera');at(80,'ke DebugCameraController ToggleDisplay')
at(100,'ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]))
changes=[('baseline',[]),('lod1',['foliage.ForceLOD 1']),('lod2',['foliage.ForceLOD 2']),('lod3',['foliage.ForceLOD 3']),('no_dither',['foliage.ForceLOD -1','foliage.DitheredLOD 0'])]
for i,(name,control) in enumerate(changes):
 f=120+i*150
 for c in control:at(f,c)
 at(f+120,'SHOT filename='+(OUT/'Frames'/(name+'.png')).as_posix()+' -nosuffix')
 states.append(dict(name=name,commands=control,frame=f+120))
at(900,'QUIT')
(OUT/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
(OUT/'plan.json').write_text(json.dumps(dict(archive='D:/SeaplaneVR-Builds/engine-audio-worn-1/archive/Windows',states=states,position_cm=p,rotation=rot,scope='Temporary scenery LOD comparison. No saved settings/assets or aircraft controls.'),indent=2))
launcher=(H/'launch-runtime-controls.ps1').read_text().replace("'runtime-controls'","'runtime-lods'")
(H/'launch-runtime-lods.ps1').write_text(launcher)
print('Prepared distinct LOD run against current audio delivery.')
