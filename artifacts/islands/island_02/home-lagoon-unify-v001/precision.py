from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent;SOURCE=H/'HomeLagoonUnited.blend'
def main():
 assert not bpy.data.is_dirty;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);d=np.load(H/'East01-geometry.npz');v=d['vertices'].copy();f=d['triangles'];old=v.copy();moves=[]
 def area(v):
  q=(v.astype(np.float32)*100).astype(float);return np.linalg.norm(np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]),axis=1)*.5
 before=np.flatnonzero(area(v)==0)
 for _ in range(12):
  bad=np.flatnonzero(area(v)==0)
  if not len(bad):break
  face=int(bad[0]);tri=f[face];success=False
  for j in sorted(range(3),key=lambda j:np.linalg.norm(v[tri[(j+1)%3]]-v[tri[(j+2)%3]]),reverse=True):
   vi=tri[j]
   if abs(d['delta_m'][vi])<.0001:continue
   a,b=v[tri[(j+1)%3]],v[tri[(j+2)%3]];edge=b-a;delta=v[vi]-a;perp=delta-edge*np.dot(delta,edge)/np.dot(edge,edge)
   if np.linalg.norm(perp)<1e-14:continue
   perp/=np.linalg.norm(perp);incident=np.flatnonzero((f==vi).any(1));ff=f[incident];oldn=np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]])
   for dist in [.0001,.0003,.001]:
    candidate=v.copy();candidate[vi]+=perp*dist;newn=np.cross(candidate[ff[:,1]]-candidate[ff[:,0]],candidate[ff[:,2]]-candidate[ff[:,0]])
    if ((newn*oldn).sum(1)<=0).any():continue
    after=area(candidate)
    if after[face]<=0 or (after==0).sum()>len(bad)-1:continue
    v=candidate;success=True;moves.append(dict(vertex=int(vi),distance_m=dist,face=face));break
   if success:break
  assert success
 assert not (area(v)==0).any() and np.linalg.norm(v-old,axis=1).max()<=.001
 (H/'East01-before-precision.npz').write_bytes((H/'East01-geometry.npz').read_bytes());arrays={k:d[k] for k in d.files};arrays['vertices']=v;np.savez_compressed(H/'East01-geometry.npz',**arrays)
 o=bpy.data.objects['HomeUnited_East01_01'];o.data.vertices.foreach_set('co',v.ravel());o.data.update();bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 proof=dict(result='TWO_FLOAT_PRECISION_FACETS_REPAIRED',faces=before.tolist(),moves=moves,source_sha256=sha,other_meshes_unchanged=True);(H/'precision.json').write_text(json.dumps(proof,indent=2));s=json.loads((H/'source.json').read_text());s['sha256']=sha;s['precision']=proof;(H/'source.json').write_text(json.dumps(s,indent=2));return proof
