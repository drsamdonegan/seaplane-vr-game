from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
b=read(H/'baseline.json');a=read(H/'timing-analysis.json');assert a['result']=='WATERLINE_CAPTURE_ABA_VERIFIED' and a['total_frames']==4800;assert read(H/'owners-released.json')['result']=='OWNERS_RELEASED'
for p,d in {**b['unrelated'],**b['saved']['packages']}.items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
for p,d in b['archive_execution_files'].items():assert sha(Path(p))==d,p
s=b['saved'];assert sha(Path(s['package']))==s['package_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==s[key]
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','docs/goals/NEW-ISLAND-RUNBOOK.md'};changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
write(H/'preservation.json',dict(result='TIMING_ONLY_PRESERVATION_PASS',map=s['map_sha256'],packages=24,archive_execution_files=len(b['archive_execution_files']),unrelated=19,external=31,selectors=2,prior_full_archive_audit=b['prior_full_archive_audit'],scope='Fresh map/BuiltData/24selected packages,9executables/containers,package receipt,19unrelated/31external files and2selectors checked. Full source/cook audit linked to AAA145, not rerun. No authored or runtime asset mutations.',whole_goal_accepted=False))
block='''**AAA146 - capture-start overhead isolated; NI-AAA ACTIVE.**
H146=artifacts/islands/island_02/waterline-capture-v001; parent636f35b3.
PROGRESS: all7AAA145frame maxima occurred at CSVrow0 with~80kextra timestamps.
Installed UE5.8CsvProfiler.cpp confirms development benchmark defaulton,10000
iterations/fourtimed scopes,80000begin/end stamps. csvNoProcessingThread processes
them on the game thread. This contaminates startup, not proof of full144ms cause.
Current packaged waterline control on600/off3600/on600frames, actual camera exact
on all4800rows. On-start timestamp peaks80327/80304; offmaximum386. Frame medians
10.14245/10.00015/10.10445ms, maxima15.1034/14.2116/14.4364ms; noframe>20ms.
OffGPUmedian9.9922/p9510.1724/max11.0264ms. Two off-phase frames exceed11.111ms.
Original144ms did not recur; its full cause remains unproven. No VR90Hz/pacing
acceptance. All raw rows retained, including first8; no discarded-hitch pass.
Set csv.Benchmark0 for future timing captures; runbook updated. Avoid screenshots
and camera changes inside timing samples. No production performance/art changes.
Current waterline native screenshot opened; supplied caustics/lagoon art retained.
Owner21572 exited0, listeners free. Currentmap/24packages/9archiveexecutionfiles,
19unrelated/31external/2selectors exact; unchanged full AAA145 archive audit linked.
Playable remains new-island-shore-release-2; all sources and assets unchanged.
NEXT remaining reference-led art/user feedback, with shoreline bank contour and
NI-V56-BED-01 entrance support treated separately. Consult AAA118..120 rejected
geometry trials before any new broad submerged-form concept. Do not repeat this
unchanged fixed-camera timing loop or infer headset readiness. Final user visuals,
genuine played arrival/berth and stereo remain open; NI-AAA stays active.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');x=t.index('**AAA146');y=t.index('**AAA145',x);p.write_bytes((t[:x]+block+t[y:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
review='''# AAA146 waterline capture-start investigation

AAA145 was progress: it delivered the reviewed shoreline. This bounded follow-up
investigated the recorded144.1361ms frame/119.6247ms GPU anomaly before changing art.

All seven prior captures have their maximum frame time at row0. Those rows process
about80,000 additional timing stamps. The installed UE5.8 CsvProfiler source shows
that its development capture benchmark defaults on, runs10,000iterations of four
timed scopes, and emits80,000begin/end timestamps. The existing csvNoProcessingThread
option places processing on the game thread. Source path/hash and line references
are in initial-diagnosis.json; no engine code or game assets were edited.

One owned run used the same current package and waterline camera for benchmark
on600/off3600/on600frames. All4800actual CSVcamera positions/directions matched.
The on phases have80,327/80,304processed timestamps at startup; the off phase has
maximum386. The two on frame maxima occur at row0:15.1034ms and14.4364ms. Off-phase
median/p95/max frame times are10.00015/10.309/14.2116ms; maximum is row60. Off GPU
median/p95/max is9.9922/10.1724/11.0264ms. No frame exceeded20ms; two off frames
exceeded11.111ms. All raw rows, first8samples and later samples remain available.

This confirms a benchmark-induced startup workload and its removal from the
control measurement. It does not prove that the benchmark alone caused the older
144ms anomaly; that event did not recur. It does not prove smooth played flight,
stereo90Hz or headset quality. Median differences between phases are not a causal
optimization claim. No rendering quality was reduced, and no game performance fix
was invented to address a measurement artifact.

For future captures, set csv.Benchmark0 and keep screenshots/camera changes outside
timed samples. The runbook now records this. The actual control screenshot was opened
and retains the delivered waterline scene and caustics. The package, map,24selected
assets,9archiveexecutables/containers,19unrelated/31external files and2launchers
remain exact. Runtime21572 exited0; no GPU owner or authoring listener remains.
The original full archive audit is linked; unchanged history was not fully rehashed.

Continue NI-AAA with remaining reference-led art and user review. The existing
entrance-support edge requires a broad submerged-form concept if revisited; the
AAA118..120 minor normal/rock/erosion trials are exhausted. Do not repeat this
unchanged timing loop or claim the final user/played/stereo gates passed.
'''
(H/'REVIEW.md').write_text(review,encoding='utf-8');print('Timing evidence, preservation and resume state saved.')
