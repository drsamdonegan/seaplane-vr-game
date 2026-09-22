"""Create deterministic numerical relief proposal helpers from audited refinement code."""
from pathlib import Path
H=Path(__file__).parent;B=H.with_name('coast-seam-v001')
template=(B/'proposal.py').read_text();refine=template[template.index(' def refine('):template.index(' for plane in [-.8')]
refine=refine.replace('(lo[:,0]<60)&(hi[:,0]>-60)&(lo[:,1]<132)&(hi[:,1]>5)&(lo[:,2]<-.8)&(hi[:,2]>-37)','(lo[:,0]<48)&(hi[:,0]>-48)&(lo[:,1]<113)&(hi[:,1]>66)&(lo[:,2]<-.8)&(hi[:,2]>-12)').replace('>1.0)',">cfg['refine_edge_m'])")
head='''"""Conforming source-data refinement and layered relief; Blender source remains unchanged here."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001')
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def run():
 assert not (H/'refinement.npz').exists()
 cfg=json.loads((H/'relief-config.json').read_text());raw=np.load(S/'terrain-before.npz');old=np.load(S/'proposal.npz')['vertices'];faces=raw['faces'].copy();v=old.astype(np.float64)*[1,-1,1];parent=np.arange(len(faces),dtype=np.int32);bary={};history=[];original_count=len(faces)
 def noise(y,z,salt):
  iy=np.floor(y);iz=np.floor(z);fy=y-iy;fz=z-iz
  def h(a,b):
   value=np.sin(a*127.1+b*311.7+salt*74.7)*43758.5453123;return value-np.floor(value)
  return ((1-fy)*h(iy,iz)+fy*h(iy+1,iz))*(1-fz)+((1-fy)*h(iy,iz+1)+fy*h(iy+1,iz+1))*fz
 def weight(vv):
  x,y,z=vv.T;side=smooth((np.abs(x)-cfg['central_half_width_m'])/cfg['inner_x_fade_m'])*(1-smooth((np.abs(x)-cfg['outer_x_start_m'])/cfg['outer_x_fade_m']))
  along=smooth((y-cfg['region_y_m'][0])/cfg['along_fade_m'][0])*(1-smooth((y-(cfg['region_y_m'][1]-cfg['along_fade_m'][1]))/cfg['along_fade_m'][1]))
  depth=smooth((-z+cfg['dry_z_m'])/cfg['upper_depth_fade_m'])*(1-smooth((-z-cfg['deep_start_m'])/cfg['deep_fade_m']))
  geology=np.zeros_like(y)
  for i,(ys,zs,amount) in enumerate(cfg['noise_scales']):geology+=amount*noise(y/ys,(z+.18*np.sin(y*.29+np.sign(x)))/zs,cfg['noise_salt']+i*19+np.sign(x)*3)
  return side*along*depth*(.10+.90*geology)
'''
tail=''' for plane in cfg['planes_m']:refine(plane)
 for i in range(cfg['max_refinement_passes']):
  if refine()==0:break
 ids=np.asarray(sorted(bary),np.int32);bb=np.asarray([bary[int(i)] for i in ids],np.float64);original=(old*[1,-1,1])[raw['faces'][parent[ids]]];reconstructed=np.einsum('ijk,ikl->ijl',bb,original);error=float(np.max(np.abs(reconstructed-v[faces[ids]])));assert error<1e-8,error
 w=weight(v);assert np.max(v[faces[np.any(w[faces]>0,axis=1)],2])<=-.799999
 np.savez_compressed(H/'refinement.npz',before=v,faces=faces,parent=parent,refined_faces=ids,barycentric=bb,weights=w)
 record=dict(result='ARCH_RELIEF_COPLANAR_REFINEMENT',original_triangles=original_count,triangles=len(faces),vertices=len(v),new_vertices=len(v)-len(old),refined_faces=len(ids),free_vertices=int(np.count_nonzero(w)),maximum_barycentric_error_m=error,history=history,source_changed=False)
 (H/'refinement.json').write_text(json.dumps(record,indent=2)+'\\n');print(json.dumps(record));return record
if __name__=='__main__':run()
'''
(H/'proposal.py').write_text(head+refine+tail,encoding='utf-8')
constraint=(B/'constrain-proposal.py').read_text().replace('broad slope','bounded layered relief').replace("'rejected-refinement.npz'","'refinement.npz'").replace("target=np.sign(v[:,0])*8*w","cfg=json.loads((H/'relief-config.json').read_text());target=np.sign(v[:,0])*cfg['amplitude_m']*w").replace('4.50001','1.50001').replace('4.5','1.5').replace('PASSAGE_SLOPE','ARCH_RELIEF').replace('across full submerged passage supports','on attributed inner submerged supports')
(H/'constrain-proposal.py').write_text(constraint,encoding='utf-8')
print('Conforming refinement and bounded orientation/gradient solver prepared.')
