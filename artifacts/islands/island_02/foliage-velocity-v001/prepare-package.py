"""Temporary, bracketed velocity-pass diagnostic on the unchanged H182 package."""
from pathlib import Path
import hashlib,json,subprocess

R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
RUN='runtime-aaa191-foliage-velocity-1'
OUT=R/'gates/journey-package'/RUN
STORE=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/RUN
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert not OUT.exists() and not STORE.exists()
receipt=R/'gates/journey-package/build-new-island-sky-seam-1/package.json'
assert sha(receipt)=='bddfd5b2f814804f6e245667a03e4ff6952bd5079eb72ce47db074889b8e02b0'
protected=[R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',
 R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset',
 R/'unreal/SeaplaneVR/Config/DefaultEngine.ini',R/'tools/psvr2/.local/machine.json',
 Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json'),receipt]
assert sha(protected[0])=='7dd1ae6abcef653c3a1b4846b6880a99966d77bce6043e8f55ad1a863c0c42c7'
STORE.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{OUT}' -Target '{STORE}' | Out-Null"],check=True)
for n in ['Binaries','Frames']: (OUT/n).mkdir()
source=read(R/'gates/journey-package/runtime-aaa186-home-approach-1/review-plan.json')
commands=['log LogCsvProfiler Warning','csv.Benchmark 0'];views=[]
def at(frame,cmd): commands.append('DEFER '*frame+cmd)
queries=['r.Velocity.EnableVertexDeformation','r.VelocityOutputPass','r.Velocity.ForceOutput',
 'r.Velocity.DirectlyRenderOpenXRMotionVectors','r.ForwardShading','r.AntiAliasingMethod',
 'r.MSAACount','r.MotionBlurQuality','r.DefaultFeature.MotionBlur','r.Refraction.Blur',
 'r.Refraction.Blur.TemporalAA','r.Substrate','r.ReflectionMethod',
 'r.DynamicGlobalIlluminationMethod','r.SSR.Quality','r.SSR.Temporal',
 'r.DistanceFieldAO','r.AmbientOcclusionLevels','r.DefaultFeature.AmbientOcclusion',
 'r.RayTracing','r.ScreenPercentage','r.VSync','t.MaxFPS']
for q in queries: at(50,q)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay')
for index in [719,360]:
    for phase,value in [('before',2),('candidate',0),('after',2)]:
        i=len(views);start=120+i*900;pose=source['poses'][index]
        name=f'approach_{index:03d}_{phase}';csvname='aaa191-'+name
        at(start,pose['camera_command']);at(start+1,f'r.Velocity.EnableVertexDeformation {value}')
        at(start+230,'r.Velocity.EnableVertexDeformation')
        at(start+238,'csvprofile STARTFILE='+csvname);at(start+240,'csvprofile FRAMES=600')
        at(start+860,'SHOT filename='+(OUT/'Frames'/(name+'.png')).as_posix()+' -nosuffix')
        views.append(dict(name=name,pose=pose,csv=csvname+'.csv',csv_frames=600,
            phase=phase,velocity_deformation=value,warmup_frames=239,shot_frame=start+860))
at(5490,'r.Velocity.EnableVertexDeformation 2');at(5492,'r.Velocity.EnableVertexDeformation')
at(5500,'r.GPUCsvStatsEnabled 0');at(5505,'QUIT')
file=OUT/'Binaries/commands.txt';file.write_text('\n'.join(commands)+'\n')
plan=dict(result='PACKAGED_VELOCITY_DIAGNOSTIC_PREPARED',run=RUN,views=views,queries=queries,
    commands_sha256=sha(file),protected={str(p):sha(p) for p in protected},
    scope='H182 unchanged package; mono offscreen1600x900, fixed1/30s simulation. 2/0/2 vertex-deformation velocity eligibility only. Geometry, wind WPO, shadows, density, bounds and LOD policy unchanged. Runtime-only setting restored before exit. Compare total GPU and depth+velocity together; no headset, moving-review, gameplay or production-performance acceptance.')
(OUT/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
(H/'package-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(OUT)
