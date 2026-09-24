"""Isolate CSV benchmark startup at the delivered waterline camera, without art changes."""
from pathlib import Path
import csv,json,hashlib,statistics,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('shore-release-v001');run='runtime-waterline-capture-146-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
b=read(P/'baseline.json');s=read(P/'production-manifest.json');head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert head=='636f35b37d1de657a46ad5689e540bfb98c099c0'
for p,d in {**b['unrelated'],**s['packages']}.items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
selectors=read(P/'launcher-selection.json')['selectors']
for q in selectors:assert sha(Path(q['config']))==q['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==s[key]
package=read(Path(s['package']));assert sha(Path(s['package']))==s['package_sha256'];archive=Path(package['archive']);important={}
for q in package['package_files']:
 p=Path(q['path'])
 if p.suffix.lower() in ['.exe','.pak','.utoc','.ucas']:assert sha(p)==q['sha256'];important[str(p)]=q['sha256']
write(H/'baseline.json',dict(parent=head,previous_turn='PROGRESS: AAA145 saved, packaged, reviewed and selected the shoreline revision',saved=s,unrelated=b['unrelated'],external_files=b['external_files'],selectors=selectors,archive_execution_files=important,prior_full_archive_audit=dict(path=str(P/'package-reverified.json'),sha256=sha(P/'package-reverified.json'))))
rows=[]
for p in sorted((R/'gates/journey-package/runtime-shore-release-review-1/User/Saved/Profiling/CSV').glob('*.csv')):
 d=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));h=d[-2];r=d[1:-2]
 def col(k):return [float(x[h.index(k)]) for x in r]
 ft=col('FrameTime');gpu=col('GPUTime');ts=col('CsvProfiler/NumTimestampsProcessed');rows.append(dict(path=str(p),sha256=sha(p),frames=len(r),frame_peak_index=ft.index(max(ft)),frame_peak_ms=max(ft),gpu_peak_ms=max(gpu),first_timestamps=ts[0],median_timestamps=statistics.median(ts),after_first8_frame_max_ms=max(ft[8:]),after_first8_gpu_max_ms=max(gpu[8:]),all_raw_samples_retained=True))
engine=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Core/Private/ProfilingDebugging/CsvProfiler.cpp');code=engine.read_text();assert 'TEXT("csv.Benchmark")' in code and 'GCsvBenchmark.Run(CVarCsvBenchmarkIterationCount.GetValueOnGameThread())' in code
write(H/'initial-diagnosis.json',dict(result='CAPTURE_START_BOUNDARY_IDENTIFIED',source=dict(path=str(engine),sha256=sha(engine),lines=[124,129,807,811,835,4110,4199,5158,5411]),findings=['All seven maximum frame times occur at CSV row0.','First rows process approximately80,000 extra timing stamps.','Development CSV benchmark defaults on; four timed scopes per10000iterations yield80000begin/end timestamps.','csvNoProcessingThread disables the processing worker, so stat processing occurs on the game thread.','The144.1361ms stall is temporally associated with capture start. The benchmark alone is not proven to explain its full magnitude.'],captures=rows,whole_goal_accepted=False))
view=next(v['view'] for v in read(P/'runtime-metrics.json')['views'] if v['view']['name']=='waterline');cmd=['log LogCsvProfiler Warning'];at=lambda f,c:cmd.append('DEFER '*f+c)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(120,view['camera_command']);at(180,'ke DebugCameraController ToggleDisplay');at(250,'SHOT SHOWUI filename='+str(out/'waterline.png').replace('\\','/')+' -nosuffix')
phases=[dict(name='benchmark_on_a',start=600,frames=600,benchmark=1),dict(name='benchmark_off',start=1600,frames=3600,benchmark=0),dict(name='benchmark_on_b',start=5600,frames=600,benchmark=1)]
for q in phases:
 at(q['start']-40,'csv.Benchmark '+str(q['benchmark']));at(q['start']-20,'csvprofile STARTFILE='+run+'-'+q['name']);at(q['start'],'csvprofile FRAMES='+str(q['frames']))
at(6320,'QUIT');(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(cmd)+'\n')
write(out/'review-plan.json',dict(view=view,phases=phases,scope='Same delivered waterline camera in one packaged process; benchmark on/off/on. No screenshots/camera movement inside4800captureframes. Same original rendering and synchronous CSV options retained. Tests instrumentation startup, not flight, headset or90Hz.'))
t=(P/'capture-runtime.ps1').read_text();t=t.replace('$plan.views.Count','1').replace("$shots=@($plan.views | ForEach-Object {Join-Path $run ($_.name+'.png')})","$shots=@((Join-Path $run 'waterline.png'))")
(H/'capture.ps1').write_text(t);write(H/'run.json',dict(run=run,package=package['archive'],pid=None));print(json.dumps(dict(run=run,phases=phases,baseline_files=len(important))))
