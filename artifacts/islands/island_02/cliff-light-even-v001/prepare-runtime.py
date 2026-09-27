"""Prepare native packaged debug-camera review, never move the player or aircraft."""
from pathlib import Path
import json, math, sys, subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game'); H=Path(__file__).parent
run=sys.argv[1]; names=sys.argv[2:]
assert run.replace('-','').isalnum() and names
out=R/'gates/journey-package'/run
storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists()
storage.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
views=json.loads((R/'scripts/game/new_island_art_views.json').read_text())['views']
views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides'])
views.update(camp_arrival=dict(position=[-9,215,2.8],target=[9,236,4]),canopy_detail=dict(position=[77,196,72],target=[65,224,48]))
views.update(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),shore_detail=dict(position=[16,221,1.5],target=[25,226,.6]))
views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]))
views.update(jetty_close=dict(position=[4,219,1.55],target=[0,220,.15]),jetty_deck=dict(position=[.7,211,2.1],target=[0,222,.45]))

views.update(pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]))

views.update(contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]))

views.update(bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]))
t=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())['world_transform']
a=math.radians(t['yaw_deg'])
def world(v):
 x,y,z=v; return [t['location_cm'][0]+100*(x*math.cos(a)-y*math.sin(a)),t['location_cm'][1]+100*(x*math.sin(a)+y*math.cos(a)),t['location_cm'][2]+100*z]
views.update(reef_close=dict(position=[30,208,3.2],target=[37,217,-1]),reef_broad=dict(position=[-4,181,14],target=[30,217,-1]))
views.update(leaf_close=dict(position=[72,198,53],target=[65,204,53]))
views.update(stone_close=dict(position=[35,213,1.05],target=[37,217,-1]))
views.update(grass_mid=dict(position=[-18,225,3.1],target=[-25,234,1.6]))
views['interior_oblique']=dict(position=[-24,116,68],target=[0,187,-3])
views['home_sky']=dict(position=[0,0,0],target=[0,1,0])
views.update(shore_close=dict(position=[15,228,1.7],target=[20,222,0]),shore_float=dict(position=[20,209,1.4],target=[18,230,2.5]))
views['home_water']=dict(position=[0,0,0],target=[0,1,0])
views.update(dict(pilot_close=dict(position=[69,193,51],target=[67,198,51]),pilot_mid=dict(position=[83,184,49],target=[67,198,48])))
views.update(barrel_detail=dict(position=[2.6,219.2,.95],target=[.72,218.52,.08]),camp_close=dict(position=[18,237,3.1],target=[14,234,2.4]))
views.update(jetty_overview=dict(position=[10,212,10],target=[0,227,.5]),jetty_deck=dict(position=[.5,217,2.5],target=[0,226,.45]),jetty_shore=dict(position=[6,238,4],target=[0,232,.7]))
views.update(camp_close=dict(position=[18,230,3.1],target=[14,234,2.4]),cloth_detail=dict(position=[16.7,232.6,2.8],target=[14.9,234,2.65]))
views.update(arch=dict(position=[0,-28,2.6],target=[0,115,7]),exit=dict(position=[0,104,2.6],target=[0,-180,10]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]))
views.update(overhead=dict(position=[0,175,95],target=[0,175,0]),mouth=dict(position=[0,70,2.6],target=[0,-180,10]),aerial=dict(position=[0,345,125],target=[0,165,20]))
views.update(coast_west=dict(position=[-255,150,65],target=[-120,145,-3]),coast_entrance=dict(position=[60,-40,28],target=[10,58,-1]))
views.update(json.loads((H.with_name('coast-continuity-v001')/'views.json').read_text()))
views.update(json.loads((H.with_name('camp-geometry-v002')/'views.json').read_text()))
views.update(json.loads((H.with_name('cliff-light-coverage-v001')/'views.json').read_text()))
for name in json.loads((H/'home-views.json').read_text()):views[name]=dict(position=[0,0,0],target=[0,1,0])
commands=[]; records=[]
def at(frame,command): commands.append('DEFER '*frame+command)
# Avoid flooding FORCELOGFLUSH with one displayed profiler event per queued
# deferred command on every captured frame. CSV data and native camera-call logs remain.
commands.append('log LogCsvProfiler Warning');commands.append('csv.Benchmark 0')
at(60,'ToggleDebugCamera')
at(90,'r.GPUCsvStatsEnabled 1')
for i,name in enumerate(names):
 v=views[name];p=world(v['position']);q=world(v['target']);d=[q[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 if name=='home_water':p=[6000,-15500,290];rot=[-25,155,0]
 if name.startswith('home_') and name!='home_sky':
  hv=json.loads((H/'home-views.json').read_text())[name];p=hv['position_cm'];d=[hv['target_cm'][j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 if name=='home_sky':p=[6000,-15500,290];rot=[math.degrees(math.atan2(3710,math.hypot(-8213.43,3830.4))),155,0]
 frame=120+i*1000
 command='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2])
 at(frame,command)
 at(frame+210,'SHOT SHOWUI filename='+str(out/(name+'-camera-proof.png')).replace('\\','/')+' -nosuffix')
 at(frame+220,'ke DebugCameraController ToggleDisplay')
 at(frame+240,'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix')
 at(frame+260,'csvprofile STARTFILE='+run+'-'+name)
 at(frame+280,'csvprofile FRAMES=600')
 at(frame+960,'ke DebugCameraController ToggleDisplay')
 records.append(dict(name=name,local=v,position_cm=p,rotation_deg=rot,camera_command=command,warmup_frames=280,csv_frames=600))
at(120+len(names)*1000,'QUIT')
(out/'Binaries').mkdir()
(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
(out/'review-plan.json').write_text(json.dumps(dict(views=records,scope='Packaged monoscopic diagnostic camera only. Controller class is DebugCameraController; player, aircraft, inputs and authored scene stay unmodified. No flown arrival or VR acceptance.'),indent=2))
print(out)
