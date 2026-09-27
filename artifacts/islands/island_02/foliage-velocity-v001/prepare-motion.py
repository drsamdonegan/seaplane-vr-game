"""Consecutive native motion samples of both islands, original and candidate."""
from pathlib import Path
import hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
RUN='runtime-aaa191-velocity-motion-1';OUT=R/'gates/journey-package'/RUN
STORE=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/RUN
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
timing=read(H/'timing-summary.json')
assert timing['result']=='VELOCITY_CAMERA_SETTING_AND_TIMING_VERIFIED'
assert all(c['metrics']['GPUTime']['reduction_percent']>10 for c in timing['comparisons'])
for p,s in timing['protected'].items():assert sha(Path(p))==s,p
assert not OUT.exists() and not STORE.exists();STORE.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{OUT}' -Target '{STORE}' | Out-Null"],check=True)
(OUT/'Binaries').mkdir();(OUT/'Frames').mkdir()
home=read(R/'gates/journey-package/runtime-aaa186-home-approach-1/review-plan.json')['poses'][240:600:2]
island=read(R/'gates/journey-package/runtime-aaa181-even-motion-1/review-plan.json')['poses']
assert len(home)==len(island)==180
commands=['log LogCsvProfiler Warning','csv.Benchmark 0'];phases=[]
def at(f,c):commands.append('DEFER '*f+c)
at(50,'r.Velocity.EnableVertexDeformation');at(60,'ToggleDebugCamera')
at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay')
for mode,value in [('original',2),('candidate',0)]:
 for place,source in [('home',home),('island02',island)]:
    name=mode+'-'+place;start=120+len(phases)*480
    poses=[dict(index=i,position_cm=q['position_cm'],rotation_deg=q['rotation_deg'],camera_command=q['camera_command']) for i,q in enumerate(source)]
    frames=OUT/'Frames'/name;frames.mkdir()
    for q in poses:
        i=q['index'];q['screenshot_command']='SHOT filename='+(frames/f'Frame{i:05d}.png').as_posix()+' -nosuffix'
        lines=[q['camera_command'],q['screenshot_command']]
        if i+1<len(poses):lines.append('DEFER EXEC '+(OUT/'Binaries'/f'{name}-{i+1:04d}.txt').as_posix())
        (OUT/'Binaries'/f'{name}-{i:04d}.txt').write_text('\n'.join(lines)+'\n')
    at(start,f'r.Velocity.EnableVertexDeformation {value}');at(start+2,poses[0]['camera_command'])
    at(start+230,'r.Velocity.EnableVertexDeformation')
    csvname=RUN+'-'+name
    at(start+238,'csvprofile STARTFILE='+csvname);at(start+240,'csvprofile FRAMES=210')
    at(start+245,'EXEC '+(OUT/'Binaries'/f'{name}-0000.txt').as_posix())
    phases.append(dict(name=name,setting=value,poses=poses,csv=csvname+'.csv',csv_frames=210,first_step_frame=start+245))
at(2040,'r.Velocity.EnableVertexDeformation 2');at(2042,'r.Velocity.EnableVertexDeformation');at(2045,'QUIT')
(OUT/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(run=RUN,phases=phases,fixed_fps=30,protected=timing['protected'],commands={p.name:sha(p) for p in (OUT/'Binaries').glob('*.txt')},scope='Current H182 package, four6second consecutive native camera clips, original/candidate at home and second-island west lagoon. Fixed1/30s simulation, mono1600x900. PNG capture overhead means these frames are not performance evidence. No input-driven flight/headset acceptance.')
(OUT/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
launcher=(H/'launch-package.ps1').read_text().replace('runtime-aaa191-foliage-velocity-1',RUN)
(H/'launch-motion.ps1').write_text(launcher)
print(RUN)
