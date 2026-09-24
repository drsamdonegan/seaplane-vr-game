"""Bounded local height fairing, evaluated inside the inspected Blender scene."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];new=v.copy();xy=v[:,:2]*[1,-1]
 cfg=dict(centre_m=[35,218],radii_m=[9,7],kernel_radius_m=3.2,passes=3,strength=.9,min_depth_m=.5,max_depth_m=2.7,protected_route_half_width_m=19,turn_centre_m=[0,181],turn_radii_m=[34,31])
 # Protect every vertex of non-sediment faces, and entire faces that intersect
 # the route/turn bounding rectangle. The candidate is well outside this area.
 beach=np.isin(mat,[1,3]);fixed=np.zeros(len(v),bool);fixed[np.unique(f[~beach])]=True
 routeface=np.any((np.abs(xy[f,0])<=19)|((np.abs(xy[f,0])<=34)&(xy[f,1]>=150)&(xy[f,1]<=212)),axis=1)
 fixed[np.unique(f[routeface])]=True
 radial=np.sqrt(np.sum(((xy-cfg['centre_m'])/cfg['radii_m'])**2,axis=1));w=np.clip((1-radial)/.45,0,1);w=w*w*(3-2*w)
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 w*=smooth((-v[:,2]-.5)/.35)*smooth((v[:,2]+2.7)/.6);w[fixed]=0
 ids=np.flatnonzero(w>1e-5);pool=np.flatnonzero((radial<1.65)&~fixed&(v[:,2]<-.15)&(v[:,2]>-3.8))
 kernels=[]
 for i in ids:
  delta=xy[pool]-xy[i];r=np.linalg.norm(delta,axis=1);take=r<cfg['kernel_radius_m'];p=pool[take];a=np.column_stack([np.ones(len(p)),delta[take]]);weight=(1-(r[take]/cfg['kernel_radius_m'])**2)**2
  assert len(p)>=6
  # Local linear regression preserves a sloping plane on irregular triangulation.
  coeff=np.linalg.solve(a.T@(weight[:,None]*a),a.T*weight)[0];kernels.append((p,coeff))
 for _ in range(cfg['passes']):
  prior=new[:,2].copy()
  for i,(p,c) in zip(ids,kernels):new[i,2]=prior[i]+cfg['strength']*w[i]*(c@prior[p]-prior[i])
 changed=np.flatnonzero(new[:,2]!=v[:,2]);affected=np.any(np.isin(f,changed),axis=1)
 assert np.array_equal(new[fixed],v[fixed]) and np.array_equal(new[:,:2],v[:,:2]) and np.all(beach[affected])
 assert np.max(np.abs(new[:,2]-v[:,2]))<.4
 # Actual changed triangles remain below water and outside the aircraft corridors.
 assert np.all(v[f[affected],2]<0) and np.all(new[f[affected],2]<0)
 assert np.all(xy[f[affected],0]>19)
 eq=(xy[f[affected],0]/34)**2+((xy[f[affected],1]-181)/31)**2;assert np.min(eq)>1
 np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=np.flatnonzero(affected))
 local=(np.min(xy[f,0],axis=1)>22)&(np.max(xy[f,0],axis=1)<46)&(np.min(xy[f,1],axis=1)>207)&(np.max(xy[f,1],axis=1)<229)&beach
 fi=np.flatnonzero(local);vertices=np.unique(f[fi]);remap=np.full(len(v),-1,np.int32);remap[vertices]=np.arange(len(vertices));ff=remap[f[fi]]
 trees=[BVHTree.FromPolygons(p[vertices].tolist(),ff.tolist(),all_triangles=True) for p in (v,new)]
 profiles=[]
 for x in [28,30,32,34,35,36,38,40]:
  samples=[]
  for y in np.arange(210,225.01,.2):
   heights=[]
   for tree in trees:
    co,n,i,dist=tree.ray_cast(Vector((x,-float(y),.01)),Vector((0,0,-1)),5);heights.append(float(co.z) if co else None)
   samples.append(dict(y=float(y),before=heights[0],after=heights[1]))
  profiles.append(dict(x=x,samples=samples))
 (H/'proposal-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
 delta=new[changed,2]-v[changed,2]
 report=dict(result='SHELF_FAIRING_PROPOSAL_ONLY',pid=os.getpid(),config=cfg,changed_vertices=len(changed),affected_faces=int(affected.sum()),delta_range_m=[float(delta.min()),float(delta.max())],changed_bounds_m=[(new[changed]*[1,-1,1]).min(0).tolist(),(new[changed]*[1,-1,1]).max(0).tolist()],protected_vertices=int(fixed.sum()),all_other_positions_exact=True,topology_and_xy_exact=True,only_submerged_sand_seabed_faces=True,minimum_changed_face_turn_ellipse_equation=float(eq.min()),route_faces_exact=True,source_unmodified=not bpy.data.is_dirty,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest())
 (H/'proposal-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
