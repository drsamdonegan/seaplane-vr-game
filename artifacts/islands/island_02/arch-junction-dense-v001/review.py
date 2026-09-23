"""Read geometry and render source comparisons through the serial Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));sha=S['sha'];write=S['write'];P=S['P'];BASE=S['BASE']

def intersections(revision='01'):
 suffix='' if revision=='01' else revision
 d=np.load(H/('constructed-patch'+suffix+'.npz'));v=d['vertices'];f=d['faces'];nf=d['added_faces'];outer=f[:-len(nf)];lower=v[nf].min((0,1))-1e-5;upper=v[nf].max((0,1))+1e-5
 t=v[outer];select=np.all(t.max(1)>=lower,axis=1)&np.all(t.min(1)<=upper,axis=1);outer=outer[select];ids=np.unique(np.concatenate([outer.ravel(),nf.ravel()]));index=np.full(len(v),-1,np.int32);index[ids]=np.arange(len(ids));points=[Vector(x) for x in v[ids]]
 tree=BVHTree.FromPolygons(points,index[outer].tolist(),all_triangles=True);patch=BVHTree.FromPolygons(points,index[nf].tolist(),all_triangles=True);pairs=patch.overlap(tree);hits=[];coplanar=[];shared_counts={0:0,1:0,2:0,3:0}
 for i,j in pairs:
  a=nf[i];b=outer[j];shared=len(set(a)&set(b));shared_counts[shared]+=1;aa=v[a].astype(float);bb=v[b].astype(float)
  na=np.cross(aa[1]-aa[0],aa[2]-aa[0]);nb=np.cross(bb[1]-bb[0],bb[2]-bb[0]);la=np.linalg.norm(na);lb=np.linalg.norm(nb)
  if la<1e-10 or lb<1e-10:continue
  na/=la;nb/=lb
  if abs(na@nb)>.999999 and max(abs((bb-aa[0])@na))<1e-5:
   coplanar.append([int(i),int(j),shared]);continue
  if shared>=2:continue # Noncoplanar triangles sharing an edge intersect only on it.
  found=False
  for seg,tri in [(aa,bb),(bb,aa)]:
   for k in range(3):
    start=seg[k];delta=seg[(k+1)%3]-start;length=float(np.linalg.norm(delta))
    if length<1e-8:continue
    hit=intersect_ray_tri(*[Vector(x) for x in tri],Vector(delta/length),Vector(start),True)
    if hit is not None:
     dist=float((np.array(hit)-start)@(delta/length))
     if 1e-5<dist<length-1e-5:found=True
  if found:hits.append([int(i),int(j),shared])
 r=dict(result='DENSE_PATCH_INTERSECTION_CHECK',unchanged_nearby_triangles=len(outer),bvh_pairs=len(pairs),shared_vertex_histogram=shared_counts,finite_edge_intersections=hits,coplanar_pending=coplanar,scope='New versus unchanged nearby terrain; finite segment tests include shared-single-vertex pairs. Noncoplanar shared edges excluded analytically. Coplanar cases, if present, still need overlap analysis. Not a collision/solid acceptance.')
 write('intersection-check'+suffix+'.json',r);return r

def render(variant,view,revision='01'):
 suffix='' if revision=='01' else revision
 manifest=json.loads((H/('source-manifest'+suffix+'.json')).read_text());assert variant in ('control','candidate','geometric') and view in ('close','down') and not bpy.data.is_dirty
 source=P if variant=='control' else Path(manifest['source']);assert sha(source)==(BASE if variant=='control' else manifest['sha256']);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 try:
  scene=bpy.context.scene;terrain=bpy.data.objects['SM_Island02_Continuous69']
  if variant=='geometric':
   m=terrain.data;d=np.load(H/('constructed-patch'+suffix+'.npz'));f=d['added_faces'];t=d['vertices'][f].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];raw=S['arr'](m.attributes['custom_normal'].data,'vector',3).reshape(-1,3,3);raw[-len(f):]=n[:,None,:];m.attributes['custom_normal'].data.foreach_set('vector',raw.ravel());m.update()
  for o in scene.objects:o.hide_render=o!=terrain
  gray=bpy.data.materials.new('Temporary neutral shape');gray.use_nodes=True;bsdf=gray.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=(.42,.42,.42,1);bsdf.inputs['Roughness'].default_value=.85;scene.view_layers[0].material_override=gray
  camera=bpy.data.objects.new('Temporary camera',bpy.data.cameras.new('Temporary camera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=38
  light=bpy.data.objects.new('Temporary sun',bpy.data.lights.new('Temporary sun','SUN'));scene.collection.objects.link(light);light.rotation_euler=(.5,-.65,-.5);light.data.energy=2
  scene.world=bpy.data.worlds.new('Temporary neutral world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.3,.3,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.6
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
  pos,target=([0,120,6],[18,94,-6]) if view=='close' else ([0,104,22],[18,97,-5]);camera.location=Vector([pos[0],-pos[1],pos[2]]);aim=Vector([target[0],-target[1],target[2]]);camera.rotation_euler=(aim-camera.location).to_track_quat('-Z','Y').to_euler()
  output=H/(variant+suffix+'-'+view+'-neutral.png');assert not output.exists();scene.render.filepath=str(output);bpy.ops.render.render(write_still=True)
  r=dict(result='DENSE_NEUTRAL_RENDERED',variant=variant,revision=revision,view=view,source_sha256=sha(source),output=str(output),sha256=sha(output),camera=list(camera.location),rotation=list(camera.rotation_euler),lens=camera.data.lens,resolution=[1280,720],samples=16,scope='Full terrain source; water and props hidden, neutral override. Shape/normal diagnostic only, not native material acceptance.');write(variant+suffix+'-'+view+'-neutral.json',r)
 finally:bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(P)==BASE and sha(manifest['source'])==manifest['sha256'];return r
