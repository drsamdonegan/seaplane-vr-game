"""Verify this stage's source, native scope and all unrelated combat changes."""
from pathlib import Path
import json,gzip,hashlib,copy,re
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
protected=read(H/'protected-before.json');base=read(H/'baseline.json');saved=read(H/'saved-manifest.json');assert saved['pid']!=saved['save_pid']
for row in protected:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for path,digest in saved['tree_derivatives'].items():assert sha(Path(path))==digest,path
for name in ('source','grass_source'):assert sha(Path(saved[name+'_file']))==saved[name+'_sha256']
for path,digest in saved['new_packages'].items():assert sha(C/path)==digest,path
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));expected=copy.deepcopy(world)
info=read(H/'group.json');expected['actors'][info['actor']]['components'][info['component']]['mesh']='/Game/SeaplaneVR/Islands/Island02/ShorelineForm_V1Trial/SM_Island02_ShorelineForm01.SM_Island02_ShorelineForm01'
water=read(H/'water-inspection.json');candidate=read(H/'water-manifest.json')
for k in ('materials','override_materials'):expected['actors'][water['actor']]['components'][water['component']][k]=[candidate['material']]
actual=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));changed=0;roundoff=0.
for group in read(H/'stone-mapping.json'):
 a=expected['actors'][group['actor']]['components'][group['component']];b=actual['actors'][group['actor']]['components'][group['component']]
 for item,x,y in zip(group['rows'],a['instance_local_transforms'],b['instance_local_transforms']):
  dz=item['shift_z_m'];assert x[:2]==y[:2] and abs(y[2]-x[2]-100*dz)<1e-5;err=max(abs(i-j) for i,j in zip(x[3:],y[3:]));assert err<1e-12;roundoff=max(roundoff,err)
  if dz:changed+=1
  else:assert x==y
 for k in ('instance_local_transforms','instance_transforms_sha256'):a[k]=b[k]
assert changed==693
# UE's Color repr embeds an allocation address that changes across editor owners.
# Compare all serialized RGBA values exactly; ignore only that address in light_color.
repr_differences=[]
for ak,actor in expected['actors'].items():
 for ck,component in actor['components'].items():
  left=component.get('lighting_settings',{});right=actual['actors'][ak]['components'][ck].get('lighting_settings',{})
  if 'light_color' in left and left['light_color']!=right.get('light_color'):
   a=left['light_color'];b=right['light_color'];pattern=r"^<Struct 'Color' \(0x[0-9a-fA-F]+\) (\{b: \d+, g: \d+, r: \d+, a: \d+\})>$"
   ma=re.fullmatch(pattern,a);mb=re.fullmatch(pattern,b);assert ma and mb and ma[1]==mb[1],(a,b)
   repr_differences.append(dict(actor=ak,component=ck,before=a,after=b,rgba_exact=True));left['light_color']=b
assert expected==actual and len(actual['actors'])==593
(H/'host-observer-repr-differences.json').write_text(json.dumps(dict(comparison='All serialized fields exact; only allocation addresses in light_color may be normalized when RGBA values match. Empty differences means no normalization was needed.',differences=repr_differences),indent=2)+'\n')
assert candidate['graph_signature']==saved['signature']
r=dict(result='SHORELINE_FORM_PRESERVATION_PASS',protected_files=len(protected),external_files=len(base['external_files']),actors=593,terrain_mesh_bindings=1,water_material_bindings=1,stone_heights_changed=changed,rotation_scale_roundoff=roundoff,plants=1162,beach_grass=283,upper_grass=4606,pebbles=1855,submerged_stones=599,original_master_preserved_new_master_verified=True,tree_derivatives_exact=True,all_other_world_fields_exact=True,combat_preserved=True,map_sha256=saved['map_sha256'],whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
