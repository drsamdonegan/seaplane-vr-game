"""Verify the retained scene's authorized binding delta and protected file bytes."""
from pathlib import Path
import json,gzip,hashlib,re,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-crown-lod'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');selectors={Path(x['config']):x for x in read(H/'launcher-selection.json')['selectors']} if (H/'launcher-selection.json').exists() else {};unchanged=0
for row in read(H/'protected-before.json')['rows']:
 p=R/row['path']
 if row['category']=='map_until_delivery':assert sha(p)==saved['map_sha256'] and row['sha256']==saved['prior_map_sha256']==sha(H/'JourneyBeforeCrownLOD.umap.rollback')
 elif row['category']=='selectors_exact' and p in selectors:
  s=selectors[p];assert s['before_sha256']==row['sha256'];assert sha(p)==s['after_sha256'];assert dict(json.loads(s['before_text']),packaged_build=s['selected_package'])==read(p)
 else:assert sha(p)==row['sha256'],str(p);unchanged+=1
for folder in ['LeafPolish_V1Trial','CrownPrototype_V2']:
 for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/folder).glob('*.uasset'):
  relative=p.relative_to(R).as_posix();blob=subprocess.check_output(['git','show','4299b57f:'+relative],cwd=R);assert blob.startswith(b'version https://git-lfs.github.com/spec/v1\n');assert sha(p)==next(x[11:] for x in blob.decode().splitlines() if x.startswith('oid sha256:'))
for path,digest in saved['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));i=read(H/'inspection.json');a=before['actors'][i['actor']]['components'][i['component']];b=after['actors'][i['actor']]['components'][i['component']];assert a['instance_transforms_sha256']==b['instance_transforms_sha256'];a['mesh']=b['mesh'];assert a['materials']==b['materials'][:3] and a['override_materials'][:3]==b['override_materials'][:3] and all(x is None for x in a['override_materials'][3:]);assert len(b['materials'])==len(b['override_materials'])==4 and b['materials'][-1].endswith('/M_Leaves03.M_Leaves03');a['materials']=b['materials'];a['override_materials']=b['override_materials']
def normalize(x):
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
 if isinstance(x,list):return [normalize(v) for v in x]
 if isinstance(x,str) and x.startswith("<Struct 'LinearColor'"):return re.sub(r'0x[0-9A-Fa-f]+','0xADDRESS',x)
 return x
assert normalize(before)==normalize(after),'Unexpected full world delta'
assert sha(H.with_name('shore-finish-v001')/'DriftwoodCove_ShoreFinish01.blend')==saved['source_sha256'];assert sha(H/'DriftwoodCove_CrownLOD01.blend')==saved['tree_source_sha256']
out=dict(result='CROWN_LOD1_PROTECTED_SCOPE_VERIFIED',unchanged_protected_files=unchanged,authorized_map=1,authorized_selectors=len(selectors),only_one_mesh_binding_and_new_far_leaf_slot=True,all_1162_instance_pose_hashes_exact=True,original_crown_and_accepted_leaf_assets_match_parent_commit=True,whole_goal_accepted=False);(A/'preservation.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
