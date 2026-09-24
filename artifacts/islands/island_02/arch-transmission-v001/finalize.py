"""Preserve the qualified local correction and exact production rollback state."""
from pathlib import Path
import json,hashlib,zipfile,subprocess,csv,re,datetime
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in ('close.json','candidate-close.json','qualification-close.json'):assert read(H/name)['result']=='SHORE_EDGE_CANONICAL_RESTORED_CLOSED'
assert read(H/'diagnostic-visual-review.json')['result']=='NINE_TRANSMISSION_ORIGINALS_OPENED_REVIEWED'
assert read(H/'candidate-visual-review.json')['result']=='SIX_COHERENT_VOLUME_ORIGINALS_OPENED_REVIEWED'
findings={
 ('Original','arch_passage'):'Baseline shaded entrance, turquoise lagoon and cliff caustics.',
 ('CoherentVolume01','arch_passage'):'Entrance illumination is more turquoise and continuous into the basin; reflection, rock visibility and cliff caustics remain. No new straight patch seen.',
 ('Original','entrance_taxi'):'Exterior entrance baseline with reflective mouth and visible arch.',
 ('CoherentVolume01','entrance_taxi'):'Exterior water/arch silhouette retained; visible interior is slightly brighter turquoise. No new hard edge seen.',
 ('Original','lagoon_overhead'):'Compact bowl, beach shelf and wooded rim baseline.',
 ('CoherentVolume01','lagoon_overhead'):'Overall overhead composition, clear shelf and depth colour retained; no obvious new broad mask boundary.',
 ('Original','shore_float'):'Clear beach water and stones baseline; existing beach-bank edge remains a separate open art issue.',
 ('CoherentVolume01','shore_float'):'Clear beach water, stones, jetty and cliff light retained; existing beach-bank edge unchanged.',
 ('Original','home'):'Home shore/aircraft/water baseline.',
 ('CoherentVolume01','home'):'No visible home-water change in this matched view; animation phase differs.'}
x=read(H/'wide-comparisons.json');assert len(x['finals'])==10
for row in x['finals']:
 p=H/('wide-'+row['variant']+'-'+row['view']+'.png');assert sha(p)==row['sha256'];row['finding']=findings[row['variant'],row['view']]
x.update(result='TEN_WIDE_ORIGINALS_OPENED_REVIEWED',scope='All ten actual2038x788 original images opened. Same verified camera poses and90-degree FOV; waves/caustics not phase locked. Visual regression check, not pixel-exact equivalence or user approval.',whole_goal_accepted=False);write(H/'wide-visual-review.json',x)
motion=read(H/'motion-proof.json');assert motion['frames']==40 and motion['result']=='ALL_NATIVE_MOTION_POSES_VERIFIED'
receipt=read(H/'motion-receipt.json');opened=[]
for i in (0,20,39):
 row=receipt['frames'][i];path=Path(receipt['raw'])/(row['name']+'.png');assert sha(path)==row['sha256'];opened.append(dict(path=str(path),sha256=row['sha256']))
write(H/'motion-visual-review.json',dict(result='ALL40_FRAME_SHEET_AND_THREE_ORIGINALS_REVIEWED',opened_originals=opened,sheet_sha256=sha(H/'motion-sheet.jpg'),finding='The obvious rectangular illumination boundary stays absent across the short lateral glide. Reflections change with viewpoint, ripples and cliff light vary over time, and submerged wall detail remains. No new hard mask transition seen in sampled frames.',limits=motion['scope'],whole_goal_accepted=False))
perf=read(H/'performance.json');assert len(perf['profiles'])==12
log=R/'gates/mcp/aaa172-arch-transmission-native-3/editor.log';lines=log.read_text(errors='replace').splitlines();source=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Core/Private/ProfilingDebugging/CsvProfiler.cpp');starts=[];current=None
for line in lines:
 match=re.match(r'\[([0-9.\-:]+)\]\[\s*(\d+)\]',line)
 if not match:continue
 stamp=datetime.datetime.strptime(match[1],'%Y.%m.%d-%H.%M.%S:%f')
 if 'LogCsvProfiler: Display: Capture Starting' in line:current=(stamp,match[2],line)
 if 'LogCsvProfiler: Display: Capture started. CSV ID:' in line and current:
  starts.append(dict(seconds=(stamp-current[0]).total_seconds(),same_engine_frame=match[2]==current[1],starting=current[2],started=line));current=None
assert len(starts)==12
peaks=[]
for i in (1,5):
 p=H/perf['profiles'][i]['file'];d=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=d[-2];rows=d[1:-2];peak=max(range(240),key=lambda j:float(rows[j][header.index('FrameTime')]));assert peak==0 and starts[i]['same_engine_frame'] and starts[i]['seconds']>5
 peaks.append(dict(profile=i,view=perf['profiles'][i]['view'],material='candidate',frame_peak_row=peak,frame_time_ms=float(rows[0][header.index('FrameTime')]),gpu_peak_row=max(range(240),key=lambda j:float(rows[j][header.index('GPUTime')])),capture_initialization=starts[i]))
