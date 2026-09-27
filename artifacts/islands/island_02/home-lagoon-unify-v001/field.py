"""Blender MCP: one continuous front-surface deformation for all matching walls."""
from pathlib import Path
import bpy,numpy as np,json,math,runpy,importlib.util,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=Path(__file__).parent;R=H.parents[3];C=json.loads((H/'config.json').read_text())
D=runpy.run_path(str(H.with_name('home-lagoon-geology-v001')/'author.py'));smooth=D['ramp'];blur=D['blur'];sample=D['sample']
def angle(v):return (np.arctan2(v[:,1]-52.5,v[:,0])+math.radians(80))%(2*math.pi)-math.radians(80)
def kd(points):
 t=KDTree(len(points))
 for i,p in enumerate(points):t.insert(Vector(p),i)
 t.balance();return t
def main():
 assert os.getpid()==23128 and not bpy.data.is_dirty and not bpy.data.filepath
 started=time.monotonic();keys=C['keys'][:-1];sources={k:np.load(H/(k+'-source.npz')) for k in keys};points={k:d['vertices'][np.unique(d['boundary'])] for k,d in sources.items()};trees={k:kd(v) for k,v in points.items()};seams=[];outside=[]
 for key,vs in points.items():
  for p in vs:
   shared=any(tree.find(Vector(p))[2]<.025 for k,tree in trees.items() if k!=key)
   (seams if shared else outside).append(p)
 assert len(seams)>100
 seamtree=kd(seams);outertree=kd(outside)
 vv=[];ff=[];offset=0
 for d in sources.values():vv.append(d['vertices']);ff.append(d['triangles']+offset);offset+=len(d['vertices'])
 v=np.concatenate(vv);f=np.concatenate(ff);tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 angles=np.radians(np.arange(*C['angle_range_degrees'],C['angle_step_degrees']));heights=np.arange(2.5,50.1,C['height_step_m']);raw=np.full((len(angles),len(heights)),np.nan)
 for i,a in enumerate(angles):
  direction=Vector((math.cos(a),math.sin(a),0))
  for j,z in enumerate(heights):
   p,normal,face,dist=tree.ray_cast(Vector((0,52.5,float(z))),direction,240)
   if p is not None:raw[i,j]=dist
 filled=raw.copy();validcols=np.any(np.isfinite(raw),axis=1);assert validcols.any()
 for i in np.flatnonzero(validcols):
  ok=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[ok],raw[i,ok])
 for j in range(len(heights)):filled[:,j]=np.interp(angles,angles[validcols],filled[validcols,j])
 base=blur(blur(filled,C['smooth_vertical_m']/C['height_step_m'],1),C['smooth_horizontal_m']/(math.radians(C['angle_step_degrees'])*110),0)
 a,z=np.meshgrid(angles,heights,indexing='ij');p=np.stack([filled*np.cos(a),52.5+filled*np.sin(a),z],-1);ds=np.array([seamtree.find(Vector(p))[2] for p in p.reshape(-1,3)]).reshape(filled.shape);do=np.array([outertree.find(Vector(p))[2] for p in p.reshape(-1,3)]).reshape(filled.shape)
 weight=np.maximum(1-smooth((ds-C['seam_full_width_m'])/C['seam_fade_width_m']),smooth((z-C['upper_start_m'])/C['upper_fade_m']))
 weight*=smooth(do/C['external_boundary_fade_m'])*smooth((z-C['lower_fixed_m'])/C['lower_fade_m'])*np.isfinite(raw)
 config=json.loads((H.with_name('cliff-topology-v011')/'config.json').read_text())['scan'];spec=importlib.util.spec_from_file_location('_shared_scan207',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':config});tex=scan.FIELD
 mid=base[:,np.argmin(abs(heights-24))];xy=mid[:,None]*np.c_[np.cos(angles),np.sin(angles)];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))];s=np.broadcast_to(arc[:,None],a.shape);su=s+.45*np.sin(s*.05)+.18*np.sin(z*.12);sz=z+.24*np.sin(s*.047+.8)
 tx=(su/C['scan_scale_m']%1)*tex.shape[1];tz=(sz/C['scan_scale_m']%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
 detail=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*C['scan_relief_m']
 delta=np.clip(base-detail-filled,-C['maximum_radial_delta_m'],C['maximum_radial_delta_m'])*weight
 np.savez_compressed(H/'shared-field.npz',angles=angles,heights=heights,surface=filled,delta=delta,weight=weight,seams=np.array(seams),outside=np.array(outside),raw=raw,base=base)
 report=dict(result='SHARED_LAGOON_FIELD_READY',shared_boundary_points=len(seams),external_boundary_points=len(outside),sample_count=raw.size,maximum_delta_m=float(abs(delta).max()),mean_weight=float(weight.mean()),elapsed=time.monotonic()-started)
 (H/'field.json').write_text(json.dumps(report,indent=2));return report

def load():return np.load(H/'shared-field.npz')
def displacement(v,d):
 a=angle(v);z=v[:,2];surface=sample(d['surface'],d['angles'],d['heights'],a,z);delta=sample(d['delta'],d['angles'],d['heights'],a,z)
 r=np.hypot(v[:,0],v[:,1]-52.5);weight=1-smooth(abs(r-surface)/C['radial_fade_m'])
 weight*=smooth((z-C['lower_fixed_m'])/C['lower_fade_m']);weight[(a<d['angles'][0])|(a>d['angles'][-1])|(z>d['heights'][-1])]=0
 for pocket in C.get('stability_pockets',[]):weight*=1-pocket['reduction']*(1-smooth(np.linalg.norm(v-np.array(pocket['center_m']),axis=1)/pocket['radius_m']))
 return delta*weight
