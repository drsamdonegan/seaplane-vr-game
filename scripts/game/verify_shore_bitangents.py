"""Compare complete render tangent bases with FBX using the native UV convention."""
from pathlib import Path
import gzip,json,sys,hashlib
import numpy as np
from scipy.spatial import cKDTree
import canopy_fbx as F
from verify_shore_shading import layer_values
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]
def main():
 folder=ROOT/'gates/mcp/rock-bitangents-read-1';file=folder/'basis.json.gz';receipt=json.loads((folder/'result.json').read_text());assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt['sha256'];rows=[]
 for row in json.loads(gzip.decompress(file.read_bytes()))['lods']:
  name=row['name']+('_LOD'+str(row['lod']) if row['lod'] else '');src=ROOT/'artifacts/environment/shore-rocks-v1'/(name+'.fbx');e=F.parse(src);root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(src));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry')
  n=e['corner_normals']*[1,-1,1];t=layer_values(g,'LayerElementTangent','Tangents',e['faces'],3)*[1,-1,1]
  # Native UV.v=1-FBX.v reverses the bitangent, in addition to reflecting world Y.
  bt=-layer_values(g,'LayerElementBinormal','Binormals',e['faces'],3)*[1,-1,1]
  points=e['vertices_cm']*[1,-1,1];unique,ids=np.unique(points,axis=0,return_inverse=True);actual=np.array(row['triangles']);dist,ai=cKDTree(unique).query(actual[:,:,:3].reshape(-1,3))
  expected=np.concatenate([points[e['faces']],n.reshape(-1,3,3),t.reshape(-1,3,3),bt.reshape(-1,3,3)],axis=2)
  k,w,c=canonical(ids[e['faces']],np.zeros(len(expected)),expected);ak,h,ac=canonical(ai.reshape(-1,3),np.zeros(len(actual)),actual);assert np.array_equal(k,ak)
  dot=(w[:,:,9:12]*h[:,:,9:12]).sum(2);den=np.linalg.norm(w[:,:,9:12],axis=2)*np.linalg.norm(h[:,:,9:12],axis=2);angle=np.degrees(np.arccos(np.clip(dot/den,-1,1)))
  rows.append(dict(name=name,triangles=len(actual),position_cm=float(np.abs(w[:,:,:3]-h[:,:,:3]).max()),normal_component=float(np.abs(w[:,:,3:6]-h[:,:,3:6]).max()),tangent_component=float(np.abs(w[:,:,6:9]-h[:,:,6:9]).max()),bitangent_angle_max_deg=float(angle.max()),bitangent_angle_p99_deg=float(np.percentile(angle,99)),opposed_bitangent_corners=int((dot<0).sum()),winding_agrees=bool((np.sum(c*ac,axis=1)>0).all())))
 out=ROOT/'gates/rock-normal-map/bitangent-comparison.json';assert not out.exists();out.write_text(json.dumps(dict(rows=rows,scope='Actual render-data GeometryScript N/T/B overlays versus source FBX with Y reflection and UV.v reversal.'),indent=2)+'\n');print(json.dumps(rows))
if __name__=='__main__':main()
