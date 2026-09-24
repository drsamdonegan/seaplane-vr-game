from pathlib import Path
import json,hashlib,gzip,subprocess,runpy,copy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-shelf-transition'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(R/'docs/audits/new-island/2026-09-19-shore-integration/preservation.json')['rows'];prior=read(H.with_name('shore-integration-v001')/'saved-manifest.json');rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));expected=copy.deepcopy(before);g=read(H/'group.json');expected['actors'][g['actor']]['components'][g['component']]['mesh']='/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial/SM_Island02_ShelfFairing01.SM_Island02_ShelfFairing01';q=read(H/'water-inspection.json');water=read(H/'water-manifest.json')
for key in ('materials','override_materials'):expected['actors'][q['actor']]['components'][q['component']][key]=[water['material']]
oldrows=read(H.with_name('reef-clusters-v001')/'placements.json')['rows'];shifts={r['name']:r['shift_z_m'] for r in read(H/'reef-adjustments.json')};changed=0;roundoff=0.
for group in read(H/'reef-groups.json'):
 a=expected['actors'][group['actor']]['components'][group['component']];b=after['actors'][group['actor']]['components'][group['component']];stones=[r for r in oldrows if r['variant']==group['variant']]
 for row,x,y in zip(stones,a['instance_local_transforms'],b['instance_local_transforms']):
  delta=shifts[row['name']];assert x[:2]==y[:2] and abs(y[2]-x[2]-delta*100)<1e-6;error=max(abs(i-j) for i,j in zip(x[3:],y[3:]));assert error<1e-12;roundoff=max(roundoff,error)
  if delta:changed+=1
  else:assert x==y
 for key in ('instance_local_transforms','instance_transforms_sha256'):a[key]=b[key]
stable=runpy.run_path(str(R/'scripts/game/navigation_scene_contract.py'))['stable_color_repr']
def normalize(v):
 if isinstance(v,dict):return {k:normalize(x) for k,x in v.items()}
 if isinstance(v,list):return [normalize(x) for x in v]
 return stable(v)
assert normalize(expected)==normalize(after) and len(after['actors'])==593 and changed==71
content_changes=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert content_changes==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],content_changes
saved=read(H/'saved-manifest.json');assert sha(Path(saved['source_file']))==saved['source_sha256'];assert sha(H.with_name('crown-lod-v001')/'DriftwoodCove_CrownLOD01.blend')==saved['tree_source_sha256'];assert sha(R/content_changes[0])==saved['map_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
initial=read(R/'gates/mcp/aaa33-shelf-transition-native-1/unrelated-before.json');unrelated=read(R/'gates/mcp/aaa33-shelf-transition-package-1/unrelated-before.json');assert {x['path']:x['sha256'] for x in unrelated}=={x['path']:x['sha256'] for x in initial}
for row in unrelated:assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
proof=dict(result='SHELF_TRANSITION_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=content_changes,built_data_exact=True,unrelated_edits_exact=7,actors=593,changed_stone_heights=changed,reef_rotation_scale_max_roundoff=roundoff,added_actors=0,scope='Protected hashes and full native observer differ only in terrain mesh, dependent depth texture material and71reef heights. Source cliff/dry/route geometry fixed; native poses allow documented floating-point decomposition roundoff.')
(A/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='rows'}))
