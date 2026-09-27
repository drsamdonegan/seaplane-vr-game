"""Blender MCP: fit retained shrub assets and persist a placement layer on H230 source."""
from pathlib import Path
import bpy,json,gzip,numpy as np,hashlib,os,math,runpy
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def owned():assert os.getpid()==read(H/'blender-owner.json')['pid'] and not (H/'native-slot-release.json').exists()
def fingerprint(o):
 r=dict(type=o.type,matrix=[list(x) for x in o.matrix_world],parent=o.parent.name if o.parent else None)
 if o.type=='MESH':
  a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);r.update(vertices=hashlib.sha256(a.tobytes()).hexdigest(),faces=len(o.data.polygons),materials=[m.name if m else None for m in o.data.materials])
 return r
def inspect():
 owned();assert not bpy.data.is_dirty;p=read(H/'proposal02.json');source=Path(p['source']);assert sha(source)==p['source_sha256'];bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 r=dict(result='H230_SOURCE_INSPECTED',source=str(source),sha256=sha(source),objects={o.name:fingerprint(o) for o in bpy.data.objects});(H/'source02-inspection.json').write_text(json.dumps(r,indent=2));return dict(result=r['result'],objects=len(r['objects']))
def author():
 owned();assert not bpy.data.is_dirty;p=read(H/'proposal02.json');assert Path(bpy.data.filepath).resolve()==Path(p['source']).resolve();out=H/'HomeForestEdge02.blend';assert not out.exists();d=np.load(p['ground_file']);assert sha(Path(p['ground_file']))==p['ground_sha256'];v=d['vertices'].copy();v[:,1]*=-1;f=d['triangles'];ground=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);cache={};rects=read(H.with_name('home-root-natural-v001')/'config.json')['ground_uv_rects'];references={}
 for variant,g in enumerate(p['groups']):
  info=p['mesh_info'][g['mesh']];file=H/info['geometry_file'];assert sha(file)==info['geometry_sha256'];raw=json.loads(gzip.decompress(file.read_bytes()));points=[];counts=[]
  for lod in raw['lods']:
   count=0
   for section in lod['sections']:
    q=np.array(section['vertices']);t=np.array(section['triangles']).reshape(-1,3);uv=np.array(section['uvs']);mid=uv[t].mean(1);mask=np.zeros(len(t),bool)
    for x0,y0,x1,y1 in rects:mask|=(mid[:,0]>=x0)&(mid[:,0]<=x1)&(mid[:,1]>=y0)&(mid[:,1]<=y1)
    mask&=q[t,2].max(1)<45;chosen=t[mask];count+=len(chosen)
    if len(chosen):points.extend([q[np.unique(chosen)],q[chosen].mean(1),q[chosen[:,[0,1]]].mean(1),q[chosen[:,[1,2]]].mean(1),q[chosen[:,[2,0]]].mean(1)])
   counts.append(dict(lod=lod['lod'],ground_triangles=count));assert count>0
  base=np.unique(np.round(np.concatenate(points),5),axis=0);cache[variant]=base;info['ground_chart_checks']=counts;info['ground_samples']=len(base)
  for asset,row in info['references'].items():assert sha(Path(row['file']))==row['sha256'];references[asset]=row
 accepted=[];failed=[]
 for item in p['items']:
  x,y=item['source_xy_m'];a=math.radians(item['yaw_deg']);rotation=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);base=cache[item['variant']];points=(base*np.array(item['scale']))@rotation.T;points[:,:2]+=np.array([x,-y])*100;hits=[]
  for point in points:
   hit=ground.ray_cast(Vector((point[0]/100,point[1]/100,150)),Vector((0,0,-1)),160)
   if hit[0] is None or int(d['material_indices'][hit[2]])!=0:break
   hits.append(float(hit[0].z*100))
  if len(hits)!=len(points):failed.append(dict(item,reason='Incomplete soil support across sampled ground charts'));continue
  hits=np.array(hits);height=float(np.min(hits-points[:,2])-3);residual=points[:,2]+height-hits;variation=float(hits.max()-hits.min())
  if variation>95:failed.append(dict(item,reason='Too much ground variation for a low shrub',variation_cm=variation));continue
  pose=[x*100,-y*100,height,0.,0.,math.sin(a/2),math.cos(a/2),*item['scale']];row=dict(item,transform=pose,ground_fit=dict(samples=len(points),maximum_clearance_cm=float(residual.max()),minimum_clearance_cm=float(residual.min()),ground_variation_cm=variation),support_points=[dict(xy_cm=points[k,:2].tolist(),source_ground_cm=float(hits[k])) for k in np.linspace(0,len(points)-1,min(12,len(points)),dtype=int)]);accepted.append(row)
 assert len(accepted)>=60,(len(accepted),failed)
 before=read(H/'source02-inspection.json')['objects'];assert {o.name:fingerprint(o) for o in bpy.data.objects}==before
 reflect=Matrix.Diagonal((1,-1,1,1));parent=bpy.data.objects.new('H231_ForestEdge02',None);bpy.context.scene.collection.objects.link(parent);parent['scope']='Placement-only reuse of inspected compact island shrubs; original environment objects remain unchanged.'
 for row in accepted:
  pose=row['transform'];o=bpy.data.objects.new(row['name'],None);bpy.context.scene.collection.objects.link(o);o.parent=parent;o.matrix_world=reflect@Matrix.LocRotScale(Vector(np.array(pose[:3])*.01),Quaternion((pose[6],*pose[3:6])),Vector(pose[7:]))@reflect;o.empty_display_type='CONE';o.empty_display_size=.8;o['native_transform']=json.dumps(pose);o['native_mesh']=p['groups'][row['variant']]['mesh'];o['native_custom_data']=json.dumps(row['custom_data'])
 result=dict(p,result='SOURCE_FITTED_FOREST_EDGE_PLACEMENT',items=accepted,failed=failed,ground_fit_pending=False,native_visual_acceptance=False,referenced_assets=references);(H/'placement02.json').write_text(json.dumps(result,indent=2)+'\n');text=bpy.data.texts.new('H231_ForestEdge02.json');text.write(json.dumps(result,sort_keys=True));bpy.context.scene['H231_placement_sha256']=sha(H/'placement02.json');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and json.loads(bpy.data.texts['H231_ForestEdge02.json'].as_string())==result
 assert {k:fingerprint(bpy.data.objects[k]) for k in before}==before
 manifest=dict(result='FOREST_EDGE_SOURCE_SAVED_REOPENED',source=str(out),sha256=digest,parent_source=p['source'],parent_sha256=p['source_sha256'],placement_sha256=sha(H/'placement02.json'),shrubs=len(accepted),omitted=len(failed),previous_objects_exact=len(before),referenced_assets=references,native_visual_acceptance=False);(H/'source02-manifest.json').write_text(json.dumps(manifest,indent=2));return dict(result=manifest['result'],shrubs=len(accepted),failed=len(failed),source_sha256=digest)
def close():
 owned();r=read(H/'source02-manifest.json');assert not bpy.data.is_dirty and sha(Path(r['source']))==r['sha256'];out=dict(pid=os.getpid(),source=r['source'],sha256=r['sha256'],dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(out,indent=2));return out
