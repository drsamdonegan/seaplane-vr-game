"""Raise the submerged sediment apron without retreating the current shoreline."""
from pathlib import Path
import bpy, numpy as np, json, os, hashlib
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];xy=v[:,:2]*[1,-1]
 beach=np.isin(mat,[1,3]);tx=xy[f,0];ty=xy[f,1];fp=v[f].astype(float)
 normals=np.cross(fp[:,1]-fp[:,0],fp[:,2]-fp[:,0])
 cfg=dict(near_surface_fixed_above_m=-.15,deep_fixed_below_m=-6.35,maximum_raise_m=3.2,apron_grade=.12,central_fixed_half_width_m=8,full_weight_half_width_m=18,outer_full_weight_m=25,outer_fixed_m=35,protected_turn_y_m=213,rock_distance_fade_m=[1,3])
 central=(tx.min(1)<=8)&(tx.max(1)>=-8)
 turn=(tx.min(1)<=34)&(tx.max(1)>=-34)&(ty.min(1)<=213)
 upper=fp[:,:,2].max(1)>=-.15
 rock_fixed=np.zeros(len(v),bool);rock_fixed[np.unique(f[~beach|(normals[:,2]<=0)|central|turn])]=True
 fixed=rock_fixed.copy();fixed[np.unique(f[upper])]=True
 fixed[f[[943212,704578,707787,943129,945963,708001]]]=True
 rock_fixed[f[[943212,704578,707787,943129,945963,708001]]]=True
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 weight=smooth((abs(xy[:,0])-8)/10)*(1-smooth((abs(xy[:,0])-25)/10))*smooth((xy[:,1]-213)/3)*(1-smooth((xy[:,1]-239)/4))
 weight[fixed]=0
 boundary=np.flatnonzero(rock_fixed&(abs(xy[:,0])<45)&(xy[:,1]>205)&(xy[:,1]<248)&(v[:,2]>-10)&(v[:,2]<8))
 kd=kdtree.KDTree(len(boundary))
 for k,i in enumerate(boundary):kd.insert(Vector(v[i]),k)
 kd.balance()
 for i in np.flatnonzero(weight>0):weight[i]*=float(smooth((kd.find(Vector(v[i]))[2]-1)/2))
 # Target a shallow 12% apron measured outward from the existing -15cm contour.
 local=beach&(tx.min(1)>-49)&(tx.max(1)<49)&(ty.min(1)>205)&(ty.max(1)<248)
 ids=np.flatnonzero(local);vi=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[vi]=np.arange(len(vi));ff=remap[f[ids]]
 tree=BVHTree.FromPolygons(v[vi].tolist(),ff.tolist(),all_triangles=True)
 xs=np.arange(-35,35.001,.25);anchors=[];anchor_z=[]
 for x in xs:
  samples=[];fixed_shore=[]
  for y in np.arange(213,241.001,.1):
   co,n,i,dist=tree.ray_cast(Vector((float(x),-float(y),7.5)),Vector((0,0,-1)),20)
   samples.append((float(y),float(co.z) if co else None))
   if co and upper[ids[i]] and co.z<.1:fixed_shore.append((float(y),float(co.z)))
  pairs=[(a,b) for a,b in zip(samples,samples[1:]) if a[1] is not None and b[1] is not None and a[1]<=-.15<=b[1]]
  if pairs:
   a,b=pairs[-1];end=a[0]+(-.15-a[1])/(b[1]-a[1])*(b[0]-a[0]);shore=[q for q in fixed_shore if q[0]<=end]
   ay,az=min(shore,key=lambda q:q[1]-.12*q[0]) if shore else (end,-.15);anchors.append(ay);anchor_z.append(az)
  else:anchors.append(213);anchor_z.append(-.15)
 end=np.interp(xy[:,0],xs,anchors)
 target=np.interp(xy[:,0],xs,anchor_z)-.12*np.maximum(0,end-xy[:,1]);depth=-v[:,2]
 delta=np.clip(target-v[:,2],0,3.2)*smooth((depth-.15)/.65)*(1-smooth((depth-3.3)/3.05))
 new=v.copy();new[:,2]=v[:,2]+weight*delta
 changed=np.flatnonzero(new[:,2]!=v[:,2]);affected=np.any(np.isin(f,changed),axis=1);fi=np.flatnonzero(affected)
 assert len(changed)>100 and np.array_equal(new[fixed],v[fixed]) and np.array_equal(new[:,:2],v[:,:2])
 assert np.all(new[changed,2]>=v[changed,2]) and np.all(new[changed,2]<-.15)
 assert np.all(beach[affected]) and not np.any((central|turn|upper)&affected)
 a=fp[affected];b=new[f[affected]].astype(float);na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);bad=np.flatnonzero(np.sum(na*nb,axis=1)<=0)
 assert not len(bad),('Inverted faces',fi[bad].tolist())
 np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=fi)
 local=beach&(tx.min(1)>-49)&(tx.max(1)<49)&(ty.min(1)>205)&(ty.max(1)<248)
 ids=np.flatnonzero(local);vi=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[vi]=np.arange(len(vi));ff=remap[f[ids]]
 trees=[BVHTree.FromPolygons(q[vi].tolist(),ff.tolist(),all_triangles=True) for q in [v,new]]
 profiles=[];contours=[]
 for x in (-30,-25,-20,-15,-10,0,10,15,20,25,30):
  samples=[]
  for y in np.arange(213,241.001,.1):
   pair=[]
   for tr in trees:
    co,n,i,dist=tr.ray_cast(Vector((x,-float(y),7.5)),Vector((0,0,-1)),20)
    pair.append(dict(z=float(co.z),slope_deg=float(np.degrees(np.arccos(np.clip(n.z,-1,1))))) if co else None)
   samples.append(dict(y=float(y),before=pair[0],after=pair[1]))
  profiles.append(dict(x=x,samples=samples))
  for level in (-2,-1,-.5,-.15,0):
   row=dict(x=x,z=level)
   for name in ['before','after']:
    pairs=[(a,b) for a,b in zip(samples,samples[1:]) if a[name] and b[name] and a[name]['z']<=level<=b[name]['z']]
    if pairs:
     a,b=pairs[-1];row[name]=a['y']+(level-a[name]['z'])/(b[name]['z']-a[name]['z'])*(b['y']-a['y'])
    else:row[name]=None
   if row['before'] is not None and row['after'] is not None:row['outward_extension_m']=row['before']-row['after']
   contours.append(row)
 assert all(abs(r['outward_extension_m'])<1e-5 for r in contours if r['z']>=-.15 and 'outward_extension_m' in r)
 assert all(r['outward_extension_m']>=-1e-5 for r in contours if 'outward_extension_m' in r)
 (H/'apron-anchors.json').write_text(json.dumps([dict(x=float(x),y=y,z=z) for x,y,z in zip(xs,anchors,anchor_z)],indent=2)+'\n')
 (H/'proposal-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
 (H/'shelf-contours.json').write_text(json.dumps(contours,indent=2)+'\n')
 actual_delta=new[changed,2]-v[changed,2]
 r=dict(result='SHALLOW_APRON_PROPOSAL',pid=os.getpid(),config=cfg,changed_vertices=len(changed),affected_faces=len(fi),delta_range_m=[float(actual_delta.min()),float(actual_delta.max())],dry_beach_waterline_jetty_turn_rock_faces_exact=True,no_inversions=True,source_unmodified=not bpy.data.is_dirty,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
 (H/'proposal-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
