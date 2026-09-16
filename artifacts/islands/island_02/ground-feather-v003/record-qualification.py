"""Record reviewed native views and limited motion/cost evidence before retention."""
from pathlib import Path
import hashlib,json,math,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent;BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
audit=ROOT/'docs/audits/new-island/2026-09-16-wooded-ground';audit.mkdir(exist_ok=False)
views=[('old-aerial','aaa05-ground-shape-old-aerial-1','whole_island'),('old-close','aaa05-ground-shape-old-close-1','rim_close'),('boundary-aerial','aaa05-ground-shape-new-aerial-1','whole_island'),('boundary-close','aaa05-ground-shape-new-close-1','rim_close'),('coverage-aerial','aaa05-ground-coverage-aerial-1','whole_island'),('coverage-close','aaa05-ground-coverage-close-1','rim_close'),('coverage-crown','aaa05-ground-coverage-crown-1','cliff_crown_transition')]
pins={};records=[]
for label,run,name in views:
    folder=BASE/run;receipt=read(folder/'result.json');assert receipt['result']=='CAPTURE_REQUESTED'
    p=folder/(name+'.png');assert p.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82';shutil.copy2(p,audit/(label+'.png'));pins[str(p)]=sha(p)
    records.append(dict(label=label,run=run,image_sha256=sha(p),view=receipt['view_definition']))
for labels in [('old-aerial','boundary-aerial','coverage-aerial'),('old-close','boundary-close','coverage-close')]:
    assert len({json.dumps(next(v['view'] for v in records if v['label']==label),sort_keys=True) for label in labels})==1
motion=BASE/'aaa05-ground-coverage-motion-1';m=read(motion/'result.json');assert m['result']=='SHORE_DIAGNOSTIC_PASS' and not m['restore_errors'] and not m['dirty_after']
times=read(motion/'capture-times.json');assert len(times)==52
frames=[]
for p in sorted(motion.glob('native-*.png')):
    frames.append(dict(path=str(p),sha256=sha(p)))
for i in (0,17,34,51):
    p=motion/('native-%03d.png'%i);shutil.copy2(p,audit/('motion-%03d.png'%i));pins[str(p)]=sha(p)
cost=read(HERE/'cost-analysis.json');assert max(abs(x['GPUTime']) for x in cost['candidate_minus_baseline'])<.1
checks=['aaa05-ground-shape-check-1','aaa05-ground-coverage-check-1','aaa05-ground-coverage-restore-1','aaa05-ground-coverage-cost-1','aaa05-ground-coverage-motion-1','aaa05-ground-shape-prepare-1','aaa05-ground-coverage-prepare-1']
for run in checks:
    p=BASE/run/'result.json';pins[str(p)]=sha(p);shutil.copy2(p,HERE/(run+'-result.json'))
for name in ('manifest.json','source-inspection.json','cost-analysis.json','GroundBoundaryDistance.png','DriftwoodCove_GroundBoundary.blend'):
    p=HERE/name;pins[str(p)]=sha(p)
distance=math.dist(m['samples'][0]['camera']['location_cm'],m['samples'][-1]['camera']['location_cm'])/100
record=dict(decision='RETAIN_CURRENT_BOUNDARY_AND_WOODED_SLOPE_COVERAGE',classification='PROGRESS',pins=pins,views=records,
    assessment='Updated boundary alone is a small coherence improvement. Broader soil coverage materially reduces pale wooded shoulders and connects the approved crowns with a forest floor; exposed limestone remains on steep faces and outer edges. Seven actual native stills viewed. No terrain,plant,water,arch,jetty or home edits.',
    motion=dict(result=m['result'],seconds=m['elapsed_seconds'],camera_travel_m=distance,captures=52,reviewed_frame_indices=[0,17,34,51],frames=frames,assessment='Four widely spaced native captures inspected. Soil remains attached to terrain through the lateral approach; no conspicuous mask swim in these samples. Sparse evidence does not establish flicker-free full-speed or VR quality.'),
    cost=dict(candidate_minus_baseline_gpu_ms=[x['GPUTime'] for x in cost['candidate_minus_baseline']],candidate_gpu_medians_ms=cost['candidate_gpu_medians_ms'],interpretation='Within0.07ms of baseline in three paired mono-editor samples; no measured material-cost regression. Identical2106pixel/354vertex instructions and13samplers. Not headset performance.'),
    remaining='Thin regular cliff layers, pale shoreline band, overly simple exposed crest shapes, existing outer-coast bright streaks, lighting/reflections, jetty/camp, final moving/playable delivery and user AAA review remain.',
    failures='First motion host script had a relative-root path error before any MCP request or output. Corrected to verified absolute workspace path; sole52frame run completed and restored cleanly.')
(HERE/'qualification.json').write_text(json.dumps(record,indent=2)+'\n');shutil.copy2(HERE/'qualification.json',audit/'qualification.json')
print(json.dumps(dict(decision=record['decision'],views=len(records),motion_distance_m=distance,pins=len(pins))))
