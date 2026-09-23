"""Version the full terrain through Blender MCP; rebuild only the surveyed wet foot."""
from pathlib import Path
import bpy,numpy as np,json,runpy,gzip,os,math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt,closest_point_on_tri
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr'];sha=S['sha'];write=S['write'];P=S['P'];BASE=S['BASE']

def protected():
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name=='SM_Island02_Continuous69':continue
  key=o.data.as_pointer() if o.data else 0
  if o.type=='MESH' and key not in cache:cache[key]=sig(o.data)
  rows[o.name]=dict(type=o.type,mesh=cache.get(key),matrix=[list(r) for r in o.matrix_world],materials=[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],parent=o.parent.name if o.parent else None)
 return rows

def run(revision='01'):
 assert revision in ('01','02');suffix='' if revision=='01' else revision
 target=H/('DriftwoodCove_ArchJunction'+revision+'.blend')
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE and not target.exists()
 d=np.load(H/('patch-input'+suffix+'.npz'));cut=d['cut'];loop=d['loop'];uvchart=d['uv'];points=d['points'];nb=len(loop)
 obj=bpy.data.objects['SM_Island02_Continuous69'];old=obj.data;v=arr(old.vertices,'co',3);f=arr(old.loops,'vertex_index',dtype=np.int32).reshape(-1,3)
 assert np.array_equal(f,d['faces']) and np.max(abs(v*[1,-1,1]-d['vertices']))<2e-5
 before=protected();assert len(before)==8508;(H/'protected-source.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 constraints=d['constraint_edges'].tolist() if 'constraint_edges' in d else []
 out=delaunay_2d_cdt([Vector(x) for x in uvchart],constraints,[list(range(nb))],1,1e-8,True)
 assert all(len(x)==1 for x in out[3]) and all(len(t)==3 for t in out[2])
 orig=np.array([x[0] for x in out[3]],np.int32);assert set(orig.tolist())==set(range(len(points)))
 remap=np.where(orig<nb,loop[np.minimum(orig,nb-1)],len(v)+orig-nb)
 nf=remap[np.array(out[2],np.int32)][:,[0,2,1]];new=np.vstack([v,points[nb:]*[1,-1,1]]).astype(np.float32)
 # Split boundary ears so each new face has at most one fixed edge. Separate
 # corner values can then preserve both sides of existing UV/normal seams.
 edge_source={}
 for fi in np.flatnonzero(cut):
  for j in range(3):
   key=tuple(sorted([int(f[fi,j]),int(f[fi,(j+1)%3])]))
   edge_source.setdefault(key,[]).append(int(fi))
 edge_source={k:x[0] for k,x in edge_source.items() if len(x)==1};rebuilt=[];extra=[]
 for face in nf:
  count=sum(tuple(sorted([int(face[j]),int(face[(j+1)%3])])) in edge_source for j in range(3))
  if count>1:
   mid=len(new)+len(extra);extra.append(new[face].mean(0));rebuilt.extend([[face[j],face[(j+1)%3],mid] for j in range(3)])
  else:rebuilt.append(face)
 if extra:new=np.vstack([new,np.array(extra,np.float32)])
 nf=np.array(rebuilt,np.int32);faces=np.vstack([f[~cut],nf]);keep=np.flatnonzero(~cut);nc=len(keep)
 tri=new[nf].astype(float);fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(fn,axis=1)/2;assert area.min()>1e-8
 assert np.all(fn@(d['basis'][2]*[1,-1,1])>0),'Reversed chart triangle'
 assert new[len(v):,0].min()>11.3 and new[len(v):,2].max()<-.25
 protected_faces=np.any(abs(v[f,0])<=11.3,axis=1)|np.any(v[f,2]>=-.25,axis=1);assert not np.any(cut&protected_faces)
 def edge_counts(fs):
  e=np.sort(np.concatenate([fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]]]),axis=1);return np.unique(e,axis=0,return_counts=True)
 # Boundary and multiplicity checks only need changed edges: all others are identical.
 oe,on=edge_counts(f[cut]);ne,nn=edge_counts(nf)
 assert np.array_equal(oe[on==1],ne[nn==1]) and not np.any(nn>2)
 boundary_edges=ne[nn==1];del oe,on,ne,nn
 oldmat=arr(old.polygons,'material_index',dtype=np.int32);olduv=arr(old.uv_layers.active.data,'uv',2).reshape(-1,3,2);oldcolor=arr(old.color_attributes['BeachContactMask'].data,'color',4)
 raw=arr(old.attributes['custom_normal'].data,'vector',3).reshape(-1,3,3);effective_old=arr(old.corner_normals,'vector',3).reshape(-1,3,3)
 patch_ids=np.unique(f[cut]);local_index=np.full(len(v),-1,np.int32);local_index[patch_ids]=np.arange(len(patch_ids));cf=f[cut];bvh=BVHTree.FromPolygons([Vector(x) for x in v[patch_ids]],local_index[cf].tolist(),all_triangles=True);cutids=np.flatnonzero(cut)
 ids=np.concatenate([loop,np.arange(len(v),len(new),dtype=np.int32)]);weights=[];parents=[];distances=[]
 for vid in ids:
  point,_,j,distance=bvh.find_nearest(Vector(new[vid]));idx=cutids[j];a,b,c=v[f[idx]].astype(float);ab=b-a;ac=c-a;ap=np.array(point)-a
  w=np.linalg.solve(np.array([[ab@ab,ab@ac],[ab@ac,ac@ac]]),np.array([ap@ab,ap@ac]));weights.append([1-w.sum(),w[0],w[1]]);parents.append(idx);distances.append(distance)
 weights=np.array(weights);parents=np.array(parents,np.int32);pointuv=np.einsum('ij,ijk->ik',weights,olduv[parents]);pointcolor=np.einsum('ij,ijk->ik',weights,oldcolor[f[parents]])
 # At fixed boundary IDs use their existing corner UV; quantify seams before copying.
 boundary_uv_spread=0.;boundary_normal_spread=0.;bn=np.zeros((nb,3),np.float32)
 for j,vid in enumerate(loop):
  ff,cc=np.where(cf==vid);source_uv=olduv[cutids[ff],cc];source_n=effective_old[cutids[ff],cc]
  boundary_uv_spread=max(boundary_uv_spread,float(np.max(abs(source_uv-source_uv[0]))));boundary_normal_spread=max(boundary_normal_spread,float(np.max(np.linalg.norm(source_n-source_n[0],axis=1))))
  pointuv[j]=source_uv[0];pointcolor[j]=oldcolor[vid];bn[j]=source_n[0]
 index=np.full(len(new),-1,np.int32);index[ids]=np.arange(len(ids));lf=index[nf];assert np.min(lf)>=0
 newuv=pointuv[lf].astype(np.float32);colors=np.concatenate([oldcolor,pointcolor[nb:].astype(np.float32)])
 mats=[]
 for t in tri:
  _,_,j,_=bvh.find_nearest(Vector(t.mean(0)));mats.append(oldmat[cutids[j]])
 materials=np.concatenate([oldmat[keep],np.array(mats,np.int32)])
 # Interior angle-weighted normals; unchanged boundary normals meet the old surface.
 fn/=np.linalg.norm(fn,axis=1)[:,None];acc=np.zeros((len(ids),3),float)
 for j in range(3):
  a=tri[:,(j+1)%3]-tri[:,j];b=tri[:,(j+2)%3]-tri[:,j];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('ij,ij->i',a,b));np.add.at(acc,lf[:,j],fn*angle[:,None])
 acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);acc[:nb]=bn
 newnormals=acc[lf].astype(np.float32);boundary_set=set(loop.tolist());boundary_incident={int(vid):cutids[np.any(cf==vid,axis=1)] for vid in loop};fixed_edge_count=0
 for fi,face in enumerate(nf):
  centroid=Vector(tri[fi].mean(0))
  for ci,vid in enumerate(face):
   if int(vid) not in boundary_set:continue
   candidates=boundary_incident[int(vid)]
   parent=min(candidates,key=lambda j:(closest_point_on_tri(centroid,*[Vector(x) for x in v[f[j]]])-centroid).length_squared)
   corner=int(np.flatnonzero(f[parent]==vid)[0]);newuv[fi,ci]=olduv[parent,corner];newnormals[fi,ci]=effective_old[parent,corner]
  for ci in range(3):
   key=tuple(sorted([int(face[ci]),int(face[(ci+1)%3])]))
   if key not in edge_source:continue
   parent=edge_source[key];mats[fi]=oldmat[parent];fixed_edge_count+=1
   for corner in [ci,(ci+1)%3]:
    oldcorner=int(np.flatnonzero(f[parent]==face[corner])[0]);newuv[fi,corner]=olduv[parent,oldcorner];newnormals[fi,corner]=effective_old[parent,oldcorner]
 assert fixed_edge_count==nb
 materials=np.concatenate([oldmat[keep],np.array(mats,np.int32)]);uv=np.concatenate([olduv[keep],newuv]);normals=np.concatenate([raw[keep],newnormals])
 oldedges=arr(old.edges,'vertices',2,dtype=np.int32);oldsharp=arr(old.attributes['sharp_edge'].data,'value',dtype=np.bool_);base=len(new);keys=oldedges.min(1).astype(np.int64)*base+oldedges.max(1);order=np.argsort(keys);sortedkeys=keys[order]
 mesh=bpy.data.meshes.new('SM_Island02_ArchJunction'+revision);mesh.vertices.add(len(new));mesh.vertices.foreach_set('co',new.ravel());mesh.loops.add(len(faces)*3);mesh.loops.foreach_set('vertex_index',faces.ravel());mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(len(faces),dtype=np.int32)*3);mesh.polygons.foreach_set('loop_total',np.full(len(faces),3,np.int32))
 for m in old.materials:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',materials);smooth=np.concatenate([arr(old.polygons,'use_smooth',dtype=np.bool_)[keep],np.ones(len(nf),bool)]);mesh.polygons.foreach_set('use_smooth',smooth);mesh.update(calc_edges=True)
 mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel());mesh.color_attributes.new(name='BeachContactMask',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',colors.ravel());mesh.color_attributes.active_color=mesh.color_attributes['BeachContactMask']
 mesh.attributes.new(name='custom_normal',type='FLOAT_VECTOR',domain='CORNER').data.foreach_set('vector',normals.ravel())
 edges=arr(mesh.edges,'vertices',2,dtype=np.int32);k=edges.min(1).astype(np.int64)*base+edges.max(1);ix=np.searchsorted(sortedkeys,k);valid=ix<len(sortedkeys);valid[valid]=sortedkeys[ix[valid]]==k[valid];sharp=np.zeros(len(edges),bool);sharp[valid]=oldsharp[order[ix[valid]]]
 attr=mesh.attributes.get('sharp_edge') or mesh.attributes.new(name='sharp_edge',type='BOOLEAN',domain='EDGE');attr.data.foreach_set('value',sharp);mesh.update();obj.data=mesh;bpy.context.view_layer.update()
 effective=arr(mesh.corner_normals,'vector',3).reshape(-1,3,3);assert np.array_equal(effective[:nc],effective_old[keep]),'Outside effective normals changed'
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(arr(m.vertices,'co',3),new) and np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),faces)
  assert np.array_equal(arr(m.polygons,'material_index',dtype=np.int32),materials) and np.array_equal(arr(m.uv_layers.active.data,'uv',2).reshape(-1,3,2),uv)
  assert np.array_equal(arr(m.color_attributes['BeachContactMask'].data,'color',4),colors) and np.array_equal(arr(m.corner_normals,'vector',3).reshape(-1,3,3),effective)
  assert protected()==before
 check()
 np.savez_compressed(H/('constructed-patch'+suffix+'.npz'),vertices=new,faces=faces,added_faces=nf,removed_faces=cf,boundary_ids=loop,unchanged_face_ids=keep,original_vertices=v,original_faces=f,materials=materials)
 np.savez_compressed(H/('attribute-transfer'+suffix+'.npz'),new_vertex_ids=ids,parent_face_ids=parents,barycentric=weights,projection_distances_m=distances,new_corner_uv=newuv,new_colors=pointcolor,new_corner_normals=newnormals)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check();assert sha(P)==BASE
 r=dict(result='DENSE_ARCH_JUNCTION_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(new),triangles=len(faces),unchanged_triangles=nc,removed_triangles=int(cut.sum()),new_triangles=len(nf),new_vertices=len(new)-len(v),fixed_boundary_vertices=nb,boundary_ear_splits=len(extra),fixed_edge_corner_uv_normal_materials=fixed_edge_count,minimum_new_face_area_m2=float(area.min()),boundary_uv_spread=boundary_uv_spread,boundary_normal_spread=boundary_normal_spread,no_new_boundary_edges=True,new_patch_nonmanifold_edges=0,all_existing_positions_exact=True,outside_faces_uv_material_effective_normals_exact=True,existing_point_colors_exact=True,protected_objects_exact=len(before),maximum_attribute_projection_m=float(max(distances)),clean=not bpy.data.is_dirty,native_review=False,production_selected=False,whole_goal_accepted=False)
 write('source-manifest'+suffix+'.json',r);return r
