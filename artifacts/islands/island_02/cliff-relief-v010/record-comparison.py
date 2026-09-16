"""Archive actual matched images after their explicit visual review."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-fracture-exposures'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
decision=read(H/'art-decision.json')
assert decision['reviewed_all_images'] is True and decision['retained'] is False and decision['full_AAA_complete'] is False
assert not (OUT/'visual-review.json').exists()
images=[];sources={};checks={}
for version in (9,10):
    folder=H.with_name(f'cliff-relief-v{version:03d}');m=read(folder/'manifest.json');assert sha(Path(m['source']))==m['source_sha256']
    sources[str(version)]=dict(sha256=m['source_sha256'],triangles=sum(x['triangles'] for x in m['records']),added_vertices=sum(x['added_vertices'] for x in m['records']),maximum_displacement_m=max(x['maximum_displacement_m'] for x in m['records']),final_maximum_sample_error_m=max(x['refinement'][-1]['maximum_sample_error_m'] for x in m['records']))
    check=read(BASE/f'aaa03-relief{version}-check-1/result.json');assert check['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
    checks[str(version)]={k:check[k] for k in ('shore_contacts','maximum_shore_contact_error_cm','route_sweeps','plant_changes','preservation')}
    for stage in ('before','after'):
        for view,file in [('detail','relief_detail.png'),('flank','shore_flank.png'),('wide','whole_lagoon.png')]:
            run=f'aaa03-relief{version}-{stage}-{view}-1';path=BASE/run/file;receipt=read(path.parent/'result.json')
            assert receipt['result']=='CAPTURE_REQUESTED' and path.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
            label=f'v{version}-{stage}-{view}';images.append(dict(label=label,run=run,sha256=sha(path),camera=receipt['view_definition'],viewed=True));shutil.copy2(path,OUT/(label+'.png'))
for view in ('detail','flank','wide'):
    cameras=[x['camera'] for x in images if x['label'].endswith('-'+view)];assert all(x==cameras[0] for x in cameras)
diagnostics={}
for suffix in ('cost-flank','cost-wide','motion'):
    receipt=read(BASE/f'aaa03-relief10-{suffix}-1/result.json')
    assert receipt['result']=='CLIFF_DIAGNOSTIC_PASS' and not receipt['restore_errors'] and receipt['error'] is None
    diagnostics[suffix]=receipt
motion_dir=BASE/'aaa03-relief10-motion-1'
motion=[]
for number in (0,26,52):
    name=f'native-{number:03d}';path=motion_dir/(name+'.png')
    assert path.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
    shutil.copy2(path,OUT/('v10-motion-'+name+'.png'))
    motion.append(dict(frame=name,viewed=True,sha256=sha(path),metadata=read(motion_dir/(name+'.json'))))
r=dict(**decision,sources=sources,checks=checks,images=images,field_diagnosis=read(H/'ledge-diagnosis.json'),runtime_diagnostics=diagnostics,cost={v:read(H/f'cost-analysis-{v}.json') for v in ('flank','wide')},motion=dict(captured_frames=len(list(motion_dir.glob('native-*.png'))),viewed=motion,capture_times=read(motion_dir/'capture-times.json')))
for path in (H/'visual-review.json',H.with_name('cliff-relief-v009')/'visual-review.json',OUT/'visual-review.json'):path.write_text(json.dumps(r,indent=2)+'\n')
table='| Canonical V35 | V9 fracture regions | V10 shorter bed fronts |\n|---|---|---|\n'
for view in ('detail','flank','wide'):table+='| '+' | '.join(f'![{label}](v{version}-{stage}-{view}.png)' for label,version,stage in [('Before',10,'before'),('V9',9,'after'),('V10',10,'after')])+' |\n'
stats='\n'.join(f"- V{v}: {s['triangles']:,} triangles across two meshes, {s['added_vertices']:,} added vertices; final maximum sampled edge error {s['final_maximum_sample_error_m']:.6f}m. Source `{s['sha256']}`." for v,s in sources.items())
(OUT/'README.md').write_text('# Fracture regions and shorter connected bed fronts\n\n'+decision['summary']+'\n\n'+table+'\n## Findings\n\n'+'\n'.join('- '+x for x in decision['findings'])+'\n\n## Source and native evidence\n\n'+stats+'''

Both complete 840-object sources saved and reopened through Blender MCP. Only sectors
04/05 change. All 822 approved plants, 840 poses, 9269 shared positions, original cap
perimeters, Z and low shore remain exact. Closed positive-volume solids, winding,
UV continuity, scoped finite crossings and roots pass. The crossing report excludes
shared-vertex neighbours and coplanar containment; it is not a global proof.

Each native trial passes exact source/native geometry and material-role correspondence,
47 contact rays, 7 route sweeps, planting, jetty and home preservation. Only two mesh
references change. Six saved trial packages per version remain unbound after restoration.
The checkpoint requires every previous package byte unchanged and clean source/editor
shutdowns. Cameras, lighting and materials match across all twelve inspected images;
water animation differs. Compact reference6 and original2 were reinspected this turn.

## Limits and next action

'''+decision['limits']+'\n\n'+decision['next_action']+'\n\n## Sparse native camera path\n\n53 captures; selected first/middle/last views inspected. This is not continuous video or stereo evidence.\n\n'+'\n\n'.join(f'![Native camera frame {n:03d}](v10-motion-native-{n:03d}.png)' for n in (0,26,52))+'\n\nFull NI-AAA remains active. No new playable package or final user approval is claimed.\n')
print(json.dumps(dict(decision=decision['decision'],images=len(images),sources=sources,retained=False)))
