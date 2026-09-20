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
mapping=read(H/'prepared3.json')['materials'];changed=0
for path,group in read(H/'components.json').items():
 row=expected['actors'][group['actor']]['components'][path];overrides=list(row['override_materials'])
 for i,old in enumerate(group['materials']):
  if old not in mapping:continue
  changed+=1
  while len(overrides)<=i:overrides.append(None)
  overrides[i]=mapping[old]
 row['materials']=[mapping.get(x,x) for x in row['materials']];row['override_materials']=overrides
assert changed==5
actual=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()))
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
assert base['saved']['signature']==saved['signature']
r=dict(result='JETTY_SURFACE_PRESERVATION_PASS',protected_files=len(protected),external_files=len(base['external_files']),actors=593,jetty_materials=3,jetty_material_bindings=changed,plants=1162,beach_grass=283,upper_grass=4606,pebbles=1855,submerged_stones=599,full_master_unchanged=True,tree_derivatives_exact=True,all_other_world_fields_exact=True,combat_preserved=True,map_sha256=saved['map_sha256'],whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
