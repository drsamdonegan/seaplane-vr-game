from pathlib import Path
import sys,json,hashlib,re,runpy,numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;sys.path.insert(0,str(R/'scripts/game'))
match_triangles=runpy.run_path(str(H.with_name('twig-continuity-v001')/'fast-correspondence.py'))['match_triangles']
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in sys.argv[1:]:
 folder=H/name;r=json.loads((folder/'native-import.json').read_text());export=json.loads((folder/'export-1/manifest.json').read_text());proof=[]
 for lod,native in enumerate(r['rows']):
  row=export['rows'][lod];assert sha(R/row['arrays'])==row['arrays_sha256'];data=dict(np.load(R/row['arrays']));sections=[]
  for section in native['sections']:
   role=section['slot'];mask=data['material_indices']==role;xyz=data['vertices_cm'][data['faces'][mask]].reshape(-1,3)*[1,-1,1];uv=data['corner_uvs'][mask].reshape(-1,2)*[1,-1]+[0,1];normal=data['corner_normals'][mask].reshape(-1,3)*[1,-1,1];expected=np.concatenate([xyz,uv,normal],axis=1);arrays={}
   for field,record in section['files'].items():
    assert sha(record['path'])==record['sha256'];arrays[field]=np.fromfile(record['path'],dtype=np.uint32 if field=='indices' else np.float32)
   ix=arrays['indices'];actual=np.concatenate([arrays['positions'].reshape(-1,3)[ix],arrays['uvs'].reshape(-1,2)[ix],arrays['normals'].reshape(-1,3)[ix]],axis=1);p=match_triangles(expected,actual);assert p['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS',p;assert not section['collision'];sections.append(dict(slot=role,**p))
  assert sum(x['triangles'] for x in sections)==row['triangles'];proof.append(dict(lod=lod,sections=sections))
 stable=lambda x:re.sub(r'0x[0-9A-Fa-f]+','<address>',x)
 assert np.allclose(r['screens'],([1,.3,.1,.025] if name.startswith('direct-near') else [1,.6,.3,.1,.025][:len(r['rows'])]),rtol=0,atol=3e-8);assert list(map(stable,r['build_after']))==[stable(r['metadata_before']['build'][i]) for i in ((0,1,2,3) if name.startswith('direct-near') else (0,0,1,2,3)[:len(r['rows'])])];assert stable(r['bounds'])==stable(r['metadata_before']['bounds'])
 result=dict(result='TRANSITION_SOURCE_NATIVE_PASS',name=name,lods=proof,source_sha256=export['blend_sha256'],original_build_settings_and_bounds_exact=True,whole_goal_accepted=False);(folder/'native-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(name=name,result=result['result'],triangles=[sum(x['triangles'] for x in row['sections']) for row in proof])),flush=True)