write(H/'profiler-startup-review.json',dict(result='LARGE_PAUSES_LOCALIZED_TO_CSV_BEGIN_CAPTURE',profiles=peaks,source=str(source),source_sha256=sha(source),function='FCsvProfiler::BeginCaptureInternal',source_lines=[3939,4040],finding='Both multi-second row0 frame spikes coincide with a5.534s/9.999s same-engine-frame gap between Capture Starting and Capture started, before starttimestamp. The exact slow sub-operation inside BeginCaptureInternal is not identified. All rows retained; not evidence of stutter-free gameplay or headset performance.',capture_initializations=starts,whole_goal_accepted=False))
b=read(H/'baseline.json');saved=b['saved']
for path,digest in b['pins'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert sha(Path(saved['source']['source']))==saved['source']['sha256']
assert sha(Path(saved['package']))==saved['package_sha256'];package=read(Path(saved['package']))
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
packages={}
for name in ('OpaqueLocal01','NoVolumeLocal01','CoherentVolume01'):
 q=read(H/(name+'.json'));assert not q['compile_errors'] and not q['production_accepted']
 for path,digest in q['packages'].items():assert sha(R/path)==digest,path
 packages.update(q['packages'])
native=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchTransmission_V1Trial';assert {p.relative_to(R).as_posix() for p in native.glob('*.uasset')}==set(packages)
allowed=set(b['pins'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
fresh=read(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa172-qualified-coherentvolume01-select/fresh-candidate.json'));q=read(H/'CoherentVolume01.json');assert fresh['signature']==q['signature'] and fresh['packages']==q['packages']
write(H/'candidate-status.json',dict(result='COHERENT_VOLUME_01_QUALIFIED_FOR_DELIVERY',signature=q['signature'],packages=q['packages'],native_fresh_pid=14788,visuals='25 stationary originals opened;100warmup/final poses checked. Motion40frames/420callback samples; three motion originals and every thumbnail reviewed.',performance=perf['views'],limitations=['Desktop editor evidence only; no current candidate package yet.','CSV initialization stalls retained and localized; exact sub-operation not identified.','Not final user visual approval, played arrival, stereo or90Hz acceptance.'],production_accepted=False,whole_goal_accepted=False))
preserve=dict(result='VOLUME_CORRECTION_QUALIFIED_PRODUCTION_PRESERVED',unique_pins=len(b['pins']),unrelated=19,external_files=31,selectors=2,archive_files=len(package['package_files']),map_sha256=saved['map_sha256'],source_sha256=saved['source']['sha256'],package_sha256=saved['package_sha256'],new_unassigned_packages=packages,whole_goal_accepted=False);write(H/'preservation.json',preserve)
files=[]
for root in sorted((R/'gates/mcp').glob('aaa172-arch-transmission-native-*')):
 assert 'LogExit: Exiting.' in (root/'editor.log').read_text(errors='replace')
 for p in root.rglob('*'):
  if p.is_file():files.append((p,'editor/'+root.name+'/'+p.relative_to(root).as_posix()))
for root in sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa172-*')):
 for p in root.rglob('*'):
  if p.is_file():files.append((p,'native/'+root.name+'/'+p.relative_to(root).as_posix()))
archive=H/'native-evidence.zip';assert not archive.exists();records=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in files:
  digest=sha(p);z.write(p,name);assert sha(p)==digest;records.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in records:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(H/'native-evidence-manifest.json',dict(result='EVERY_ARCHIVE_MEMBER_VERIFIED',archive_sha256=sha(archive),files=records))
review='''# AAA172: coherent entrance illumination removes the rectangular water patch

CoherentVolume01 is saved, fresh-editor verified and qualified for the next delivery step. It is still unassigned in the production map. Both launchers retain the H170 arch-continuity-1 package. Do not report this correction as already playable.

Nine native diagnostic originals separated transparency from internal illumination. Locally full opacity retained the hard quadrilateral and concealed the submerged wall; zeroing Custom34 volume radiance removed the visible rectangle while retaining reflections. Both are diagnostic controls only. The prior cubemap/parallax study remains valid, but its proposed transparency hypothesis is superseded by this direct isolation.

The single candidate changes two custom expressions and adds one declared input. Custom33 uses a continuous entrance-local mask for the measured Snell/bathymetry path, avoiding the partly straight-ray fallback across the submerged aperture. Custom24 receives that measured path for its illumination weighting, consistent with the colour/scattering calculation. Very shallow foreground contact is retained. Opacity, reflection, refraction, normals, geometry, lighting actors, all11texture bindings and instance parameters are unchanged. Original behavior is retained outside the bounded world-space mask. This is a localized visual approximation, not a physically complete refractive renderer.

Six initial candidate/control originals and ten wider originals were opened. The rectangle is no longer visible; rounded submerged arch-foot detail and caustics remain. Entrance water becomes slightly brighter turquoise. Overhead, beach and home checks show no obvious new regression; the separate beach-bank edge remains open. Every one of100warmup/final camera positions/rotations/FOVs passed. Waves/light phase are not locked, so these are not pixel-difference proofs. During new-input construction Unreal briefly logged a missing Measured input before the connection was made; final recompile returned zero errors, assets were explicitly saved, and the fresh editor verified the exact graph and rendered it correctly.

A12second lateral camera move produced40native captures and420callback pose samples. All40 captured positions/rotations/FOVs were verified; maximum camera-sample gap1.2252seconds. The40frame sheet and three full originals were opened. The straight patch stays absent in those samples while water/caustics evolve. This is sparse monoscopic editor evidence, not continuous-video, gameplay, collision, stereo or stutter-free acceptance. The GIF contains the original captured sequence without generated/interpolated frames.

All2880rows from12ABBA timing profiles are retained. Mean paired GPU-median deltas(candidate minus original) are +0.0069ms inside, -0.018875ms arch passage and +0.050175ms overhead. Two first-row frame spikes(5551.9043ms and10016.7764ms) coincide with same-engine-frame delays of5.534s/9.999s inside CSV BeginCaptureInternal, between Capture Starting and Capture started. Read profiler-startup-review.json: the exact slow sub-operation is not identified. Do not discard these rows or call the result a pacing/90Hz pass. Typical rendering cost is comparable in this editor study; packaged behavior remains to be checked.

Three editors(9308,14028,14788) restored/reloaded the exact canonical625world and closed normally. Session-termination warnings followed successful native close receipts. Source, map/BuiltData,30selected packages,19unrelated/31external files, previous diagnostics, both selectors and all51playable payload files remain exact. No C++/Blueprint edits or cook occurred. ShoreGrade_V1Trial was moved byte-identically to a D-drive junction to recover workspace capacity; storage-offload.json retains every file hash.

Next: promote only the exact qualified CoherentVolume01 material using the established water delivery pipeline, save/reopen and verify the sole sea-material binding change, then cook/package and inspect current packaged inside/down/entrance/home views before selecting it. Preserve the two rejected diagnostic controls unassigned. Do not repeat cubemap, opacity, zero-volume or geometry sweeps. Full NI-AAA stays active: beach appearance, final user review, played arrival/berth/escape and stereo remain open.
'''
(H/'REVIEW.md').write_text(review,encoding='utf-8')
block=f'''**AAA172 - coherent entrance illumination QUALIFIED; playable integration NEXT.**
H172=artifacts/islands/island_02/arch-transmission-v001; parent44b073eb. PROGRESS.
Read REVIEW.md/candidate-status.json. CoherentVolume01 graph3fd9bf25 saved UNASSIGNED;
twoCustom expressions+oneMeasuredinput; exact11textures/parameters/reflection flags.
Fresh native14788 graph/assets verified. Final compile0errors; temporary missing-input
warning during wiring resolved. Full-opacity control retains rectangle; zero-volume
removes it. Candidate uses coherent entrance-local measured depth for volume colour/
scattering/weighting. Original opacity/reflection/refraction/normals/cliffs/caustics exact.
25stationary originals opened; all100warmup/final poses/rotations/FOV passed. Rectangle
absent; submerged foot retained. Wider entrance/overhead/beach/home checked. Existing
beach-bank edge remains.40motioncaptures/420callbackposes verified;40sheet+3originals
reviewed, maxsamplegap1.2252s. Not continuous video/played/stereo acceptance.
12ABBAprofiles/all2880rows: GPUmedian deltas+.0069/-.018875/+.050175ms. Two row0
5.55s/10.02s frame spikes localized to same-frame CSV CaptureStarting->started gaps
5.534s/9.999s; exact initializer sub-operation unknown. No pacing/90Hz claim.
All3editors9308/14028/14788 restored/reloaded625world and closed normally; noowners.
All {len(records)} rawmembers archived/rehashed. H170 map7566bdb0/BuiltData148e438f/source
9d67657d/30packages,19unrelated/31external/2selectors/51payload exact.6newpackages
unassigned; never promote OpaqueLocal01/NoVolumeLocal01. Source/canonical stays H170.
Both launchers still new-island-arch-continuity-1; no map promotion/cook in this study.
NEXT promote exactCoherentVolume01, save/reopen, package, native current-package
inside/down/entrance/home checks, then launcher selection. Reuse established water
delivery flow; no repeated opacity/cubemap/geometry sweep. Keep profiler limits.
FullNI-AAA ACTIVE: playable integration, beach, user review, played route and stereo.
'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA172 WIP');e=t.index('**AAA164',a);p.write_text(t[:a]+block+'\n\n'+t[e:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
state=dict(stage='Localized volume correction qualified for delivery; production and launchers unchanged',previous_goal_turn='progress',this_goal_turn='progress',native_pid=None,canonical='arch-delivery-v001',candidate='CoherentVolume01',signature=q['signature'],next='Promote exact qualified water MI only, save/reopen/fresh verification, package and current-runtime review before launcher selection. Read REVIEW.md and profiler-startup-review.json.',evidence_members=len(records),goal_status='active',whole_goal_accepted=False)
for name in ('STATE.json','continuation.json'):write(H/name,state)
print(json.dumps(dict(result=preserve['result'],evidence_members=len(records),candidate_signature=q['signature'],finals=25)))
