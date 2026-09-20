"""Bounded separate underwater entrance transition, official Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shoreline-form-v001')
NAME='SM_Island02_EntranceApron01';TARGET=H/'DriftwoodCove_EntranceApron01.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def author():
 assert not TARGET.exists()
 src=P/'DriftwoodCove_ShorelineForm01.blend';assert sha(src)=='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
 master=bpy.data.objects['SM_Island02_Continuous69'];material=master.data.materials[3];material_name=material.name
 d=np.load(P/'native-expectations.npz');v=d['vertices_cm']*np.array([.01,-.01,.01]);f=d['triangles'][d['material_indices']==3]
 bed=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 # Rounded all-deep perimeter disappears beneath the existing Z-45m ocean floor.
 # Inward tail underlaps the real lagoon floor; no edits to accepted terrain.
 xs=np.arange(-80,81,1.0);ys=np.arange(-100,101,1.0);x,y=np.meshgrid(xs,ys)
 t=np.clip((60-y)/140,0,1)
 # Hermite endpoints: existing bed slope .065, deep end horizontal.
 z=(-11.23*(2*t**3-3*t*t+1)-9.1*(t**3-2*t*t+t)-46*(-2*t**3+3*t*t))
 z=np.where(y>60,-11.23+.065*(y-60)-.003*(y-60)**2,z)
 core=(1-smooth((abs(x)-16)/59))*(1-smooth((-80-y)/20))
 z=-46+(z+46)*core
 relief=(.38*np.sin(x*.11+y*.035)+.22*np.cos(y*.15-x*.07))*smooth((60-y)/22)*(1-smooth((-55-y)/25))*core
 z+=relief+.0015*np.minimum(x*x,400)*core*(1-smooth((50-y)/50))
 points=np.column_stack([x.ravel(),-y.ravel(),z.ravel()]);capped=0
 for p in points:
  co,n,face,dist=bed.ray_cast(Vector((float(p[0]),float(p[1]),5)),Vector((0,0,-1)),100)
  if co is not None and p[2]>co.z-.04:p[2]=co.z-.04;capped+=1
 faces=[];nx=len(xs)
 for j in range(len(ys)-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx;d=c+1
   faces.extend([(a,c,b),(b,c,d)])
 faces=np.asarray(faces,np.int32);assert points[:,2].max()<-9
 scene=bpy.data.scenes.new('EntranceApron01');mesh=bpy.data.meshes.new(NAME);mesh.from_pydata(points.tolist(),[],faces.tolist());mesh.materials.append(material);mesh.update()
 obj=bpy.data.objects.new(NAME,mesh);scene.collection.objects.link(obj)
 for poly in mesh.polygons:poly.use_smooth=True
 uv=mesh.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',(points[faces.reshape(-1),:2]/8).astype(np.float32).ravel())
 # Isolate only the derivative in memory and Save As; the accepted file is never saved.
 bpy.context.window.scene=scene
 for old in list(bpy.data.scenes):
  if old!=scene:bpy.data.scenes.remove(old)
 for old in list(bpy.data.objects):
  if old!=obj:bpy.data.objects.remove(old,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 obj=bpy.data.objects[NAME];m=obj.data
 vv=np.array([p.co[:] for p in m.vertices],np.float32);ff=np.array([p.vertices[:] for p in m.polygons],np.int32);nn=np.array([n.vector[:] for n in m.corner_normals],np.float32).reshape(-1,3,3);uu=np.array([p.uv[:] for p in m.uv_layers.active.data],np.float32).reshape(-1,3,2)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=vv*np.array([100,-100,100],np.float32),triangles=ff,normals=nn*np.array([1,-1,1],np.float32),corner_uv=uu,material_indices=np.zeros(len(ff),np.int32))
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 fbx=H/(NAME+'.fbx');assert not fbx.exists()
 bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
 bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 r=dict(result='ENTRANCE_APRON_SOURCE_SAVED_REOPENED_EXPORTED',pid=os.getpid(),source=str(TARGET),source_sha256=sha(TARGET),fbx=str(fbx),fbx_sha256=sha(fbx),expectations_sha256=sha(H/'native-expectations.npz'),vertices=len(vv),triangles=len(ff),bounds_cm=[(vv*np.array([100,-100,100])).min(0).tolist(),(vv*np.array([100,-100,100])).max(0).tolist()],underlap_capped_vertices=capped,material=material_name,original_source_sha256=sha(src),clean=not bpy.data.is_dirty,native_accepted=False)
 write('source-manifest.json',r);return r
