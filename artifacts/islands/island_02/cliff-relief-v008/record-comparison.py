"""Archive matched native evidence after an explicit, actual visual decision."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-continuous-strata'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
decision=read(H/'art-decision.json');assert decision['reviewed_all_images'] is True and decision['retained'] is False and decision['full_AAA_complete'] is False
assert not (OUT/'visual-review.json').exists()
images=[];sources={};checks={}
for version in (7,8):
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
r=dict(**decision,sources=sources,checks=checks,images=images,field_diagnosis=read(H/'spall-diagnosis.json'),ledge_diagnosis=read(H/'ledge-diagnosis.json'))
for path in (H/'visual-review.json',H.with_name('cliff-relief-v007')/'visual-review.json',OUT/'visual-review.json'):path.write_text(json.dumps(r,indent=2)+'\n')
table='| Canonical V35 | V7 continuous strata | V8 finite fracture cuts |\n|---|---|---|\n'
for view in ('detail','flank','wide'):table+='| '+' | '.join(f'![{label}](v{version}-{stage}-{view}.png)' for label,version,stage in [('Before',8,'before'),('V7',7,'after'),('V8',8,'after')])+' |\n'
stats='\n'.join(f"- V{v}: {s['triangles']:,} triangles across two meshes, {s['added_vertices']:,} added vertices; final maximum sampled edge error {s['final_maximum_sample_error_m']:.6f}m. Source `{s['sha256']}`." for v,s in sources.items())
(OUT/'README.md').write_text('# Continuous strata and finite fractures\n\n'+decision['summary']+'\n\n'+table+'\n## Findings\n\n'+'\n'.join('- '+x for x in decision['findings'])+'\n\n## Source and native evidence\n\n'+stats+'''

Both complete840-object sources saved and reopened through Blender MCP. Only
sectors04/05 change. All822approved plants,840poses,9269shared positions, original
cap perimeters,Z and low shore remain exact. Both solids stay closed with positive
volume and consistent winding. UV refinement introduces no new seam locations.
Finite crossing and root checks pass, with scope exclusions recorded in the reports.

Each native trial passes source/native geometry and role correspondence,48contact
rays,7route sweeps,822roots,jetty and529homeactors/1697protectedpackages. Each world
differs only by two mesh references. Six saved, unbound packages per trial remain
for reproduction. Checkpoint requires exact world/map restoration, every previous
package byte unchanged and normal shutdown of both Blender and Unreal owners.

All twelve mono native captures were inspected. Cameras match exactly; materials
and lights are unchanged. Water animation differs. Compact reference6, original2
and the priorV6 close view were also inspected. Previous licensed scan suitability
and assembly failures were read before deciding against repeated stretched sheets.

## Limits and next action

'''+decision['limits']+'\n\n'+decision['next_action']+'\n\nFull NI-AAA remains active; no new playable package or final user approval is claimed.\n')
print(json.dumps(dict(decision=decision['decision'],images=len(images),sources=sources,retained=False)))
