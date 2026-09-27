"""Read-only packaged home approach: full/half/full screen-percentage diagnostics."""
from pathlib import Path
import hashlib, json, math, subprocess

R = Path('C:/Users/User/Desktop/seaplane-vr-game')
H = R/'artifacts/islands/island_02/home-approach-cost-v001'
RUN = 'runtime-aaa186-home-approach-1'
OUT = R/'gates/journey-package'/RUN

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

baseline = read(H.with_name('home-render-cost-v001')/'baseline.json')
package_path = R/'gates/journey-package/build-new-island-sky-seam-1/package.json'
package = read(package_path)
assert package['result'] == 'PASS' and sha(package_path) == baseline['package_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap') == baseline['map_sha256']
storage = Path('D:/SeaplaneVR-Authoring/new-island/runtime')/RUN
assert not storage.exists() and not OUT.exists()
storage.mkdir()
subprocess.run(['powershell', '-NoProfile', '-Command',
                f"New-Item -ItemType Junction -Path '{OUT}' -Target '{storage}' | Out-Null"], check=True)
(OUT/'Binaries').mkdir()
(OUT/'Frames').mkdir()

anchors = [[-2000,60000,14000], [-2000,18000,4800], [-2000,-2000,800], [0,-12000,240]]
target = [7200,-17400,1800]
poses = []
count = 720
for i in range(count):
    t = 3*i/(count-1)
    segment = min(2, int(t)); u = t-segment
    p = [a+(b-a)*u for a,b in zip(anchors[segment], anchors[segment+1])]
    d = [target[k]-p[k] for k in range(3)]
    rot = [math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))), math.degrees(math.atan2(d[1],d[0])), 0]
    command = 'ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)' % (*p,*rot[:2])
    poses.append(dict(index=i, segment=segment, position_cm=p, rotation_deg=rot, camera_command=command))

commands = ['log LogCsvProfiler Warning', 'csv.Benchmark 0']
def at(frame, command):
    commands.append('DEFER '*frame+command)

at(60,'ToggleDebugCamera')
at(90,'r.GPUCsvStatsEnabled 1')
at(110,'ke DebugCameraController ToggleDisplay')
phases = []
shots = [0,90,180,270,360,450,540,630,719]
for phase,percentage in [('baseline_a',100),('half_resolution',50),('baseline_b',100)]:
    phase_index = len(phases)
    start = 120+phase_index*1100
    at(start, 'r.ScreenPercentage '+str(percentage))
    at(start+1,'r.ScreenPercentage')
    at(start+2,poses[0]['camera_command'])
    at(start+238,'csvprofile STARTFILE='+RUN+'-'+phase)
    at(start+240,'csvprofile FRAMES=750')
    at(start+245,'EXEC '+(OUT/'Binaries'/f'{phase}-0000.txt').as_posix())
    for q in poses:
        i = q['index']; lines = [q['camera_command']]
        if i in shots:
            lines.append('SHOT filename='+(OUT/'Frames'/f'{phase}-{i:04}.png').as_posix()+' -nosuffix')
        if i+1<count:
            lines.append('DEFER EXEC '+(OUT/'Binaries'/f'{phase}-{i+1:04}.txt').as_posix())
        (OUT/'Binaries'/f'{phase}-{i:04}.txt').write_text('\n'.join(lines)+'\n')
    phases.append(dict(name=phase,screen_percentage=percentage,csv_frames=750,shot_indices=shots))
at(120+len(phases)*1100,'r.ScreenPercentage 100')
at(125+len(phases)*1100,'QUIT')
(OUT/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan = dict(run=RUN, map='/Game/SeaplaneVR/Maps/L_IslandJourney_V1', phases=phases,
            poses=poses, expected_camera_calls=len(phases)*(count+1),
            fixed_fps=30, package_path=str(package_path),package_sha256=sha(package_path),
            map_sha256=baseline['map_sha256'],expected_shots=len(phases)*len(shots),
            commands={p.name:sha(p) for p in (OUT/'Binaries').glob('*.txt')},
            scope='Packaged mono diagnostic camera approach, fixed 1/30s simulation step, 1600x900. '
                  '100/50/100 screen-percentage response is a temporary diagnostic, not a quality proposal. '
                  'Sparse screenshot neighborhoods excluded from timing summaries. '
                  'No input-driven flight, collision/landing, stereo, headset or real-time frame-pacing acceptance.')
(OUT/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
(H/'run.json').write_text(json.dumps(dict(run=RUN,path=str(OUT),package_sha256=sha(package_path)),indent=2)+'\n')
print(RUN)
