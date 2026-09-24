"""Temporary bed-aligned tessellation on verified positive disks of saved47.

Boundary vertices/edges and every face outside each selected disk are preserved.
Never save the scene; write diagnostic arrays/images and reopen saved47.
"""
from pathlib import Path
import bpy, numpy as np, json, runpy, hashlib, math, os
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent; S=H.with_name('cliff-cage-v047'); SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def build(name,q,field):
 d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xy=np.c_[-v[:,1],v[:,2]].astype(float);tp=xy[f];inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;wall=np.all(inner[d['before_triangles']],axis=1)[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
 mask=wall&np.all((tp[:,:,0]>q['boundary48']['y_min'])&(tp[:,:,0]<q['boundary48']['y_max'])&(tp[:,:,1]>q['boundary48']['z_min'])&(tp[:,:,1]<q['boundary48']['z_max'])&(v[f,0]<q['boundary48']['x_max']),axis=1);selected=np.flatnonzero(mask);sf=f[mask];projected=cross(tp[mask,1]-tp[mask,0],tp[mask,2]-tp[mask,0]);assert np.all(projected>0)
 ee,cc=np.unique(np.sort(np.r_[sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]],axis=1),axis=0,return_counts=True);boundary=ee[cc==1];assert cc.max()==2 and len(np.unique(sf))-len(ee)+len(sf)==1
 graph={int(i):[] for i in np.unique(boundary)}
 for a,b in boundary:graph[int(a)].append(int(b));graph[int(b)].append(int(a))
 assert all(len(x)==2 for x in graph.values());loop=[min(graph)];previous=None;at=loop[0]
 while True:
  nxt=next(x for x in graph[at] if x!=previous)
  if nxt==loop[0]:break
  assert nxt not in loop;loop.append(nxt);previous,at=at,nxt
 assert len(loop)==len(graph);loop=np.array(loop);poly=xy[loop]
 if cross(poly,np.roll(poly,-1,axis=0)).sum()<0:loop=loop[::-1];poly=poly[::-1]
 # Inclusive segment intersection catches crossings, collinear overlap and touches.
 for i,a in enumerate(poly):
  b=poly[(i+1)%len(poly)];js=np.arange(i+2,len(poly));js=js[~((i==0)&(js==len(poly)-1))];c=poly[js];e=poly[(js+1)%len(poly)];bounds=np.all(np.maximum(np.minimum(a,b),np.minimum(c,e))<=np.minimum(np.maximum(a,b),np.maximum(c,e)),axis=1);hits=bounds&(cross(b-a,c-a)*cross(b-a,e-a)<=0)&(cross(e-c,a-c)*cross(e-c,b-c)<=0);assert not hits.any(),(name,i,js[hits].tolist())
 centre=poly.mean(0)
 def inside_distance(points):
  inside=np.zeros(len(points),bool);distance=np.full(len(points),np.inf)
  for a,b in zip(poly,np.roll(poly,-1,axis=0)):
   edge=b-a;t=np.clip(((points-a)*edge).sum(1)/(edge@edge),0,1);distance=np.minimum(distance,np.linalg.norm(points-a-t[:,None]*edge,axis=1))
   if a[1]!=b[1]:inside^=((a[1]>points[:,1])!=(b[1]>points[:,1]))&(points[:,0]<(b[0]-a[0])*(points[:,1]-a[1])/(b[1]-a[1])+a[0])
  return inside,distance
 columns=np.arange(poly[:,0].min()+.06,poly[:,0].max(),.12);levels=[]
 for bed in q['beds']:
  if bed['upper']<q['boundary48']['z_min']-1 or bed['lower']>q['boundary48']['z_max']+1:continue
  knots=[0,bed['lower_shoulder'],bed['upper_shoulder'],1]
  for a,b in zip(knots[:-1],knots[1:]):
   count=max(1,int(np.ceil((b-a)*(bed['upper']-bed['lower'])/.14)));levels.extend(bed['lower']+(a+(b-a)*np.arange(count)/count)*(bed['upper']-bed['lower']))
 levels=np.unique(levels);Y=np.broadcast_to(columns[:,None],(len(columns),len(levels))).copy();T=np.broadcast_to(levels,Y.shape);Z=T.copy()
 for i in range(12):Z=T-.026*(Y-188)-.30*np.sin((Y-169)*.21)-.11*np.sin(Y*.71)-.13*field['noise'](Y/4,Z/9,17)
 flat=np.stack([Y,Z],axis=2).reshape(-1,2);inside,dist=inside_distance(flat);keep=inside&(dist>.075);gid=np.full(len(flat),-1,np.int32);gid[keep]=np.arange(len(loop),len(loop)+keep.sum());gi=gid.reshape(Y.shape);points=np.vstack([poly,flat[keep]]);edges=[]
 for aa,bb in [(gi[:-1,:],gi[1:,:]),(gi[:,:-1],gi[:,1:])]:
  pairs=np.c_[aa.ravel(),bb.ravel()];pairs=pairs[np.all(pairs>=0,axis=1)];valid,dd=inside_distance(points[pairs].mean(1));edges.extend(pairs[valid&(dd>.04)].tolist())
 write('remesh-'+name+'-progress.json',dict(stage='CDT',boundary=len(loop),points=len(points),constraints=len(edges)))
 out=delaunay_2d_cdt([Vector(p-centre) for p in points],edges,[list(range(len(loop)))],1,1e-9,True);ov,_,of,ancestry,_,_=out;coords=np.array([tuple(p) for p in ov])+centre;nf=np.array(of,np.int32);mapping=np.full(len(ov),-1,np.int32);preserved=set()
 for i,ids in enumerate(ancestry):
  assert len(ids)<=1,ids
  if ids and ids[0]<len(loop):mapping[i]=loop[ids[0]];coords[i]=poly[ids[0]];preserved.add(ids[0])
 assert len(preserved)==len(loop)
 used,inv=np.unique(sf,return_inverse=True);tree=BVHTree.FromPolygons([Vector((p[0]-centre[0],p[1]-centre[1],0)) for p in xy[used]],inv.reshape(-1,3).tolist(),all_triangles=True);new=np.flatnonzero(mapping<0);newxy=coords[new];parents=[];weights=[]
 for point in newxy:
  p=Vector((point[0]-centre[0],point[1]-centre[1],1));loc,_,index,distance=tree.ray_cast(p,Vector((0,0,-1)),2)
  if loc is None:loc,_,index,distance=tree.find_nearest(Vector((p.x,p.y,0)));assert loc is not None and distance<=2e-5,(point,distance)
  a,b,c=xy[sf[index]];den=cross(b-a,c-a);u=cross(point-a,c-a)/den;w=cross(b-a,point-a)/den;parents.append(selected[index]);weights.append([1-u-w,u,w])
 parents=np.array(parents);weights=np.array(weights);assert weights.min()>-1e-3
 back47=runpy.run_path(str(H/'backing.py'))['for_source47'](name,d);assert np.all(np.isfinite(back47[f[parents]]));backing=np.einsum('ij,ijk->ik',weights,back47[f[parents]]);old=np.einsum('ij,ijk->ik',weights,v[f[parents]]);backing[:,1]=-newxy[:,0];backing[:,2]=newxy[:,1];desired=backing[:,0]+field['field'](q,backing,'fractured');_,distance=inside_distance(newxy);blend=field['smooth'](.02,q['boundary48']['boundary_blend_m'],distance);positions=np.c_[old[:,0]+(desired-old[:,0])*blend,-newxy[:,0],newxy[:,1]].astype(np.float32);nv=np.vstack([v,positions]);mapping[new]=np.arange(len(v),len(nv));newfaces=mapping[nf]
 newproj=cross(np.c_[-nv[:,1],nv[:,2]][newfaces[:,1]]-np.c_[-nv[:,1],nv[:,2]][newfaces[:,0]],np.c_[-nv[:,1],nv[:,2]][newfaces[:,2]]-np.c_[-nv[:,1],nv[:,2]][newfaces[:,0]]);assert np.all(newproj>0),float(newproj.min())
 ne,nc=np.unique(np.sort(np.r_[newfaces[:,[0,1]],newfaces[:,[1,2]],newfaces[:,[2,0]]],axis=1),axis=0,return_counts=True);assert nc.max()==2 and {tuple(x) for x in ne[nc==1]}=={tuple(x) for x in boundary}
 resultfaces=np.vstack([f[~mask],newfaces]);xyz=nv[newfaces].astype(float);area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2;assert area.min()>0
 # Source triangles have -X normals, matching positive (-Y,Z) chart winding.
 normals,normalproof=runpy.run_path(str(H/'bounded-normals.py'))['compute'](nv,newfaces);targets=np.concatenate([d['corner_normals_blender'][~mask],normals]);o=bpy.data.objects[name];previous=o.data;mesh=bpy.data.meshes.new(name+'_Boundary48Study');mesh.from_pydata(nv.tolist(),[],resultfaces.tolist());mesh.update();smooth=np.r_[np.array([p.use_smooth for p in previous.polygons])[~mask],np.ones(len(newfaces),bool)];mesh.polygons.foreach_set('use_smooth',smooth);sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in previous.edges};sharp,fanproof=runpy.run_path(str(H/'explicit-fans.py'))['edges'](resultfaces,targets,sharp);mesh.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in mesh.edges]));mesh.update();mesh.normals_split_custom_set(targets.reshape(-1,3).tolist());mesh.update();o.data=mesh
 np.savez_compressed(H/('remesh-'+name+'.npz'),vertices=nv,triangles=resultfaces,selected_old_faces=selected,new_faces=newfaces,new_vertex_source_faces=parents,new_vertex_barycentric=weights,boundary_vertices=loop,intended_corner_normals=targets)
 record=dict(name=name,removed_faces=len(selected),new_faces=len(newfaces),new_vertices=len(new),total_faces=len(resultfaces),old_vertices_exact=True,boundary_edges_exact=True,positive_projected_faces=True,inclusive_boundary_intersections=0,minimum_new_area_m2=float(area.min()),maximum_deviation_from47_interpolant_m=float(np.abs(positions[:,0]-old[:,0]).max()),source_sha256=sha(SOURCE),closed_native_accepted=False,normal_fan_proof=normalproof)
 write('remesh-'+name+'.json',record);return record
def run():
 q=json.loads((H/'config.json').read_text());assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)=='f741542402e94356b694761280c7d5ede184ffa5523d89acdec233413a3417a0';assert len(bpy.data.objects)==840;records=[];images=[]
 try:
  field=runpy.run_path(str(H/'surface-field.py'))
  for sector in ('04','05'):records.append(build('SM_Island02_Sector_'+sector,q,field))
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('LayerStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('LayerStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('LayerStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('LayerStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for view,pos,aim in [('focus',(39.54356384277344,-170.6376495361328,14.90040168762207),(46.04356384277344,-174.1376495361328,17.30040168762207)),('detail',(30,-174,10),(55,-189,21)),('context',(0,-160,9),(49,-194,19))]:
   target=H/f'remesh-{view}.png';assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(path=str(target),sha256=sha(target)))
 finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty;r=dict(result='EXPANDED_BOUNDARY48_STUDY_RESTORED',pid=os.getpid(),records=records,images=images,source_unchanged=True,native_accepted=False);write('remesh-study.json',r);return r
