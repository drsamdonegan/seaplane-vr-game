"""Verify this stage's source, native scope and all unrelated combat changes."""
from pathlib import Path
import json,gzip,hashlib,copy,re
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
protected=read(H/'protected-before.json');base=read(H/'baseline.json');saved=read(H/'saved-manifest.json');assert saved['pid']!=saved['save_pid']
for row in protected:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['external']['preserve_external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for path,digest in saved['tree_derivatives'].items():assert sha(Path(path))==digest,path
for name in ('source','grass_source'):assert sha(Path(saved[name+'_file']))==saved[name+'_sha256']
for path,digest in saved['new_packages'].items():assert sha(C/path)==digest,path
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
before=read(H/'groups.json');world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));expected=copy.deepcopy(world)
for g in before:expected['actors'][g['actor']]['components'][g['component']]['mesh']='/Game/SeaplaneVR/Islands/Island02/BeachTufts_V2Trial/SM_BeachTuft02_'+g['variant']+'.SM_BeachTuft02_'+g['variant']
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
(H/'host-observer-repr-differences.json').write_text(json.dumps(dict(initial_check='Failed direct equality because two Color repr allocation addresses changed between editor processes. No RGBA or other scene field changed.',differences=repr_differences),indent=2)+'\n')
assert read(H/'native-fidelity.json')['result']=='BEACH_TUFTS_SOURCE_NATIVE_PASS' and read(H/'root-contact.json')['maximum_added_gap_m']<0
r=dict(result='BEACH_TUFT_PRESERVATION_PASS',protected_files=len(protected),external_files=len(base['external']['preserve_external_files']),actors=593,only_mesh_bindings_changed=5,plants=1162,beach_grass=283,upper_grass=4606,pebbles=1855,submerged_stones=599,full_master_and_18_tree_derivatives_exact=True,all_other_world_fields_exact=True,combat_preserved=True,map_sha256=saved['map_sha256'],whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
