from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];assert read(H/'preservation.json')['result']=='CURRENT_SCENE_SOURCE_ARCHIVE_SELECTORS_UNCHANGED'
for kind in ('pilot','shore'):
 assert read(H/(kind+'-media.json'))['result']=='ALL_NATIVE_RGB_FRAMES_LOSSLESS_VERIFIED'
 run=R/'gates/journey-package'/('runtime-aaa177-'+kind+'-movie-1');assert read(run/'result.json')['exit_code']==0
 assert 'LogExit: Exiting.' in (run/'game.log').read_text(errors='replace')
native=R/'gates/journey-package/runtime-aaa177-shore-movie-1/User/Saved/Screenshots/Windows'
for i in (156,336,516,696,875,920):shutil.copy2(native/f'MovieFrame{i:05}.png',H/f'keyframe-{i:05}.png')
observations=dict(result='CURRENT_PACKAGE_MOVING_REVIEW_RECORDED',originals_opened=[156,336,516,696,875,920],pilot_originals_opened=[156,185],sheet_samples_opened=list(range(156,847,30)),visual_scope='Six full original main frames plus24 sheet samples and two pilot originals inspected; MP4 encoded from all720 motion frames and offered in Codex. This is not a claim that the assistant visually watched every frame or that the user approved it.',findings=[dict(id='NI-SHORE-01',status='improved',finding='Softer immediate waterline transition remains across beach/camp/jetty views; shallow sand and stones remain visible. Deeper sloping bank remains a separate concern.'),dict(id='NI-LIGHT-BAND-01',status='refinement_next',finding='Lower west-cliff reflections form a broad, almost uninterrupted band with similar brightness across long stretches. At12..23seconds this dominates the shadowed rock. Refine spatial coverage while preserving readable flowing ripples, rock detail and current beach transport fade. This is assistant art judgment, not new user feedback.'),dict(id='NI-SKY-STREAK-01',status='unattributed_observation',finding='A thin vertical bright line is visible high in the final sky frames875/920. Cause is unproven; do not remove unrelated combat/runtime work or attribute it without evidence.')],whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(observations,indent=2)+'\n')
contracts=[]
engine=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime')
for rel in ('Launch/Private/LaunchEngineLoop.cpp','Engine/Private/UnrealClient.cpp','Engine/Private/GameViewportClient.cpp'):
 p=engine/rel;contracts.append(dict(path=str(p),sha256=sha(p)))
(H/'engine-source-contracts.json').write_text(json.dumps(dict(files=contracts,scope='Local UE5.8 implementation of DUMPMOVIE, UseFixedTimeStep/FPS, sequential screenshot naming and deferred commands after rendering.'),indent=2)+'\n')
archive=H/'native-metadata.zip';assert not archive.exists();records=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for kind in ('pilot','shore'):
  root=R/'gates/journey-package'/('runtime-aaa177-'+kind+'-movie-1')
  for p in sorted(root.rglob('*')):
   if not p.is_file() or p.suffix.lower()=='.png':continue
   name=kind+'/'+p.relative_to(root).as_posix();digest=sha(p);z.write(p,name);assert sha(p)==digest;records.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in records:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'retention.json').write_text(json.dumps(dict(result='ALL_METADATA_MEMBERS_AND_ALL_NATIVE_PIXELS_RETAINED',archive_sha256=sha(archive),files=records,masters=[read(H/(k+'-media.json'))['master'] for k in ('pilot','shore')],scope='Every metadata/log/CSV/command file retained byte-exact in ZIP. All1154 original native frames retained as verified RGB-lossless movies; original PNG bytes also remain at the recorded D-backed run paths. Native PNG hashes and pixel hashes are recorded individually. Six full main keyframes are copied byte-exact for convenient review.'),indent=2)+'\n')
