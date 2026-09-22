"""Reconstruct a broad sediment grade using measured route and berth clearance."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector,kdtree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 basis=json.loads((H/'clearance-design-basis.json').read_text());assert basis['maximum_inflated_turn_y_m']<199
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];p=v[f].astype(float);xy=v[:,:2]*[1,-1];x=xy[:,0];y=xy[:,1];tx=xy[f,0];ty=xy[f,1]
 n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);top=np.isin(mat,[1,3])&(n[:,2]>0)
 route=ty.min(1)<=199
 root=(tx.min(1)<=3)&(tx.max(1)>=-3)&(ty.max(1)>=234)
 fixed=np.zeros(len(v),bool);fixed[np.unique(f[~top|route|root])]=True
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 anchors=np.array(json.loads((H/'warp-anchors.json').read_text()),float);xs=anchors[:,0];shore=anchors[:,1]
 # A one-metre alongshore smoothing radius removes contour sampling wrinkles.
 offset=np.arange(-12,13);kernel=np.exp(-.5*(offset/4)**2);kernel/=kernel.sum();shore=np.convolve(np.pad(shore,(12,12),mode='edge'),kernel,mode='valid')
 distance=np.maximum(0,np.interp(x,xs,shore)-y)
 target=-.19*distance;target=np.minimum(target,-.02)
 channel_ceiling=-2+3*smooth((abs(x)-8)/8)+3*smooth((y-230)/3)
 target=np.minimum(target,channel_ceiling)
 weight=smooth((y-199)/9)*(1-smooth((abs(x)-28)/12))*smooth(-v[:,2]/.5)
 boundary=np.flatnonzero(fixed&(abs(x)<46)&(y>191)&(y<247)&(v[:,2]>-10)&(v[:,2]<4))
 kd=kdtree.KDTree(len(boundary))
 for j,i in enumerate(boundary):kd.insert(Vector(v[i]),j)
 kd.balance();weight[fixed]=0
 for i in np.flatnonzero((weight>0)&(target>v[:,2])):weight[i]*=float(smooth((kd.find(Vector(v[i]))[2]-.5)/3.5))
 new=v.copy();new[:,2]=v[:,2]+weight*np.maximum(0,target-v[:,2])
 changed=np.flatnonzero(new[:,2]!=v[:,2]);affected=np.any(np.isin(f,changed),axis=1);fi=np.flatnonzero(affected)
 assert len(changed)>1000 and np.array_equal(new[:,:2],v[:,:2]) and np.array_equal(new[fixed],v[fixed])
 assert np.all(top[affected]) and not np.any((route|root)&affected)
 assert np.array_equal(new[v[:,2]>=0],v[v[:,2]>=0])
 channel=(abs(x)<=8)&(y<=230)&(v[:,2]<=-2)
 assert np.all(new[channel,2]<=-2+1e-6)
 # Plan orientation is the relevant no-fold check for this connected height surface.
 q=new[f[affected]].astype(float);after_normals=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);assert np.all(after_normals[:,2]>0)
 np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=fi)
 (H/'surface-anchors.json').write_text(json.dumps(dict(x=xs.tolist(),shoreline_y=shore.tolist()),indent=2)+'\n')
 r=dict(result='CLEARANCE_BASED_CONTINUOUS_SURFACE_PROPOSAL',pid=os.getpid(),changed_vertices=len(changed),affected_faces=len(fi),maximum_raise_m=float((new[:,2]-v[:,2]).max()),topology_xy_and_dry_vertices_exact=True,all_route_faces_through_y199_exact=True,all_shore_root_faces_exact=True,channel_ceiling_m=-2,channel_half_width_m=8,channel_to_y_m=230,channel_vertices_checked=int(channel.sum()),no_plan_folds=True,grade=.19,transition_start_y_m=199,transition_full_y_m=208,source_unmodified=not bpy.data.is_dirty,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
 (H/'proposal-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
