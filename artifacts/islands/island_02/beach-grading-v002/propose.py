"""Broaden the sediment bank using source-sampled monotone cubic profiles."""
from pathlib import Path
import bpy,numpy as np,json,os,hashlib
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];xy=v[:,:2]*[1,-1];beach=np.isin(mat,[1,3]);tx=xy[f,0];ty=xy[f,1]
 local=beach&(tx.min(1)>-49)&(tx.max(1)<49)&(ty.min(1)>205)&(ty.max(1)<248);ids=np.flatnonzero(local);vi=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[vi]=np.arange(len(vi));ff=remap[f[ids]]
 tree=BVHTree.FromPolygons(v[vi].tolist(),ff.tolist(),all_triangles=True)
 def z(x,y):
  co,n,i,dist=tree.ray_cast(Vector((float(x),-float(y),7.5)),Vector((0,0,-1)),20);return float(co.z) if co else None
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 cfg=dict(deep_boundary_y_m=213,upper_contour_z_m=.9,deep_tangent=.08,dry_tangent=.17,central_preserve_half_width_m=3,full_weight_half_width_m=16,outer_full_weight_m=25,outer_fixed_m=35,rock_distance_fade_m=[1,3],strength=.88)
 # Actual jetty AABBs are narrower than3m: retain their entire longitudinal corridor,
 # including dynamic margin; whole triangle bounds prevent interpolation leaking in.
 footprint=json.loads((H/'jetty-footprint.json').read_text())['bounds'];assert max(max(abs(a) for a in row['local_aabb_m'][i][:1]) for row in footprint for i in (0,1))<2
 fp=v[f].astype(float);fn=np.cross(fp[:,1]-fp[:,0],fp[:,2]-fp[:,0]);buried=fn[:,2]<=0
 fixed=np.zeros(len(v),bool);fixed[np.unique(f[~beach|buried])]=True;central=(tx.min(1)<=3)&(tx.max(1)>=-3);turn=(tx.min(1)<=34)&(tx.max(1)>=-34)&(ty.min(1)<=213);fixed[np.unique(f[central|turn])]=True;fixed[f[[943212,704578,707787,943129,945963]]]=True
 # Keep all faces touching upper beach/camp at or above1.2m and all rocky boundaries.
 upper=beach&(v[f,2].max(1)>=1.2);fixed[np.unique(f[upper])]=True
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH' or obj.name.startswith(('SM_Island02_Continuous69','Island02_BeachScatter_','Island02_ReefShelf_')):continue
  p=obj.matrix_world.translation
  if abs(p.x)<35 and -241<p.y<-213 and -1<p.z<2:
   co,n,face,dist=tree.ray_cast(Vector((p.x,p.y,7.5)),Vector((0,0,-1)),20)
   if co:fixed[f[ids[face]]]=True

 xs=np.arange(-35,35.001,.5);curves=[]
 for x in xs:
  bottom=z(x,213);samples=[(float(y),z(x,y)) for y in np.arange(214,241.001,.2)];pairs=[(a,b) for a,b in zip(samples,samples[1:]) if a[1] is not None and b[1] is not None and a[1]<=.9<=b[1]]
  if bottom is None or bottom>=-.9 or not pairs:curves.append([float(x),213,bottom or 0,214,.9,False]);continue
  a,b=pairs[0];end=a[0]+(.9-a[1])/(b[1]-a[1])*(b[0]-a[0]);curves.append([float(x),213,bottom,end,.9,end>216])
 table=np.array(curves,float);end=np.interp(xy[:,0],xs,table[:,3]);bottom=np.interp(xy[:,0],xs,table[:,2]);valid=np.interp(xy[:,0],xs,table[:,5])>.999;length=end-213;t=np.clip((xy[:,1]-213)/length,0,1)
 target=(2*t**3-3*t**2+1)*bottom+(t**3-2*t**2+t)*length*.08+(-2*t**3+3*t**2)*.9+(t**3-t**2)*length*.17
 weight=.88*smooth((abs(xy[:,0])-cfg['central_preserve_half_width_m'])/(cfg['full_weight_half_width_m']-cfg['central_preserve_half_width_m']))*(1-smooth((abs(xy[:,0])-25)/10))*smooth((xy[:,1]-213)/2)*(1-smooth((xy[:,1]-(end-1.5))/1.5))
 weight[fixed|~valid|(xy[:,1]>=end)|(xy[:,1]<=213)]=0
 boundary=np.flatnonzero(fixed&(abs(xy[:,0])<45)&(xy[:,1]>205)&(xy[:,1]<248)&(v[:,2]>-10)&(v[:,2]<8));kd=kdtree.KDTree(len(boundary))
 for k,i in enumerate(boundary):kd.insert(Vector(v[i]),k)
 kd.balance()
 for i in np.flatnonzero(weight>0):weight[i]*=float(smooth((kd.find(Vector(v[i]))[2]-1)/2))
 new=v.copy();new[:,2]=v[:,2]+weight*(target-v[:,2]);changed=np.flatnonzero(new[:,2]!=v[:,2]);affected=np.any(np.isin(f,changed),axis=1);fi=np.flatnonzero(affected)
 assert len(changed)>100 and np.array_equal(new[fixed],v[fixed]) and np.array_equal(new[:,:2],v[:,:2]) and np.all(beach[affected]) and not np.any((central|turn|upper)&affected)
 a=v[f[affected]].astype(float);b=new[f[affected]].astype(float);na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);bad=np.flatnonzero(np.sum(na*nb,axis=1)<=0)
 if len(bad):
  (H/'proposal-refusal.json').write_text(json.dumps(dict(bad_faces=fi[bad].tolist(),source_unmodified=not bpy.data.is_dirty),indent=2)+'\n')
  raise ValueError(('Proposal refused: inverted faces',len(bad),fi[bad[:20]].tolist()))
 np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=fi)
 trees=[tree,BVHTree.FromPolygons(new[vi].tolist(),ff.tolist(),all_triangles=True)];profiles=[]
 for x in (-30,-20,-15,-10,-7,0,7,10,15,20,30):
  samples=[]
  for y in np.arange(213,241.001,.25):
   pair=[]
   for tr in trees:
    co,n,i,dist=tr.ray_cast(Vector((x,-float(y),7.5)),Vector((0,0,-1)),20);pair.append(dict(z=co.z,slope_deg=float(np.degrees(np.arccos(np.clip(n.z,-1,1))))) if co else None)
   samples.append(dict(y=float(y),before=pair[0],after=pair[1]))
  profiles.append(dict(x=x,samples=samples))
 (H/'proposal-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n');delta=new[changed,2]-v[changed,2]
 result=dict(result='BROAD_BANK_PROPOSAL',pid=os.getpid(),config=cfg,profile_endpoints=curves,changed_vertices=len(changed),affected_faces=len(fi),delta_range_m=[float(delta.min()),float(delta.max())],protected_faces_exact=True,no_inversions=True,source_unmodified=not bpy.data.is_dirty,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
 (H/'proposal-review.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k!='profile_endpoints'}
