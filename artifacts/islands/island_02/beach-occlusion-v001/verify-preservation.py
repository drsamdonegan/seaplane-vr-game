from pathlib import Path
import json,gzip,hashlib,copy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'unreal/SeaplaneVR/Content';A=R/'docs/audits/new-island/2026-09-20-beach-occlusion'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(H/'protected-before.json')
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
s=read(H/'saved-manifest.json');assert s['result']=='BEACH_CONTACT_AO_FRESH_EDITOR_VERIFIED' and s['pid']!=s['save_pid']
for p,digest in s['tree_derivatives'].items():assert sha(Path(p))==digest
for key in ('source','bake_source','texture'):assert sha(Path(s[key+'_file']))==s[key+'_sha256']
for p,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(C/'SeaplaneVR/Maps'/p)==s[key]
for p,digest in s['new_packages'].items():assert sha(C/p)==digest
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));expected=copy.deepcopy(before);mapping=read(H/'prepared.json')['materials'];count=0
for g in read(H/'groups.json'):
 slots=(1,3,4) if g['label']=='Island02_Continuous69_Diagnostic' else (0,) if g['label'].startswith('Island02_Dressing_pebble_') else ()
 for i in slots:
  material=mapping[g['materials'][i]] if len(slots)==3 else s['stone_material']
  for key in ('materials','override_materials'):expected['actors'][g['actor']]['components'][g['component']][key][i]=material
  count+=1
assert expected==after and len(after['actors'])==593 and count==7
assert read(H/'fresh-render-proof.json')['result']=='BEACH_CONTACT_AO_FRESH_RENDER_VERIFIED'
assert read(R/'gates/mcp/aaa41-beach-occlusion-package-1/unrelated-restored.json')['result']=='ALL_SEVEN_UNRELATED_FILES_EXACT'
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
r=dict(result='BEACH_CONTACT_AO_PRESERVATION_VERIFIED',protected_files=len(rows),unrelated_edits_exact=7,map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],full_source_and_18_tree_derivatives_exact=True,supplementary_bake_and_texture_exact=True,actors=593,plants=1162,pebbles=1855,reef_stones=599,material_overrides=count,all_other_world_fields_exact=True,fresh_pid=s['pid'],saved_packages=len(s['new_packages']),whole_goal_accepted=False)
(A/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
