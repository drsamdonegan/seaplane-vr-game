"""Paired desktop rendering sample, then two farther scenery views. No aircraft input."""
from pathlib import Path
import math,json
H=Path(__file__).parent;view=json.loads((H/'views.json').read_text())['home_shore_wide'];p=view['position_cm'];q=view['target_cm'];d=[q[i]-p[i] for i in range(3)];length=math.hypot(d[0],d[1]);direction=[d[0]/length,d[1]/length,0]
rot=[math.degrees(math.atan2(d[2],length)),math.degrees(math.atan2(d[1],d[0])),0]
def camera(pos):return 'ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*pos,*rot[:2])
for variant,archive in [('baseline','engine-audio-worn-1'),('candidate','home-bank-plants-1')]:
 out=H/('cost-'+variant);assert not (out/'launch.json').exists();(out/'Frames').mkdir(parents=True,exist_ok=True);(out/'Binaries').mkdir(exist_ok=True)
 commands=[]
 def at(f,c):commands.append('DEFER '*f+c)
 at(60,'ToggleDebugCamera');at(80,'ke DebugCameraController ToggleDisplay');at(100,camera(p));at(200,'CsvProfile STARTFILE=aaa219-'+variant+'.csv');at(240,'CsvProfile FRAMES=720');at(1000,'SHOT filename='+(out/'Frames/near.png').as_posix()+' -nosuffix')
 for i,away in enumerate([1500,3500]):
  pos=[p[j]-direction[j]*away for j in range(3)];f=1050+i*180;at(f,camera(pos));at(f+130,'SHOT filename='+(out/'Frames'/('far'+str(i+1)+'.png')).as_posix()+' -nosuffix')
 at(1440,'QUIT');(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
 (out/'plan.json').write_text(json.dumps(dict(archive='D:/SeaplaneVR-Builds/'+archive+'/archive/Windows',scope='720-frame static desktop scenery cost and two farther bank views. No aircraft controls or flight test.',variant=variant,frame_window=[240,960],camera=p,far_offsets_cm=[1500,3500]),indent=2))
 src=(H/'launch-runtime-controls.ps1').read_text().replace("'runtime-controls'","('cost-'+$Variant)").replace("'-flat'","'-csvGpuStats','-flat'")
 # Use a parameterized single-run owner, with each variant writing a distinct gate.
 src='param([ValidateSet("baseline","candidate")][string]$Variant)\n'+src
 (H/'launch-cost.ps1').write_text(src)
print('Prepared only; package/runtime owner must finish first.')
