from pathlib import Path
import json,gzip,hashlib,copy,re
H=Path(__file__).parent;R=H.parents[3];C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');p=read(H/'protected-before.json');saved=read(H/'saved-manifest.json');assert saved['save_pid']!=saved['pid']
for row in p+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for k,v in saved['new_packages'].items():assert sha(C/k)==v
for key in ('source','grass_source','jetty_source'):assert sha(Path(saved[key+'_file']))==saved[key+'_sha256']
for k,v in saved['tree_derivatives'].items():assert sha(Path(k))==v
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
before=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));changes=[]
for ak,actor in before['actors'].items():
 target=after['actors'][ak]
 if actor['label']=='Island02_BarrelJetty':
  actor['transform']=target['transform']
  for ck,c in actor['components'].items():
   for key in ('relative_transform','world_transform','mesh'):
    if c.get(key)!=target['components'][ck].get(key):changes.append(ck+'.'+key);c[key]=target['components'][ck][key]
 for ck,c in actor['components'].items():
  lc=c.get('lighting_settings',{});rc=target['components'][ck].get('lighting_settings',{})
  if 'light_color' in lc:
   assert re.sub(r'0x[0-9a-fA-F]+','ADDR',lc['light_color'])==re.sub(r'0x[0-9a-fA-F]+','ADDR',rc['light_color']);lc['light_color']=rc['light_color']
assert before==after and len(after['actors'])==593 and len(changes)==7
assert read(H/'source-walk-controls.json')['result']=='SOURCE_CENTRE_WALK_CORRIDOR_CHECKED'
motion=read(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa54-floating-motion-1/result.json'));assert motion['result']=='JETTY_MOTION_PASS'
r=dict(result='JETTY_SHAPE_PRESERVATION_PASS',protected_files=len(p),external_files=len(b['external_files']),actors=593,only_jetty_transform_and_two_meshes_changed=True,materials_exact=True,floating_motion_samples=len(motion['samples']),floating_height_range_cm=motion['height_range_cm'],map_sha256=saved['map_sha256'],whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
