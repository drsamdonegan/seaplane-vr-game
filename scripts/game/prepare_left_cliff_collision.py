"""Blender MCP: anchor the real water seam and retain the complete outer collider."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]

def triangles(mesh):
 mesh.calc_loop_triangles()
 return np.array([v.co[:] for v in mesh.vertices]),np.array([t.vertices[:] for t in mesh.loop_triangles])

def canonical(vertices,faces):
 return sorted(tuple(sorted(tuple(np.round(p,5)) for p in triangle)) for triangle in vertices[faces])

def main():
 source=ROOT/'artifacts/environment/continuation/cliff-mass-v66';out=ROOT/'artifacts/environment/continuation/cliff-mass-v67'
 assert Path(bpy.data.filepath).resolve()==(source/'CliffMass.blend').resolve() and not bpy.data.is_dirty and not out.exists()
 manifest=json.loads((source/'manifest.json').read_text());rows=manifest['meshes'];data=dict(np.load(source/'shape-comparison.npz'))
 inspected=json.loads((ROOT/'gates/environment-art-next/cliff67-collision-source-inspection.json').read_text())
 file=ROOT/'artifacts/environment/outer-cliff-lighting-v1/nav/OuterCliffLighting.blend'
 assert hashlib.sha256(file.read_bytes()).hexdigest()==inspected['submerged_source_sha256']
 names=[r['name'] for r in inspected['source_objects']]
 with bpy.data.libraries.load(str(file),link=False) as (src,dst):dst.objects=list(names)
 loaded=dict(zip(names,dst.objects));submerged=[loaded[n] for n in names if '_Submerged' in n]
 assert len(submerged)==5
 seam=max(v.co.z for obj in submerged for v in obj.data.vertices)
 assert abs(seam-.17800140380859375)<1e-8
 # Prove full visual coverage equals the original complete outer surface.
 prior=bpy.data.objects[rows[2]['previous']];pieces=[prior]+submerged
 old_triangles=[]
 for obj in pieces:
  assert np.max(np.abs(np.asarray(obj.matrix_world)-np.eye(4)))<1e-8
  v,f=triangles(obj.data);old_triangles+=canonical(v,f)
 full_v,full_f=triangles(loaded['COLQ_SM_NAV_OuterCliff_F_L'].data)
 assert sorted(old_triangles)==canonical(full_v,full_f)
 phys_v,phys_f=triangles(loaded['COLV_SM_NAV_OuterCliff_F_L'].data)
 assert canonical(full_v,full_f)==canonical(phys_v,phys_f)
 plateau_v,plateau_f=triangles(bpy.data.objects[rows[1]['previous']].data)
 for name in ['COLQ_SM_NAV_Plateau_L','COLV_SM_NAV_Plateau_L']:
  raw=np.load(ROOT/f'artifacts/environment/lagoon-reshape-v1/{name}.npz')
  # The authoring NPZ retains doubles; Blender/native positions are float32.
  # Inspection measured only that conversion, with identical vertex ordering.
  assert np.array_equal(plateau_v,raw['verts'].astype(np.float32)) and np.array_equal(plateau_f,raw['faces']),name
 repairs=[]
 for row in rows:
  mesh=bpy.data.objects[row['candidate']].data;old=np.array([v.co[:] for v in mesh.vertices]);before=data[row['candidate']+'_before'];normals=np.array([n.vector[:] for n in mesh.corner_normals])
  w=np.clip((old[:,2]-seam)/1.5,0,1);w=w*w*(3-2*w)
  after=old.copy();after[:,1]=before[:,1]+(old[:,1]-before[:,1])*w
  changed=np.abs(after[:,1]-old[:,1])>1e-7
  mesh.vertices.foreach_set('co',after.ravel())
  if mesh.attributes.get('custom_normal'):mesh.attributes.remove(mesh.attributes['custom_normal'])
  mesh.update();geometric=np.array([n.vector[:] for n in mesh.corner_normals]);ids=np.array([l.vertex_index for l in mesh.loops]);normals[changed[ids]]=geometric[changed[ids]]
  mesh.normals_split_custom_set(normals.tolist());mesh.update();data[row['candidate']+'_after']=np.array([v.co[:] for v in mesh.vertices])
  assert np.array_equal(after[old[:,2]<=seam],before[old[:,2]<=seam])
  repairs.append(dict(mesh=row['candidate'],changed_vertices=int(changed.sum()),max_change_m=float(np.max(np.abs(after[:,1]-old[:,1])))))
 # Reconcile the independently tessellated shared edges after the small foot correction.
 seam_repairs=[]
 for si,ti in [(0,1),(0,2),(3,0),(3,2)]:
  name,target=rows[si]['candidate'],rows[ti]['candidate'];mesh=bpy.data.objects[name].data;tm=bpy.data.objects[target].data
  new,faces=triangles(tm);old=data[target+'_before'];tree=BVHTree.FromPolygons(old.tolist(),faces.tolist(),all_triangles=True);current=BVHTree.FromPolygons(new.tolist(),faces.tolist(),all_triangles=True)
  bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table();bm.verts.index_update();boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.free()
  vertices=np.array([v.co[:] for v in mesh.vertices]);normals=np.array([n.vector[:] for n in mesh.corner_normals])
  for i in boundary:
   p=data[name+'_before'][i]
   if p[2]<=seam or np.linalg.norm(vertices[i]-p)<1e-6:continue
   hit,_,face,distance=tree.find_nearest(Vector(p))
   if distance>.001:continue
   _,_,_,gap=current.find_nearest(Vector(vertices[i]))
   if gap<.0001:continue
   ix=faces[face];a,b,c=old[ix];uv=np.linalg.lstsq(np.column_stack((b-a,c-a)),np.array(hit)-a,rcond=None)[0];weights=np.array([1-uv.sum(),uv[0],uv[1]])
   pos=vertices[i].copy();pos[1]=p[1]+weights@(new[ix,1]-old[ix,1]);_,_,_,after_gap=current.find_nearest(Vector(pos))
   assert after_gap<.001 and abs(pos[1]-vertices[i,1])<.3
   mesh.vertices[i].co=pos;seam_repairs.append(dict(source=name,target=target,vertex=i,before_m=gap,after_m=after_gap))
  mesh.update();mesh.normals_split_custom_set(normals.tolist());data[name+'_after']=np.array([v.co[:] for v in mesh.vertices])
 for row in rows:
  for key in ['previous','candidate']:
   old=row[key];new=old.replace('66','67');bpy.data.objects[old].name=new;row[key]=new
   if key=='candidate':
    for phase in ['before','after']:data[new+'_'+phase]=data.pop(old+'_'+phase)
 vertices=[];faces=[];offset=0
 for obj in [bpy.data.objects[rows[2]['candidate']]]+submerged:
  v,f=triangles(obj.data);vertices.extend(v.tolist());faces.extend((f+offset).tolist());offset+=len(v)
 name='COL_OuterLeft_Full67';mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update();mesh.uv_layers.new(name='UVMap')
 material=bpy.data.objects[rows[2]['candidate']].data.materials[0];mesh.materials.append(material)
 obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj);obj.hide_render=True
 assert len(faces)==rows[2]['triangles']+7770
 for obj in loaded.values():bpy.data.objects.remove(obj,do_unlink=True)
 manifest.update(collision_source=str(source.relative_to(ROOT)),collision_source_sha256=hashlib.sha256((source/'CliffMass.blend').read_bytes()).hexdigest(),water_seam_z_m=seam,foot_repairs=repairs,foot_seam_repairs=seam_repairs,collision_coverage='Exact candidate OuterAbove plus all five unchanged submerged visual sectors. Original outer visual union equals both original complete collision surfaces. Original full plateau equals both original plateau collision surfaces.',collision_meshes=[dict(candidate=name,triangles=len(faces),vertices=len(vertices),uv_channels=1)])
 out.mkdir();np.savez_compressed(out/'shape-comparison.npz',**data);(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
 return dict(result='SOURCE_FULL_COLLISION_PREPARED',full_outer_triangles=len(faces),water_seam_z_m=seam,foot_repairs=repairs,seam_repairs=len(seam_repairs),render_geometry_review_required=True)
