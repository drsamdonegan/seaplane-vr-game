"""Record actual reviewed frames, bounded costs and fresh preservation checks."""
from pathlib import Path
import hashlib,json,math,shutil,struct
H=Path(__file__).parent;ROOT=H.parents[3];Q=H.with_name('shoreline-cove-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins={}
def pin(p):pins[str(p.resolve())]=sha(p)
checks={}
for run,result in [('inspect','SHORE_COVE_INSPECTED'),('depth-check','SHORE_COVE_DEPTH_PREVIEW_CHECK_PASS'),('material-check','SHORE_COVE_MATERIAL_CHECK_PASS'),('cost-flank','SHORE_DIAGNOSTIC_PASS'),('cost-wide','SHORE_DIAGNOSTIC_PASS'),('motion','SHORE_DIAGNOSTIC_PASS')]:
    p=B/('aaa04-cove2-'+run+'-1/result.json');r=read(p);assert r['result']==result and r['pid']==5760;pin(p);checks[run]=dict(result=result,run=str(p.parent))
    if run.startswith('cost-') or run=='motion':assert r['restore_errors']==[] and r['error'] is None
motion=B/'aaa04-cove2-motion-1';r=read(motion/'result.json');distance=math.dist(r['samples'][0]['camera']['location_cm'],r['samples'][-1]['camera']['location_cm'])/100;assert abs(distance-26)<1e-8
frames=[];reviewed=[0,9,18,27,36,45,52]
for p in sorted(motion.glob('native-*.png')):
    data=p.read_bytes();assert data[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
    frames.append(dict(path=str(p),sha256=sha(p),size=struct.unpack('>II',data[16:24]),visually_reviewed=int(p.stem.split('-')[-1]) in reviewed))
assert len(frames)==53
for i in reviewed:pin(motion/('native-'+format(i,'03d')+'.png'))
pin(motion/'capture-times.json')
wide=B/'aaa04-cove2-qualified-wide-1/whole_lagoon.png';pin(wide)
for name in ('manifest.json','visual-review.json','export-manifest.json','material-prepared-v2.json','prepared.json'):pin(Q/name)
costs={}
for view in ('flank','wide'):
    p=H/('cost-analysis-'+view+'.json');pin(p);v=read(p)
    costs[view]=dict(gpu_delta_ms=[x['GPUTime'] for x in v['candidate_minus_baseline']],basepass_delta_ms=[x['GPU/Basepass'] for x in v['candidate_minus_baseline']],candidate_gpu_medians_ms=v['candidate_gpu_medians_ms'],draw_delta=[x['RHI/DrawCalls'] for x in v['candidate_minus_baseline']],gpu_memory_delta_mb=[x['GPUMem/LocalUsedMB'] for x in v['candidate_minus_baseline']])
world=H/'qualified-world.json.gz';assert not world.exists();shutil.copy2(B/'aaa04-cove2-material-check-1/world.json.gz',world);pin(world)
result=dict(decision='RETAIN_QUALIFIED_COMPACT_SHORE_COVE',classification='PROGRESS',pins=pins,checks=checks,qualified_world=str(world),qualified_world_sha256=sha(world),source_sha256=read(Q/'manifest.json')['source_sha256'],cost=costs,motion=dict(frames=frames,camera_path_m=distance,reviewed_indices=reviewed,scope='53 sparse actual native mono frames; seven samples visually reviewed. No full-speed, player, physics or stereo/headset approval.'),visual_decision='Retain the smaller beach pocket and connected low cliff-water contact. The sampled motion views do not reveal the prior angular substrate patch boundary or obvious texture swimming. Fresh wide view preserves the qualified composition. Narrow pale wet line, vertical reflected streaks and triangular cliff fragments remain visibly unfinished.',cost_decision='Accept measured local overhead of +0.0347..+0.17655 ms close and +0.2374..+0.3323 ms wide for this visible shore correction. This is a tradeoff, not a final frame-budget pass; retain the raw six-stage pairs and optimize during broader performance work.',remaining=['canonical terrain/canopy/shore recipe integration and save/reopen','cliff fragment/strata regularity and pale crests','waterline streaks and reflection/lighting quality','jetty/camp detail','current playable package and gameplay/VR performance','final reference match and user visual review'],full_AAA_complete=False,canonical_retained=False)
target=H/'qualification.json';assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ('decision','classification','source_sha256','cost')}))
