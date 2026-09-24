from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');p=np.load(H/'proposal.npz');q=json.loads((H/'proposal-review.json').read_text());assert hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest()==q['proposal_sha256']
 v=d['vertices'];f=d['faces'];mat=d['materials'];new=p['vertices'];m=bpy.data.objects['SM_Island02_Continuous69'].data;actual=np.empty(v.size,np.float32);m.vertices.foreach_get('co',actual);assert np.array_equal(actual.reshape(-1,3),v)
 oldtri=v[f];normal=np.cross(oldtri[:,1]-oldtri[:,0],oldtri[:,2]-oldtri[:,0]);xy=v[:,:2]*[1,-1];tx=xy[f,0];ty=xy[f,1]
 mask=np.isin(mat,[1,3])&(normal[:,2]>0)&(tx.max(1)>-45)&(tx.min(1)<45)&(ty.max(1)>204)&(ty.min(1)<247);ids=np.flatnonzero(mask);vi=np.unique(f[ids]);remap=np.full(len(v),-1,np.int32);remap[vi]=np.arange(len(vi));ff=remap[f[ids]]
 trees=[BVHTree.FromPolygons(a[vi].tolist(),ff.tolist(),all_triangles=True) for a in [v,new]]
 profiles=[];contours=[]
 for axis,levels in [('x',[-30,-25,-20,-15,-10,0,10,15,20,25,30]),('y',[214,218,220,222,224,226,230])]:
  for level in levels:
   rows=[]
   for t in np.arange(210 if axis=='x' else -38,240.001 if axis=='x' else 38.001,.1):
    x,y=(level,t) if axis=='x' else (t,level);pair=[]
    for tr in trees:
     co,n,face,dist=tr.ray_cast(Vector((float(x),-float(y),8)),Vector((0,0,-1)),30);pair.append(dict(z=float(co.z),slope=float(np.degrees(np.arccos(np.clip(n.z,-1,1))))) if co else None)
    rows.append(dict(t=float(t),before=pair[0],after=pair[1]))
   profiles.append(dict(axis=axis,level=level,samples=rows))
   if axis=='x':
    for z in [-2,-1,-.5,0,.5]:
     r=dict(x=level,z=z)
     for name in ['before','after']:
      pairs=[(a,b) for a,b in zip(rows,rows[1:]) if a[name] and b[name] and a[name]['z']<=z<=b[name]['z']]
      if pairs:
       a,b=pairs[-1];r[name]=a['t']+(z-a[name]['z'])/(b[name]['z']-a[name]['z'])*(b['t']-a['t'])
      else:r[name]=None
     if r['before'] is not None and r['after'] is not None:r['seaward_shift_m']=r['before']-r['after']
     contours.append(r)
 (H/'proposal-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n');(H/'proposal-contours.json').write_text(json.dumps(contours,indent=2)+'\n')
 # Sample prop roots; geometry support must be established before deciding to author.
 tree_before=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous69'],bpy.context.evaluated_depsgraph_get());tree_after=BVHTree.FromPolygons(new.tolist(),f.tolist(),all_triangles=True);props=[]
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH' or obj.name=='SM_Island02_Continuous69' or obj.name.startswith(('Island02_BeachScatter_','Island02_ReefShelf_')):continue
  pos=obj.matrix_world.translation
  if not(-40<pos.x<40 and -244<pos.y<-210 and -2<pos.z<3):continue
  hits=[]
  for tree in [tree_before,tree_after]:
   co,n,i,dist=tree.ray_cast(Vector((pos.x,pos.y,8)),Vector((0,0,-1)),30);hits.append(float(co.z) if co else None)
  if None not in hits:props.append(dict(name=obj.name,position=list(pos),support_before_m=hits[0],support_after_m=hits[1],support_delta_m=hits[1]-hits[0],root_burial_after_m=hits[1]-pos.z))
 (H/'fixed-prop-support.json').write_text(json.dumps(props,indent=2)+'\n')
 r=dict(result='CONTINUOUS_WARP_SOURCE_ASSESSED',pid=os.getpid(),profiles=len(profiles),fixed_props_checked=len(props),maximum_fixed_prop_support_delta_m=max([abs(x['support_delta_m']) for x in props] or [0]),changed_fixed_prop_support=[x for x in props if abs(x['support_delta_m'])>1e-5],source_unmodified=not bpy.data.is_dirty,whole_goal_accepted=False)
 (H/'assessment.json').write_text(json.dumps(r,indent=2)+'\n');return r
