"""Read-only geometry plan for the exposed band above the home coast."""
from pathlib import Path
import bpy,numpy as np,json,os,math
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001')
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 assert os.getpid()==json.loads((H/'blender-owner.json').read_text(encoding='utf-8-sig'))['pid'];assert not bpy.data.is_dirty
 d=np.load(H/'HomeRimJoin_Plateau_02-inspected.npz');v=d['vertices'];f=d['triangles'];n=d['face_normals'];pairs=np.array(json.loads((P/'seam-pairs.json').read_text()));boundary=pairs[:,0].astype(int);tree=KDTree(len(boundary))
 for k,i in enumerate(boundary):tree.insert(v[i],k)
 tree.balance();dist=np.array([tree.find(p)[2] for p in v]);mid=v[f].mean(1);radial=mid[:,:2]-[0,195.25];radial/=np.linalg.norm(radial,axis=1)[:,None];out=(n[:,:2]*radial).sum(1)
 selected=(dist[f].min(1)<22)&(n[:,2]<.90)&(out>-.25);protected=np.unique(f[~selected]);movable=np.setdiff1d(np.unique(f[selected]),protected)
 bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);a=np.arctan2(v[boundary,1]-195.25,v[boundary,0]);angles=np.linspace(a.min(),a.max(),801);fits=[]
 for angle in angles:
  axis=Vector((math.cos(angle),math.sin(angle),0));hits=[]
  for z in np.arange(21.,63.,.5):
   p,normal,face,distance=bvh.ray_cast(Vector((600*axis.x,195.25+600*axis.y,z)),-axis,600)
   if p is not None and normal.z<.90 and dist[f[face]].min()<22:hits.append((z,600-distance))
  if len(hits)>=5:
   z,r=np.array(hits).T;coef=np.polyfit(z,r,1);fits.append([*coef,min(z),max(z),len(hits)])
  else:fits.append([float('nan')]*5)
 fits=np.array(fits);valid=np.isfinite(fits[:,0]);assert valid.sum()>600,int(valid.sum())
 for j in range(4):fits[:,j]=np.interp(angles,angles[valid],fits[valid,j])
 np.savez_compressed(H/'upper-band-plan02.npz',vertices=v,triangles=f,selected_faces=selected,protected_vertices=protected,boundary_vertices=boundary,distances=dist,angles=angles,fits=fits)
 result=dict(result='UPPER_BAND_GEOMETRY_PLAN',selected_faces=int(selected.sum()),total_faces=len(f),movable_original_vertices=len(movable),protected_boundary_vertices=len(boundary),angle_profiles=int(valid.sum()),selected_area_m2=float((np.linalg.norm(np.cross(v[f[selected,1]]-v[f[selected,0]],v[f[selected,2]]-v[f[selected,0]]),axis=1)*.5).sum()),source_dirty=bpy.data.is_dirty)
 (H/'upper-band-plan02.json').write_text(json.dumps(result,indent=2));return result
