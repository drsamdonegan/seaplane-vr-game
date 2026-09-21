from pathlib import Path
import sys,json,hashlib,runpy,numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
sys.path.insert(0,str(R/'scripts/game'))
match=runpy.run_path(str(H.with_name('twig-continuity-v001')/'fast-correspondence.py'))['match_triangles']
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for index in sys.argv[1:]:
 record=json.loads((H/('native-import-'+index+'.json')).read_text());export=json.loads((H/'export-1/manifest.json').read_text());row=next(x for x in export['rows'] if x['lod']==2 and x['name'].endswith(index));assert sha(R/row['arrays'])==row['arrays_sha256'];d=dict(np.load(R/row['arrays']));proof=[]
 for section in record['lod2']['sections']:
  role=section['slot'];mask=d['material_indices']==role;expected=np.concatenate([d['vertices_cm'][d['faces'][mask]].reshape(-1,3)*[1,-1,1],d['corner_uvs'][mask].reshape(-1,2)*[1,-1]+[0,1],d['corner_normals'][mask].reshape(-1,3)*[1,-1,1]],axis=1);a={}
  for key,item in section['files'].items():
   assert sha(item['path'])==item['sha256'];a[key]=np.fromfile(item['path'],dtype=np.uint32 if key=='indices' else np.float32)
  ix=a['indices'];actual=np.concatenate([a['positions'].reshape(-1,3)[ix],a['uvs'].reshape(-1,2)[ix],a['normals'].reshape(-1,3)[ix]],axis=1);p=match(expected,actual);assert p['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS',p;proof.append(dict(slot=role,**p))
 assert sum(p['triangles'] for p in proof)==8285
 result=dict(result='SHRUB_SOURCE_NATIVE_PASS',index=index,source_sha256=export['blend_sha256'],sections=proof,unchanged_native_lods_exact=record['unchanged_native_lods_exact'],bounds_build_screens_exact=record['bounds_build_screens_exact'],whole_goal_accepted=False);(H/('native-verification-'+index+'.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(result=result['result'],index=index)),flush=True)
