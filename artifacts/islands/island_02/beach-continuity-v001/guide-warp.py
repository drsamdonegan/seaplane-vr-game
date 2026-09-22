"""A continuous plan-view deformation, preserving heights and surface connectivity."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];p=v[f].astype(float);xy=v[:,:2]*[1,-1];tx=xy[f,0];ty=xy[f,1]
 n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);top=np.isin(mat,[1,3])&(n[:,2]>0)
 local=top&(tx.max(1)>-45)&(tx.min(1)<45)&(ty.max(1)>205)&(ty.min(1)<245);ids=np.flatnonzero(local);vi=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[vi]=np.arange(len(vi));ff=remap[f[ids]]
 tree=BVHTree.FromPolygons(v[vi].tolist(),ff.tolist(),all_triangles=True)
 def sample(x,y):
  co,normal,face,dist=tree.ray_cast(Vector((float(x),-float(y),8)),Vector((0,0,-1)),30)
  return float(co.z) if co else None
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 xs=np.arange(-40,40.001,.25);anchors=[]
 for x in xs:
  rows=[(float(y),sample(x,y)) for y in np.arange(206,242.001,.1)]
  contours=[]
  for z in (0,.8):
   pairs=[(a,b) for a,b in zip(rows,rows[1:]) if a[1] is not None and b[1] is not None and a[1]<=z<=b[1]]
   if pairs:
    a,b=pairs[-1];contours.append(a[0]+(z-a[1])/(b[1]-a[1])*(b[0]-a[0]))
   else:contours.append(float("nan"))
  shore,dry=contours;peak=shore-3.5;amplitude=min(4.,max(0.,(peak-213)*.45))
  anchors.append([float(x),shore,dry,peak,amplitude])
 a=np.array(anchors)
 for col in (1,2):
  valid=np.isfinite(a[:,col]);a[:,col]=np.interp(xs,xs[valid],a[valid,col])
 a[:,3]=a[:,1]-3.5;a[:,4]=np.minimum(4.,np.maximum(0.,(a[:,3]-213)*.45));anchors=a.tolist()
 end=np.interp(xy[:,0],xs,a[:,2]);peak=np.interp(xy[:,0],xs,a[:,3]);amp=np.interp(xy[:,0],xs,a[:,4]);y=xy[:,1]
 shift=amp*np.where(y<peak,smooth((y-213)/np.maximum(peak-213,.001)),1-smooth((y-peak)/np.maximum(end-peak,.001)))
 shift[(y<=213)|(y>=end)]=0
 weight=smooth((abs(xy[:,0])-8)/10)*(1-smooth((abs(xy[:,0])-28)/10))
 central=(tx.min(1)<=8)&(tx.max(1)>=-8);turn=(tx.min(1)<=34)&(tx.max(1)>=-34)&(ty.min(1)<=213)
 fixed=np.zeros(len(v),bool);fixed[np.unique(f[~top|central|turn])]=True
 # Fade against the actual outer rock boundary, not isolated old height-profile faces.
 boundary=np.flatnonzero(fixed&(abs(xy[:,0])<45)&(y>205)&(y<245)&(v[:,2]>-9)&(v[:,2]<4))
 kd=kdtree.KDTree(len(boundary))
 for j,i in enumerate(boundary):kd.insert(Vector(v[i]),j)
 kd.balance();weight[fixed]=0
 for i in np.flatnonzero((weight>0)&(shift>0)):weight[i]*=float(smooth((kd.find(Vector(v[i]))[2]-.5)/2.5))
 new=v.copy();new[:,1]=v[:,1]+shift*weight
 changed=np.flatnonzero(new[:,1]!=v[:,1]);affected=np.any(np.isin(f,changed),axis=1);fi=np.flatnonzero(affected)
 assert len(changed)>100 and np.array_equal(new[:,[0,2]],v[:,[0,2]]) and np.array_equal(new[fixed],v[fixed])
 assert np.all(top[affected]) and not np.any((central|turn)&affected)
 before=p[affected];after=new[f[affected]].astype(float);na=np.cross(before[:,1]-before[:,0],before[:,2]-before[:,0]);nb=np.cross(after[:,1]-after[:,0],after[:,2]-after[:,0]);ratio=nb[:,2]/na[:,2]
 np.savez_compressed(H/'raw-warp.npz',vertices=new,changed_vertices=changed,affected_faces=fi,fixed_vertices=np.flatnonzero(fixed),plan_area_ratio=ratio)
 (H/'warp-anchors.json').write_text(json.dumps(anchors,indent=2)+'\n')
 r=dict(result='CONTINUOUS_WARP_GUIDE_ONLY',changed_vertices=len(changed),affected_faces=len(fi),minimum_unconstrained_plan_area_ratio=float(ratio.min()),maximum_unconstrained_displacement_m=float((new[:,1]-v[:,1]).max()),source_unmodified=not bpy.data.is_dirty,note='Unconstrained guide, not an authorable proposal. Smooth area-constrained solve required.')
 (H/'guide-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