text='''# AAA177 — consecutive-frame beach and cliff-light review

The current selected shallow-blend-1 build now has a 24-second, 720-frame review clip at 1600×900. It glides past the pale beach and short barrel jetty, then turns toward the illuminated cliffs and arch. See [shore-review.mp4](shore-review.mp4). No production scene, asset, source geometry or launcher changed.

Unreal DUMPMOVIE captured every rendered frame at a fixed 1/30-second simulation timestep. This is an offline diagnostic camera pass, not an input-driven taxi, collision test, real-time performance measurement or headset review. The full run produced922 native frames including warm-up and end hold; the pilot produced232. Both exited normally. All720 main camera poses occur exactly once in adjacent native CSV rows, with position error at most0.015625cm and forward-vector error below0.00005. The750-row main sequence also includes the expected initial/final held poses.

An initial checker incorrectly assumed printed camera-log frame tags would always increment by one. They repeat/jump in121 places even though actual adjacent CSV poses are exact. The corrected check retains all log data and requires the stronger exact per-frame CSV sequence. No pose tolerances changed and no runtime was rerun to obtain a pass. See instrument-correction.json. PNGs do not embed camera metadata; their mapping follows the native rendering/deferred-command order and complete sequential dump.

The review MP4 uses all720 consecutive frames, without interpolation, grading or a speed change. The full pilot/main RGB-lossless movies were decoded and every pixel compared with each original PNG: all1154 frames match. The original PNGs remain at the recorded run paths, six main originals are copied here, and all logs/CSV/command files are retained in native-metadata.zip. The scoped imageio-ffmpeg0.6.0 tool lives on D under new-island/video-tools; it adds no game dependency.

Six full main originals,24 sheet samples and two pilot originals were opened. The softer immediate waterline still reads well and the beach/jetty/arch remain coherent across the pass. The lower west-wall light reads as a broad, similarly bright belt over long stretches. This is the next art refinement: spatially break up reflected-light coverage, retaining visible flowing ripples and the accepted limestone detail. The existing deeper bank silhouette remains open. A thin bright vertical sky streak in final frames is recorded without attributing its cause or changing unrelated combat work.

NEXT: inspect the current MI_BeachLight01/M_BeachLight01 receiver graph and effective parameters through serial Unreal MCP. Custom99 supplies the reflected contribution; Custom100 applies the measured beach-separation transport. Prototype one smooth spatial coverage envelope in a new unassigned material. Compare current/candidate at the same west-wall and arch cameras and in consecutive-frame motion before deciding on delivery. Preserve atlas timing/scale initially, beach transport, underwater caustics, water, rock base/normal/roughness, geometry/collision, home and controls. Avoid another undirected strength sweep or the closed wetness/cavity/AO/fairing/foam trials.

The current H176 world and playable archive remain authoritative. Preservation verifies69 pins,19 unrelated files,31 external files,31 selected packages, both selectors and all51 archive files. The NI-AAA goal remains active; user visual approval, played arrival/taxi/berth/escape, real-time pacing and stereo evidence are still open.
'''
(H/'REVIEW.md').write_text(text,encoding='utf-8')
block=f'''**AAA177 — consecutive-frame beach and cliff-light review complete.**
H177=artifacts/islands/island_02/beach-motion-v001; parent c2096241. PROGRESS.
H176 production manifest/world and shallow-blend-1 archive remain current, unchanged.
Current map {s['map_sha256']}; package {s['package_sha256']}.
Read REVIEW.md and visual-review.json. shore-review.mp4 contains720 consecutive
1600×900 frames /24 seconds at fixed30fps simulation. Main runtime21988 produced922
native frames; pilot24836 produced232; both exited normally. Offline diagnostic
camera only: no real-time performance, played flight/taxi, collision or stereo claim.
All720 actual camera poses occur exactly once in adjacent CSV rows; all750 rows
verified. Maximum position error0.015625cm, direction error<0.00005. Printed log
frame tags repeat/jump; exact CSV sequence replaces the invalid log-clock assumption.
All original tags retained; no tolerance relaxation or runtime rerun. PNG mapping
uses native deferred-command order; images themselves lack camera metadata.
All1154 frames decoded from retained RGB-lossless masters match native pixels exactly.
Original PNGs remain at recorded D run paths. All{len(records)} metadata members ZIP-verified;
six main originals copied. Six main/two pilot originals and24 sheet samples opened.
MP4 preview queued in Codex; no claim the assistant watched every frame or user approval.
Immediate shoreline blend remains improved. NEXT NI-LIGHT-BAND-01: west-wall caustics
read as a broad, similarly bright belt. Inspect current MI_BeachLight01 graph/effective
parameters via serial MCP; prototype ONE smooth spatial coverage envelope, unassigned.
Preserve current atlas motion/scale initially and beach-separation transport; compare
matched west-wall/arch views and consecutive frames before promotion. Preserve accepted
cliffs, water, underwater caustics, home, controls and geometry/collision. No scalar sweep.
Deeper bank remains open. Thin vertical sky streak in frames875/920 is unattributed;
do not alter unrelated combat work without diagnosis. No scene/asset/build/selector edits.
69 pins/19 unrelated/31 external/31 packages/2 selectors/all51 payload files exact.
No runtime/editor/Blender owner remains. Full NI-AAA ACTIVE: user review, actual
arrival/taxi/berth/escape, real-time pacing and stereo remain open.
'''
p=R/'docs/goals/GAME-STATE.md';current=p.read_text(encoding='utf-8');start=current.index('**AAA177 WIP');end=current.index('**AAA164',start);p.write_text(current[:start]+block+'\n\n'+current[end:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+block,encoding='utf-8')
state=dict(result='CONSECUTIVE_BEACH_REVIEW_DELIVERED',previous_turn='progress',parent=b['parent'],goal_status='active',current_production=str(H.with_name('beach-delivery-v001')/'production-manifest.json'),map_sha256=s['map_sha256'],package_sha256=s['package_sha256'],archive=read(Path(s['package']))['archive'],review=str(H/'shore-review.mp4'),scene_changed=False,next='NI-LIGHT-BAND-01: inspect receiver graph then one unassigned smooth spatial light-coverage prototype; preserve current motion, beach transport and all other appearance/geometry.',whole_goal_accepted=False)
for name in ('STATE.json','continuation.json'):(H/name).write_text(json.dumps(state,indent=2)+'\n')
print(json.dumps(dict(result=state['result'],metadata_files=len(records),frames_retained=1154,goal='active')))
