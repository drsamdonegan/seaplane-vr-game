"""Numerical shoreline proposal inside inspected Blender; no scene mutation."""
from pathlib import Path
import bpy,numpy as np,json,os,hashlib
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];xy=v[:,:2]*[1,-1];new=v.copy()
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 cfg=dict(near_water_slope_ratio=.28,deep_fixed_m=2.5,dry_fixed_m=.9,central_jetty_half_width_m=8,full_lateral_weight_m=14,protected_turn_north_m=213,region_y_m=[210,216,238,244],region_x_m=[35,45],rock_distance_fade_m=[1,3],thin_triangle_anchors=[943212])
 beach=np.isin(mat,[1,3]);fixed=np.zeros(len(v),bool);fixed[np.unique(f[~beach])]=True
 # The measured near-collinear triangle 943212 amplifies unequal corner offsets.
 # Preserve it and fade the height field smoothly from these anchors, using the
 # same distance kernel as rock/route boundaries. See proposal-guard-diagnostic.
 fixed[np.unique(f[cfg['thin_triangle_anchors']])]=True
 # Conservative triangle bounds protect the complete central jetty/berth strip
 # and the full turning area. No edge of a changed triangle can cross these boxes.
 tx=xy[f,0];ty=xy[f,1]
 central=(tx.min(1)<=8)&(tx.max(1)>=-8)
 turn=(tx.min(1)<=34)&(tx.max(1)>=-34)&(ty.min(1)<=213)
 fixed[np.unique(f[central|turn])]=True
 weight=smooth((abs(xy[:,0])-8)/6)*(1-smooth((abs(xy[:,0])-35)/10))*smooth((xy[:,1]-210)/6)*(1-smooth((xy[:,1]-238)/6))
 weight[fixed]=0;weight[(v[:,2]<=-2.5)|(v[:,2]>=.9)]=0
 possible=np.flatnonzero(weight>0);boundary=np.flatnonzero(fixed&(abs(xy[:,0])<55)&(xy[:,1]>200)&(xy[:,1]<252)&(v[:,2]>-7)&(v[:,2]<5))
 kd=kdtree.KDTree(len(boundary))
 for k,i in enumerate(boundary):kd.insert(Vector(v[i]),k)
 kd.balance()
 for i in possible:
  co,j,dist=kd.find(Vector(v[i]));weight[i]*=float(smooth((dist-1)/2))
 scale=.28+.72*smooth(np.where(v[:,2]<0,-v[:,2]/2.5,v[:,2]/.9))
 new[:,2]=v[:,2]+weight*(v[:,2]*scale-v[:,2])
 changed=np.flatnonzero(new[:,2]!=v[:,2]);affected=np.any(np.isin(f,changed),axis=1);fi=np.flatnonzero(affected);delta=new[changed,2]-v[changed,2]
 assert len(changed)>100 and np.max(abs(delta))<.8
 assert np.array_equal(new[fixed],v[fixed]) and np.array_equal(new[:,:2],v[:,:2]) and np.all(beach[affected])
 assert not np.any((central|turn)&affected)
 a=v[f[affected]].astype(float);b=new[f[affected]].astype(float);na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);bad=np.flatnonzero(np.sum(na*nb,axis=1)<=0)
 if len(bad):
  report=dict(result='PROPOSAL_GEOMETRY_GUARD_REFUSED',bad_faces=len(bad),old_degenerate_faces=int(np.sum(np.linalg.norm(na[bad],axis=1)<1e-12)),samples=[dict(face=int(fi[i]),before=a[i].tolist(),after=b[i].tolist(),old_normal=na[i].tolist(),new_normal=nb[i].tolist()) for i in bad[:12]],source_unmodified=not bpy.data.is_dirty)
  (H/'proposal-guard-diagnostic.json').write_text(json.dumps(report,indent=2)+'\n');return report
 # Direct surface rays use only nearby sediment faces, not props or roof backfaces.
 local=beach&(tx.min(1)>-49)&(tx.max(1)<49)&(ty.min(1)>207)&(ty.max(1)<247)
 ids=np.flatnonzero(local);verts=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[verts]=np.arange(len(verts));ff=remap[f[ids]]
 trees=[BVHTree.FromPolygons(p[verts].tolist(),ff.tolist(),all_triangles=True) for p in (v,new)]
 profiles=[];drymax=0;wetmax=0
 for x in [-30,-25,-20,-15,-10,0,10,15,20,25,30]:
  samples=[]
  for y in np.arange(212,241.001,.1):
   pair=[]
   for tree in trees:
    co,n,i,dist=tree.ray_cast(Vector((x,-float(y),4)),Vector((0,0,-1)),10);pair.append(float(co.z) if co else None)
   if None not in pair:
    if pair[0]>=.9:drymax=max(drymax,abs(pair[1]-pair[0]))
    if pair[0]<=-2.5:wetmax=max(wetmax,abs(pair[1]-pair[0]))
   samples.append(dict(y=float(y),before=pair[0],after=pair[1]))
  profiles.append(dict(x=x,samples=samples))
 np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=fi)
 (H/'proposal-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
 report=dict(result='SHORELINE_FORM_PROPOSAL_ONLY',pid=os.getpid(),config=cfg,changed_vertices=len(changed),affected_faces=len(fi),delta_range_m=[float(delta.min()),float(delta.max())],changed_bounds_m=[(new[changed]*[1,-1,1]).min(0).tolist(),(new[changed]*[1,-1,1]).max(0).tolist()],only_sand_and_seabed=True,xy_topology_fixed_vertices_exact=True,all_central_jetty_and_turning_faces_exact=True,maximum_ray_delta_above_fixed_dry_threshold_m=drymax,maximum_ray_delta_below_fixed_deep_threshold_m=wetmax,source_unmodified=not bpy.data.is_dirty,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
 (H/'proposal-review.json').write_text(json.dumps(report,indent=2)+'\n');return report
