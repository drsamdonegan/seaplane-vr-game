"""Lower a narrow shore shoulder; preserve topology, berth depth and dry attachments."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy.spatial import cKDTree
H=Path(__file__).parent;P=H.with_name('beach-remesh-v001')
c=json.loads((H/'retreat-config.json').read_text(encoding='utf-8'))
d=dict(np.load(P/'proposal.npz'));p=dict(np.load(P/'patch-proposal.npz'))
old=p['vertices'].copy();v=old.astype(float);x=abs(v[:,0]);y=-v[:,1];z=v[:,2]
def smooth(a,b,q):
 t=np.clip((q-a)/(b-a),0,1);return t*t*(3-2*t)
w=smooth(*c['side_inner_fade_m'],x)*(1-smooth(*c['side_outer_fade_m'],x))*smooth(*c['seaward_fade_m'],y)*(1-smooth(*c['landward_fade_m'],y))
distance=cKDTree(v[p['boundary_vertices'],:2]).query(v[:,:2])[0]
w*=smooth(0,c['patch_boundary_fade_m'],distance)
w[p['boundary_vertices']]=0
target=c['target_grade']*(y-c['target_waterline_y_m'])
delta=np.minimum(np.maximum(z-target,0),c['maximum_lowering_m'])*w
new=old.copy();new[:,2]=(z-delta).astype(np.float32)
ids=p['global_vertex_ids'];original_count=len(d['vertices'])-(len(old)-len(ids));mapping=np.concatenate([ids,np.arange(original_count,len(d['vertices']))])
assert np.array_equal(d['vertices'][mapping],old),'Exact accepted patch mapping'
assert np.array_equal(new[p['boundary_vertices']],old[p['boundary_vertices']])
assert np.all(new[:,2]<=old[:,2]);assert np.array_equal(new[y<=218.5],old[y<=218.5]);assert np.array_equal(new[(x<=5)|(y>=234)],old[(x<=5)|(y>=234)])
vertices=d['vertices'].copy();vertices[mapping]=new;changed=np.flatnonzero(np.any(vertices!=d['vertices'],axis=1));faces=d['faces'];affected=np.flatnonzero(np.isin(faces,changed).any(axis=1))
assert len(changed)>0 and np.isin(d['materials'][affected],[1,3]).all()
tri=new[p['faces']];rect=json.loads((P/'berth-design.json').read_text())['protected_sediment_rectangle_m'];tx=tri[:,:,0];ty=-tri[:,:,1];cross=(tx.min(1)<=rect[1][0])&(tx.max(1)>=rect[0][0])&(ty.min(1)<=rect[1][1])&(ty.max(1)>=rect[0][1]);assert tri[cross,:,2].max()<=-3.001+1e-6
np.savez_compressed(H/'retreat-patch.npz',original_vertices=old,vertices=new,faces=p['faces'],mapping=mapping)
np.savez_compressed(H/'proposal.npz',vertices=vertices,faces=faces,materials=d['materials'],affected_faces=affected,changed_vertices=changed)
r=dict(result='NARROW_SHORE_RETREAT_PROPOSAL',changed_vertices=len(changed),affected_faces=len(affected),maximum_lowering_m=float((old[:,2]-new[:,2]).max()),topology_xy_exact=True,no_raised_vertices=True,berth_rectangle_maximum_z_m=float(tri[cross,:,2].max()),shore_link_centre_strip_exact=True,patch_boundary_exact=True,config=c,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),scope='Offline proposal from verified accepted source arrays. Needs actual source inspection, prop support, neutral and native review; not promoted.',whole_goal_accepted=False)
(H/'proposal-review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(r))
