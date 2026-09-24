"""Closed oriented topology after the shared-cap reconstruction."""
from pathlib import Path
import json,numpy as np,hashlib
H=Path(__file__).parent
def run():
 m=json.loads((H/'manifest.json').read_text());rows=[]
 with (H/'DriftwoodCove_CliffCage.blend').open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==m['source_sha256']
 for row in m['records']:
  d=np.load(H/(row['name']+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];edges=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];unique,inverse,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True,return_inverse=True);winding=np.zeros(len(unique),int);np.add.at(winding,inverse,np.where(edges[:,0]<edges[:,1],1,-1));assert np.all(count==2) and np.all(winding==0)
  xyz=v[f].astype(float);area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2;assert np.all(np.isfinite(v)) and area.min()>1e-10
  cm=(v*np.array([100,-100,100],np.float32)).astype(float);native_area=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)/2;assert native_area.min()>0
  rows.append(dict(name=row['name'],vertices=len(v),used_vertices=len(np.unique(f)),triangles=len(f),edges=len(unique),open_or_nonmanifold_edges=0,bad_winding_edges=0,minimum_source_area_m2=float(area.min()),minimum_native_area_cm2=float(native_area.min())))
 r=dict(result='CLOSED_ORIENTED_PAIRED_TOPOLOGY_PASS',source_sha256=m['source_sha256'],records=rows,scope='Closed oriented edge incidence and finite nondegenerate triangles. Does not alone establish nonintersection.')
 (H/'topology-proof.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':run()
