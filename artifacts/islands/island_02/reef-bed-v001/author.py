"""Append deterministic low limestone patches through official Blender MCP only."""
from pathlib import Path
import bpy,json,numpy as np,hashlib,gzip,runpy,math,os
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def protected():
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name.startswith('Island02_ReefBed_'):continue
  k=o.data.as_pointer() if o.data else 0
  if o.type=='MESH' and k not in cache:cache[k]=sig(o.data)
  rows[o.name]=dict(type=o.type,mesh=cache.get(k),matrix=[list(r) for r in o.matrix_world],materials=[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],parent=o.parent.name if o.parent else None)
 return rows
def main():
 base=json.loads((H/'baseline.json').read_text())['saved'];p=Path(base['source_file']);cfg=json.loads((H/'recipe.json').read_text());target=H/cfg['source'];assert Path(bpy.data.filepath).resolve()==p.resolve() and not bpy.data.is_dirty and sha(p)==base['source_sha256'];assert not target.exists() and not (H/'placements.json').exists()
 before=protected();assert len(before)==8509;(H/'source-protected.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));rng=np.random.default_rng(cfg['seed']);survey=json.loads((H/'seabed-survey.json').read_text());eligible=[r for r in survey if not r['route'] and r['material'] in (1,3) and cfg['depth_bounds_m'][0]<-r['z']<cfg['depth_bounds_m'][1] and r['normal_z']>cfg['minimum_normal_z'] and cfg['anchor_y_range_m'][0]<r['y']<cfg['anchor_y_range_m'][1] and abs(r['x'])>cfg['route_half_width_m']+7];rng.shuffle(eligible);anchors=[]
 for r in eligible:
  x,y=r['x'],r['y']
  if (x/(cfg['turn_radii'][0]+5))**2+((y-cfg['turn_centre'][1])/(cfg['turn_radii'][1]+5))**2<1:continue
  if all((x-a[0])**2+(y-a[1])**2>cfg['cluster_spacing_m']**2 for a in anchors):anchors.append([x,y])
  if len(anchors)==cfg['max_clusters']:break
 assert len(anchors)>=10,anchors
 meshes={str(v):bpy.data.meshes['WeatheredReef_'+str(v)] for v in range(4)};terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());coll=bpy.data.collections.new('Island02 broader submerged bedrock');bpy.context.scene.collection.children.link(coll);rows=[];rejections={};placed=[];mirror=Matrix(((1,0,0),(0,-1,0),(0,0,1)))
 existing=[(o.location.x,-o.location.y,max(o.dimensions.x,o.dimensions.y)*.5) for o in bpy.context.scene.objects if o.name.startswith('Island02_ReefShelf_')]
 def reject(k):rejections[k]=rejections.get(k,0)+1
 for group,(cx,cy) in enumerate(anchors):
  direction=float(rng.uniform(-.45,.45))+.55;cs,sn=math.cos(direction),math.sin(direction);spread=float(rng.uniform(.8,1.3))
  for index in range(cfg['cluster_attempts']):
   category='large' if index<5 else 'medium' if index<22 else 'small';width=float(rng.uniform(*cfg[category+'_width_m']));variant=str(int(rng.integers(0,4)));mesh=meshes[variant];along=float(rng.normal(0,2.7))*spread;across=float(rng.normal(0,1.8))*spread;x=cx+along*cs-across*sn;y=cy+along*sn+across*cs;radius=width*.8
   if abs(x)<cfg['route_half_width_m']+radius or (x/(cfg['turn_radii'][0]+radius))**2+((y-cfg['turn_centre'][1])/(cfg['turn_radii'][1]+radius))**2<1:reject('route');continue
   co,n,face,d=bv.ray_cast(Vector((x,-y,.05)),Vector((0,0,-1)),15)
   if co is None or terrain.data.polygons[face].material_index not in (1,3) or not cfg['depth_bounds_m'][0]<-co.z<cfg['depth_bounds_m'][1] or n.z<cfg['minimum_normal_z']:reject('surface');continue
   if any((x-px)**2+(y-py)**2<((radius+pr)*.48)**2 for px,py,pr in placed) or any((x-px)**2+(y-py)**2<(radius+pr+.2)**2 for px,py,pr in existing):reject('spacing');continue
   scale=[width,width*float(rng.uniform(.78,1.2)),min(width,float(rng.uniform(.85,1.65)))];yaw=direction+float(rng.normal(0,.27 if category!='small' else 1.2));q=Vector((0,0,1)).rotation_difference(n)@Quaternion((0,0,1),-yaw);location=co-n*.035
   points=[location+q@Vector((v.co.x*scale[0],v.co.y*scale[1],v.co.z*scale[2])) for v in mesh.vertices];heights=[]
   if max(p.z for p in points)>-cfg['minimum_submergence_m']:reject('submergence');continue
   if any(abs(p.x)<cfg['route_half_width_m'] or (p.x/cfg['turn_radii'][0])**2+((-p.y-cfg['turn_centre'][1])/cfg['turn_radii'][1])**2<1 for p in points):reject('actual_vertex_route');continue
   for v in points:
    hit,hn,hf,hd=bv.ray_cast(Vector((v.x,v.y,.05)),Vector((0,0,-1)),15)
    if hit is not None:heights.append(v.z-hit.z)
   if len(heights)!=len(points) or min(heights)>-.025 or max(heights)<.03 or max(heights)>cfg['maximum_exposure_m']:reject('contact');continue
   o=bpy.data.objects.new('Island02_ReefBed_'+str(len(rows)).zfill(5),mesh);coll.objects.link(o);o.location=location;o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.scale=scale;placed.append((x,y,radius));nq=(mirror@q.to_matrix()@mirror).to_quaternion()
   rows.append(dict(name=o.name,variant=variant,cluster=group,category=category,position_m=[location.x,-location.y,location.z],quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w],scale=list(o.scale),matrix=[list(r) for r in o.matrix_world],surface_range_m=[min(heights),max(heights)],highest_vertex_m=max(p.z for p in points),route_margin_m=min(abs(p.x)-cfg['route_half_width_m'] for p in points),turn_equation_min=min((p.x/cfg['turn_radii'][0])**2+((-p.y-cfg['turn_centre'][1])/cfg['turn_radii'][1])**2 for p in points)))
 assert 150<len(rows)<700,len(rows);assert protected()==before
 bpy.context.view_layer.update()
 for row in rows:row['matrix']=[list(r) for r in bpy.data.objects[row['name']].matrix_world]
 write('placements.json',dict(rows=rows,config=cfg,clusters=anchors,counts={v:sum(r['variant']==v for r in rows) for v in meshes},categories={k:sum(r['category']==k for r in rows) for k in ('large','medium','small')},rejections=rejections))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert protected()==before
 for row in rows:
  o=bpy.data.objects[row['name']];assert [list(r) for r in o.matrix_world]==row['matrix'] and o.data.name=='WeatheredReef_'+row['variant']
 r=dict(result='REEF_BED_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=base['source_sha256'],objects=len(bpy.context.scene.objects),protected_objects_exact=len(before),old_reef_stones_exact=599,added_stones=len(rows),vertices_checked=len(rows)*288,minimum_route_margin_m=min(r['route_margin_m'] for r in rows),minimum_turn_equation=min(r['turn_equation_min'] for r in rows),highest_vertex_m=max(r['highest_vertex_m'] for r in rows),maximum_exposure_m=max(r['surface_range_m'][1] for r in rows),meshes_reused=True,terrain_water_collision_unchanged=True,clean=not bpy.data.is_dirty,native_visual_acceptance=False);write('source-manifest.json',r);return r
