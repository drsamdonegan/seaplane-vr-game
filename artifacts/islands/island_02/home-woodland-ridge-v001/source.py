"""A terrain-fitted crown using existing detailed limestone assets, through Blender MCP."""
from pathlib import Path
import bpy,json,gzip,hashlib,os,math
import numpy as np
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-canopy-composition-v002');T=H.with_name('home-rim-geology-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def owned():assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
def inspect():
 owned();initial=dict(file=bpy.data.filepath,objects=[o.name for o in bpy.data.objects]);record=read(T/'source-final.json');source=Path(record['source']);assert sha(source)==record['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);o=bpy.data.objects['HomeUpperLimestone17'];d=np.load(T/'upper-geometry17.npz');v=np.empty((len(o.data.vertices),3));o.data.vertices.foreach_get('co',v.ravel());assert np.max(abs(v-d['vertices']))<1e-4
 result=dict(result='ACCEPTED_TERRAIN_SOURCE_INSPECTED',initial=initial,source=str(source),sha256=sha(source),terrain_vertices=len(v),terrain_matrix=[list(row) for row in o.matrix_world],objects=len(bpy.data.objects),dirty=bpy.data.is_dirty)
 (H/'source-inspection.json').write_text(json.dumps(result,indent=2));return result
def author():
 owned();proof=read(H/'source-inspection.json');assert sha(Path(proof['source']))==proof['sha256'];out=H/'HomeWoodlandRidge01.blend';assert not out.exists();cfg=read(H/'composition.json')
 terrain=np.load(T/'upper-geometry17.npz');tv=terrain['vertices'].copy();tv[:,1]*=-1;tf=terrain['triangles'];tree=BVHTree.FromPolygons([Vector(v) for v in tv],tf.tolist(),all_triangles=True)
 def ground(x,y):
  hit=tree.ray_cast(Vector((x,y,150)),Vector((0,0,-1)),200);return float(hit[0].z) if hit[0] is not None else None
 assets=read(P/'scanned-outcrop-assets.json');placements=[];meshes={};world_meshes=[];support=[];asset_hashes={}
 for row in cfg['rocks']:
  meta=assets[row['asset_index']-4];file=P/meta['file'];assert sha(file)==meta['sha256'];data=read(file) if file.suffix=='.json' else json.loads(gzip.decompress(file.read_bytes()))
  parts=data['sections'];assert len(parts)==1;v=np.array(parts[0]['vertices'])*.01;f=np.array(parts[0]['triangles']).reshape(-1,3);lo=v.min(0);hi=v.max(0);scale=np.array(row['size_m'])/(hi-lo);centre=np.array(row['centre_xy_m']);centre_offset=(lo+hi)*.5;centre_offset[2]=0
  samples=[]
  for dx,dy in [(0,0),(-4,-4),(-4,4),(4,-4),(4,4),(0,-5),(0,5),(-5,0),(5,0)]:
   x,y=centre+[dx,dy];z=ground(x,y);assert z is not None;samples.append([float(x),float(y),z])
  sp=np.array(samples);plane=np.linalg.lstsq(np.c_[sp[:,:2]-centre,np.ones(len(sp))],sp[:,2],rcond=None)[0];normal=np.array([-plane[0],-plane[1],1]);normal/=np.linalg.norm(normal);yaw=math.radians(row['yaw_deg']);axis=np.array([math.cos(yaw),math.sin(yaw),plane[0]*math.cos(yaw)+plane[1]*math.sin(yaw)]);axis/=np.linalg.norm(axis);rot=np.column_stack([axis,np.cross(normal,axis),normal]);relative=((v-centre_offset)*scale)@rot.T;xy=relative[:,:2]+centre
  # Fit the lower part into actual terrain, with measured embed rather than a
  # horizontal minimum-height plane that buries uphill rock faces.
  lower=np.flatnonzero(v[:,2]<np.quantile(v[:,2],.10));lower=lower[::max(1,len(lower)//250)];contacts=[]
  for i in lower:
   z=ground(*xy[i])
   if z is not None:contacts.append([int(i),z-relative[i,2]])
  assert len(contacts)>30
  zbase=float(np.quantile(np.array(contacts)[:,1],.70))-row['embed_m'];translation=np.r_[centre,zbase]-rot@(centre_offset*scale);wv=(v*scale)@rot.T+translation;bv=BVHTree.FromPolygons([Vector(x) for x in wv],f.tolist(),all_triangles=True);world_meshes.append(bv)
  q=Matrix(rot.tolist()).to_quaternion();pose=(translation*100).tolist()+[q.x,q.y,q.z,q.w]+scale.tolist();placements.append(dict(**row,mesh=meta['mesh'],material=cfg['material'],native_transform=pose,ground_plane=plane.tolist(),ground_samples=samples,world_bounds_m=[wv.min(0).tolist(),wv.max(0).tolist()],ground_centre_m=ground(*centre),highest_point_m=float(wv[:,2].max()),mesh_triangles=len(f)))
  support.append(dict(name=row['name'],lower_samples=len(contacts),embed_m=row['embed_m'],foundation_clearance_quantiles_m=np.quantile([zbase-c[1] for c in contacts],[0,.1,.5,.9,1]).tolist()))
  meshes[meta['mesh']]=dict(vertices=v,triangles=f,normals=np.array(parts[0]['normals']),uvs=parts[0]['uvs'])
  for path in [meta['mesh'],cfg['material']]:
   p=R/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');asset_hashes[path]=dict(file=str(p),sha256=sha(p))
 survey=read(H/'canopy-survey.json');roots={r['component']:r for r in read(H/'current-group-data.json')};groups=[];removed=[]
 def rock_height(x,y):
  heights=[]
  for b in world_meshes:
   hit=b.ray_cast(Vector((x,y,150)),Vector((0,0,-1)),200)
   if hit[0] is not None:heights.append(hit[0].z)
  return max(heights) if heights else -1e6
 for g in survey['groups']:
  drop=[]
  for i,p in enumerate(g['world_roots_m']):
   if not 175<p[0]<248 or not -365<p[1]<-280:continue
   if any(rock_height(p[0]+dx,p[1]+dy)>p[2]+.6 for dx,dy in [(0,0),(-2,0),(2,0),(0,-2),(0,2)]):drop.append(i);removed.append(dict(component=g['component'],source_index=i,world_root_m=p))
  if not drop:continue
  keep=[i for i in range(len(g['transforms'])) if i not in drop];root=roots[g['component']];groups.append(dict(actor=g['actor'],component=g['component'],mesh=g['mesh'],materials=g['materials'],component_transform=g['component_transform'],before=g['transforms'],after=[g['transforms'][i] for i in keep],retained_source_indices=keep,custom_floats=2,custom_before=root['custom_data'],custom_after=[x for i in keep for x in root['custom_data'][i*2:i*2+2]]))
 assert 5<len(removed)<110,len(removed)
 proposal=dict(small_plant_groups=[],small_plant_moves=[],small_plants_removed=[],result='SOURCE_ROCKY_CROWN_PREVIEW_PROPOSAL',rocks=placements,canopy_groups=groups,removed=removed,retained_canopy_transforms_exact=True,support=support,world_sha256=sha(H/'world-baseline.json.gz'),assets=asset_hashes,collision_pending=True,other_vegetation_review_pending=True)
 (H/'proposal.json').write_text(json.dumps(proposal,indent=2));bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);reflect=Matrix.Diagonal((1,-1,1,1));collection=bpy.data.collections.new('WoodlandRidge01');bpy.context.scene.collection.children.link(collection)
 for row in placements:
  data=meshes[row['mesh']];v=data['vertices'].copy();v[:,1]*=-1;f=data['triangles'][:,::-1];m=bpy.data.meshes.new(row['name']);m.from_pydata(v.tolist(),[],f.tolist());m.update();o=bpy.data.objects.new(row['name'],m);collection.objects.link(o);p=row['native_transform'];o.matrix_world=reflect@Matrix.LocRotScale(Vector([x*.01 for x in p[:3]]),Quaternion((p[6],*p[3:6])),Vector(p[7:]))@reflect;o['native_asset']=row['mesh'];o['native_material']=row['material'];o['native_transform']=json.dumps(p)
  m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));n=data['normals'].copy();n[:,1]*=-1;m.normals_split_custom_set_from_vertices(n.tolist());uv=m.uv_layers.new(name='SourceUV');ids=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',ids);uv.data.foreach_set('uv',np.array(data['uvs'])[ids].ravel())
 text=bpy.data.texts.new('H226_CrownPlacement.json');text.write(json.dumps(proposal,sort_keys=True));bpy.context.scene['scope']='Five detailed existing limestone assets, ground-fitted, with only intersecting large-tree instances removed. Original game terrain unchanged.';bpy.context.scene['proposal_sha256']=sha(H/'proposal.json');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==5 and json.loads(bpy.data.texts['H226_CrownPlacement.json'].as_string())==proposal
 result=dict(result='ROCKY_CROWN_SOURCE_SAVED_REOPENED',source=str(out),sha256=digest,proposal_sha256=sha(H/'proposal.json'),rocks=len(placements),removed_trees=len(removed),native_review_pending=True,assets=asset_hashes,proposal_file='proposal.json');(H/'source-manifest.json').write_text(json.dumps(result,indent=2));(H/'source-final.json').write_text(json.dumps(result,indent=2));return result


def close():
 proof=read(H/'source-final.json');assert Path(bpy.data.filepath).resolve()==Path(proof['source']).resolve() and not bpy.data.is_dirty and sha(Path(proof['source']))==proof['sha256'];r=dict(pid=os.getpid(),source=proof['source'],sha256=proof['sha256'],dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(r,indent=2));return r
