"""Independent saved FBX versus native render corner comparison."""
from pathlib import Path
import gzip,json,sys,hashlib,argparse
import numpy as np
from scipy.spatial import cKDTree
import canopy_fbx as F
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]
def layer_values(g,layer,key,faces,width):
 l=F.child(g,layer);a=np.array(F.child(l,key).props[0]).reshape(-1,width)
 ref=F.child(l,'ReferenceInformationType').props[0]
 if ref==b'IndexToDirect':a=a[np.array(F.child(l,key+'Index').props[0])]
 else:assert ref==b'Direct'
 mapping=F.child(l,'MappingInformationType').props[0]
 if mapping in (b'ByVertice',b'ByVertex'):a=a[faces.reshape(-1)]
 else:assert mapping==b'ByPolygonVertex'
 return a
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--run',default='rock-normal-read-1');parser.add_argument('--output',default='gates/rock-normal-read/correspondence.json');args=parser.parse_args()
 folder=ROOT/'gates/mcp'/args.run;receipt=json.loads((folder/'result.json').read_text());payload=folder/'render.json.gz'
 assert hashlib.sha256(payload.read_bytes()).hexdigest()==receipt['render_sha256']
 rows=[]
 for row in json.loads(gzip.decompress(payload.read_bytes()))['lods']:
  name=row['name']+('_LOD'+str(row['lod']) if row['lod'] else '');file=ROOT/'artifacts/environment/shore-rocks-v1'/(name+'.fbx');e=F.parse(file)
  root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry')
  tangent=layer_values(g,'LayerElementTangent','Tangents',e['faces'],3)*[1,-1,1]
  uv=layer_values(g,'LayerElementUV','UV',e['faces'],2);uv[:,1]=1-uv[:,1]
  points=e['vertices_cm']*[1,-1,1];unique,ids=np.unique(points,axis=0,return_inverse=True)
  actual=np.array(row['vertices'])[row['indices']].reshape(-1,3,12)
  dist,aid=cKDTree(unique).query(actual[:,:,:3].reshape(-1,3))
  expected=np.concatenate([points[e['faces']],e['corner_normals'].reshape(-1,3,3)*[1,-1,1],uv.reshape(-1,3,2),tangent.reshape(-1,3,3)],axis=2)
  keys,want,cross=canonical(ids[e['faces']],np.zeros(len(e['faces'])),expected)
  ak,have,ac=canonical(aid.reshape(-1,3),np.zeros(len(actual)),actual)
  assert np.array_equal(keys,ak),'Native triangle correspondence differs'
  delta=np.abs(want-have[:,:,:11]);n=have[:,:,3:6];t=have[:,:,8:11]
  rows.append(dict(name=name,triangles=len(actual),fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),position_cm=float(delta[:,:,:3].max()),normal_component=float(delta[:,:,3:6].max()),uv=float(delta[:,:,6:8].max()),tangent_component=float(delta[:,:,8:11].max()),normal_tangent_dot_max=float(np.abs((n*t).sum(2)).max()),normal_length_min=float(np.linalg.norm(n,axis=2).min()),tangent_length_min=float(np.linalg.norm(t,axis=2).min()),winding_agrees=bool((np.sum(cross*ac,axis=1)>0).all()),settings=row['settings']))
 result=dict(scope='Native render positions, oriented triangles, UV0, normals and tangent X versus saved FBX; tangent handedness, decoded normal texture and visual shading remain separate.',rows=rows)
 out=ROOT/args.output;assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
