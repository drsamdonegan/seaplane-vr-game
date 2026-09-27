"""Blender MCP authoring for terrain-attached outer-coast limestone buttresses."""
from pathlib import Path
import bpy,json,gzip,hashlib,os,math
import numpy as np
from mathutils import Matrix,Vector,Quaternion,Euler
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-wooded-relief-v001');T=H.with_name('home-rim-geology-v001');Q=H.with_name('home-canopy-composition-v002')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def owned():assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
def inspect():
 owned();s=read(P/'source-manifest.json');path=Path(s['source']);assert sha(path)==s['sha256'];bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False);rows=[]
 for name,file in [(s['mesh'],P/'geometry02.npz'),('HomeRimJoin_Coast_02',T/'coast-geometry17.npz')]:
  o=bpy.data.objects[name];d=np.load(file);v=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',v.ravel());assert np.array_equal(v,d['vertices'].astype(np.float32)),(name,float(abs(v-d['vertices']).max()));rows.append(dict(object=name,vertices=len(v),triangles=len(d['triangles']),matrix_world=[list(r) for r in o.matrix_world],bounds=[v.min(0).tolist(),v.max(0).tolist()],geometry_file=str(file),geometry_sha256=sha(file)))
 r=dict(result='H227_AND_COAST_SOURCE_INSPECTED',source=str(path),sha256=sha(path),objects=len(bpy.data.objects),meshes=rows);(H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def survey():
 owned();trees=[]
 for name,file in [('upper',P/'geometry02.npz'),('coast',T/'coast-geometry17.npz')]:
  d=np.load(file);v=d['vertices'].copy();v[:,1]*=-1;trees.append((name,BVHTree.FromPolygons(v.tolist(),d['triangles'].tolist(),all_triangles=True)))
 rows=[]
 for angle in [12,19,27,35,44,54,65,72]:
  a=math.radians(angle);direction=Vector((math.cos(a),-math.sin(a),0));centre=Vector((0,-195.25,0));samples=[]
  for z in [1,8,16,25,32,40]:
   start=centre+direction*400;start.z=z;hits=[]
   for key,b in trees:
    hit=b.ray_cast(start,-direction,350)
    if hit[0] is not None:hits.append(dict(key=key,point_m=list(hit[0]),normal=list(hit[1]),distance=float(hit[3])))
   if hits:samples.append(dict(z=z,**min(hits,key=lambda r:r['distance'])))
  rows.append(dict(angle=angle,samples=samples))
 (H/'coast-survey.json').write_text(json.dumps(rows,indent=2));return rows
def author():
 owned();inspection=read(H/'source-inspection.json');assert Path(bpy.data.filepath).resolve()==Path(inspection['source']).resolve() and sha(Path(inspection['source']))==inspection['sha256'];cfg=read(H/'composition02.json');survey={r['angle']:r for r in read(H/'coast-survey.json')};assets=read(Q/'scanned-outcrop-assets.json');rocks=[];meshes={};hashes={};bvh=[]
 for row in cfg['rocks']:
  sample=next(p for p in survey[row['angle']]['samples'] if p['z']==16);point=np.array(sample['point_m']);angle=math.radians(row['angle']);direction=np.array([math.cos(angle),-math.sin(angle)]);tangent=np.array([math.sin(angle),math.cos(angle)]);xy=point[:2]+direction*row['radial_offset_m']+tangent*row['tangent_offset_m'];meta=assets[row['asset_index']-4];path=Q/meta['file'];assert sha(path)==meta['sha256'];data=json.loads(gzip.decompress(path.read_bytes()))['sections'][0];v=np.array(data['vertices'])*.01;f=np.array(data['triangles']).reshape(-1,3);lo=v.min(0);hi=v.max(0);scale=np.array(row['size_m'])/(hi-lo);offset=(lo+hi)*.5;rot=np.array(Euler((math.radians(row['tilt_deg'][0]),math.radians(row['tilt_deg'][1]),-angle+math.radians(row['tilt_deg'][2])),'XYZ').to_matrix());relative=((v-offset)*scale)@rot.T;translation=np.r_[xy,row['base_m']-relative[:,2].min()]-rot@(offset*scale);wv=(v*scale)@rot.T+translation;q=Matrix(rot.tolist()).to_quaternion();pose=(translation*100).tolist()+[q.x,q.y,q.z,q.w]+scale.tolist();rock=dict(row,mesh=meta['mesh'],material=cfg['material'],native_transform=pose,world_bounds_m=[wv.min(0).tolist(),wv.max(0).tolist()],anchor=sample,mesh_triangles=len(f));rocks.append(rock);tree=BVHTree.FromPolygons(wv.tolist(),f.tolist(),all_triangles=True);bvh.append((rock,tree));meshes[meta['mesh']]=dict(vertices=v,triangles=f,normals=np.array(data['normals']),uvs=np.array(data['uvs']))
  for key in [meta['mesh'],cfg['material']]:
   p=R/'unreal/SeaplaneVR/Content'/(key[6:].split('.')[0]+'.uasset');hashes[key]=dict(file=str(p),sha256=sha(p))
 # Inspect every nearby vegetation instance against the added source geometry.
 world=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));nearby=[];intersections=[]
 for ap,a in world['actors'].items():
  for cp,c in a['components'].items():
   if not c.get('instance_local_transforms') or not c.get('mesh'):continue
   tr=c['world_transform'];cm=Matrix.LocRotScale(Vector([x*.01 for x in tr[:3]]),Quaternion((tr[6],*tr[3:6])),Vector(tr[7:]))
   for i,t in enumerate(c['instance_local_transforms']):
    p=cm@Vector([x*.01 for x in t[:3]])
    for rock,tree in bvh:
     lo,hi=rock['world_bounds_m']
     if not (lo[0]-2<p.x<hi[0]+2 and lo[1]-2<p.y<hi[1]+2):continue
     hits=[tree.ray_cast(Vector((p.x+dx,p.y+dy,100)),Vector((0,0,-1)),120)[0] for dx,dy in [(0,0),(-1,0),(1,0),(0,-1),(0,1)]];height=max([h.z for h in hits if h is not None],default=-100);r=dict(component=cp,index=i,rock=rock['name'],root_m=list(p),rock_height_m=height);nearby.append(r)
     if height>p.z+.6:intersections.append(r)
 proposal=dict(result='COAST_BUTTRESS_SOURCE_PROPOSAL',rocks=rocks,assets=hashes,nearby_vegetation=nearby,vegetation_intersections=intersections,terrain_unchanged=True,vegetation_unchanged=True,world_sha256=sha(H/'world-baseline.json.gz'),native_review_pending=True);(H/'proposal02.json').write_text(json.dumps(proposal,indent=2));assert not intersections,('Vegetation intersections',len(intersections))
 bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);collection=bpy.data.collections.new('HomeCoastButtresses02');bpy.context.scene.collection.children.link(collection);reflect=Matrix.Diagonal((1,-1,1,1));contacts=[]
 for row,tree in bvh:
  d=meshes[row['mesh']];v=d['vertices'].copy();v[:,1]*=-1;f=d['triangles'][:,::-1];m=bpy.data.meshes.new(row['name']);m.from_pydata(v.tolist(),[],f.tolist());m.update();o=bpy.data.objects.new(row['name'],m);collection.objects.link(o);p=row['native_transform'];o.matrix_world=reflect@Matrix.LocRotScale(Vector([x*.01 for x in p[:3]]),Quaternion((p[6],*p[3:6])),Vector(p[7:]))@reflect;o['native_asset']=row['mesh'];o['native_material']=row['material'];o['native_transform']=json.dumps(p);m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));n=d['normals'].copy();n[:,1]*=-1;m.normals_split_custom_set_from_vertices(n.tolist());uv=m.uv_layers.new(name='SourceUV');ids=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',ids);uv.data.foreach_set('uv',d['uvs'][ids].ravel())
  lo,hi=np.array(row['world_bounds_m']);centre=(lo+hi)*.5
  for dx in [-.3,-.15,0,.15,.3]:
   for dy in [-.3,-.15,0,.15,.3]:
    x,y=centre[:2]+(hi-lo)[:2]*[dx,dy];hit=tree.ray_cast(Vector((x,y,100)),Vector((0,0,-1)),120)[0]
    if hit is not None:contacts.append(dict(rock=row['name'],expected_cm=(np.array(hit)*100).tolist()))
 (H/'rock-contact-rays.json').write_text(json.dumps(contacts,indent=2));text=bpy.data.texts.new('H228_CoastButtressPlacement.json');text.write(json.dumps(proposal,sort_keys=True));bpy.context.scene['scope']=cfg['intent'];bpy.context.scene['proposal_sha256']=sha(H/'proposal02.json');bpy.context.preferences.filepaths.save_version=0;out=H/'HomeCoastButtresses02.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==len(rocks) and json.loads(bpy.data.texts['H228_CoastButtressPlacement.json'].as_string())==proposal;r=dict(result='COAST_BUTTRESSES_SAVED_REOPENED',source=str(out),sha256=digest,proposal_sha256=sha(H/'proposal02.json'),assets=hashes,rocks=len(rocks),nearby_vegetation=len(nearby),vegetation_intersections=0,native_visual_review_pending=True);(H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
def close():
 owned();s=read(H/'source-manifest.json');assert Path(bpy.data.filepath).resolve()==Path(s['source']).resolve() and sha(Path(s['source']))==s['sha256'];r=dict(pid=os.getpid(),source=s['source'],sha256=s['sha256'],dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(r,indent=2));return r
