"""Blender MCP: compress oversized left cliff shelves across all connected faces."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,math
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCES=[
 ('artifacts/environment/continuation/cliff-mass-v54/CliffMass.blend','SM_CliffMass_EntranceUpper_Support','ab48fb643b08b31fcc9870aeaab4e41c18f12c41f92f758ebb8053847d7254f3'),
 ('artifacts/environment/flat-lighting-v1/plateau/FlatLighting.blend','SM_LM_Flat_Plateau_L','f71ccd2860c4e1b6dc338105b1d28ac34e99c8e0e725a605a4cf6cd105db4252'),
 ('artifacts/environment/outer-cliff-lighting-v1/nav/OuterCliffLighting.blend','SM_LM_OuterCliff_F_L_Above','69aafae7e436cc17c00bc7471976fba7d98e1fa28934b5e1ee9fcc2f6d9ab5e5'),
 ('artifacts/environment/cliff-mass-v27/CliffMass.blend','SM_CliffMass_Cave_L','4cb6a0c9df9822f38ca9f3470dda2d79b0af474cb3f4bbc52b7ab588dfd2c77b')]

def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)

def main(revision=62):
 assert revision in [62,63,65] and not bpy.data.is_dirty
 out=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}';assert not out.exists()
 originals=[]
 for path,name,want in SOURCES:
  assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==want
  with bpy.data.libraries.load(str(ROOT/path),link=False) as (src,dst):dst.objects=[name]
  obj=dst.objects[0];bpy.context.scene.collection.objects.link(obj);originals.append(obj)
  assert np.max(np.abs(np.asarray(obj.matrix_world)-np.eye(4)))<1e-8
 xs=np.arange(-345,-59.9,1.);fits=[];valid=[]
 for x in xs:
  samples=[]
  for z in np.arange(2,44,.5):
   hits=[]
   for obj in originals:
    hit,p,_,_=obj.ray_cast(Vector((float(x),-470,float(z))),Vector((0,1,0)),distance=260)
    if hit:hits.append(p.y)
   if hits:samples.append((z,min(hits)))
  if len(samples)>20:
   a=np.array(samples);fits.append(np.polyfit(a[:,0],a[:,1],1));valid.append(x)
 assert len(valid)>200
 fits=np.array(fits);fitted=np.stack([np.interp(xs,valid,fits[:,i]) for i in range(2)],axis=1)
 k=np.arange(-12,13);k=np.exp(-.5*(k/4)**2);k/=k.sum()
 for i in range(2):fitted[:,i]=np.convolve(np.pad(fitted[:,i],12,mode='edge'),k,mode='valid')
 scanfile=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
 with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
 bpy.context.scene.collection.objects.link(dst.objects[0]);sx,sz,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
 for axis in [0,1]:field=np.apply_along_axis(lambda a:np.convolve(np.pad(a,2,mode='edge'),[.08,.24,.36,.24,.08],mode='valid'),axis,field)
 def relief(x,z):
  u=((x*.7/.7+23+.12*z-sx[0])/(sx[-1]-sx[0]))%2;u=np.minimum(u,2-u)
  v=((z/.7-sz[0])/(sz[-1]-sz[0]))%2;v=np.minimum(v,2-v)
  a=u*(len(sx)-1);b=v*(len(sz)-1);i=np.minimum(a.astype(int),len(sx)-2);j=np.minimum(b.astype(int),len(sz)-2);a-=i;b-=j
  return .5*((1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1]))
 def target(x,z):return np.interp(x,xs,fitted[:,0])*z+np.interp(x,xs,fitted[:,1])+relief(x,z)
 def deform(v):
  x,y,z=v.T;t=target(x,z);d=y-t
  # Strictly increasing in Y: narrow the deep shelves, return continuously to
  # unchanged inland/exterior surfaces outside the forty-metre band.
  compressed=d*(.18+.82*smooth((np.abs(d)-10)/30))
  if revision>=65:
   # Native64 exposed outward blades 20–30m ahead of the fitted wall.
   # Its symmetric falloff was protecting those extreme ledges. Keep the
   # inland return, but compress the entire observed outward range.
   compressed=np.where(d<0,d*(.08+.92*smooth((-d-35)/40)),compressed)
  weight=smooth((x+340)/25)*smooth((-65-x)/20)*smooth(z/4)*smooth((55-z)/10)
  result=v.copy();result[:,1]=y+weight*(compressed-d);return result
 rows=[];arrays={}
 for original in originals:
  original.name+=f'_Previous{revision}';obj=original.copy();obj.data=original.data.copy();obj.name=original.name.removesuffix(f'_Previous{revision}')+f'_Left{revision}';bpy.context.scene.collection.objects.link(obj);m=obj.data
  bm=bmesh.new();bm.from_mesh(m)
  for _ in range(4):
   if revision==62:
    edges=[e for e in bm.edges if e.calc_length()>.65 and any(-342<v.co.x<-63 and -420<v.co.y<-220 and -.5<v.co.z<56 for v in e.verts)]
   else:
    # Tessellate only the changing surface; retain the original far side and
    # roof density. Midpoint sampling includes long edges crossing the band.
    possible=[e for e in bm.edges if e.calc_length()>1.0]
    points=np.array([[e.verts[0].co[:],e.verts[1].co[:],((e.verts[0].co+e.verts[1].co)*.5)[:]] for e in possible]).reshape(-1,3)
    moved=np.max(np.linalg.norm(deform(points)-points,axis=1).reshape(-1,3),axis=1)>.015
    edges=[e for e,active in zip(possible,moved) if active]
   if not edges:break
   bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
  bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED');bm.to_mesh(m);bm.free();m.update()
  before=np.array([v.co[:] for v in m.vertices]);after=deform(before);ids=np.array([l.vertex_index for l in m.loops]);normals=np.array([n.vector[:] for n in m.corner_normals])
  derivatives=[]
  for axis in range(3):
   h=np.zeros_like(before);h[:,axis]=.01;derivatives.append((deform(before+h)[:,1]-deform(before-h)[:,1])/.02)
  dx,dy,dz=derivatives;assert dy.min()>(.075 if revision>=65 else .15),float(dy.min())
  ny=normals[:,1]/dy[ids];normals[:,0]-=dx[ids]*ny;normals[:,1]=ny;normals[:,2]-=dz[ids]*ny;normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-10)
  m.vertices.foreach_set('co',after.ravel())
  for name in ['custom_normal','sharp_edge']:
   if m.attributes.get(name):m.attributes.remove(m.attributes[name])
  for face in m.polygons:face.use_smooth=True
  m.update()
  if revision>=63:
   # The source62 isolated render proved that analytic normal transport
   # disagreed with the finite triangles, producing black shadow flecks.
   # Use the actual deformed surface normal where reshaped, blending to
   # the retained source shading only in the unchanged transition.
   geometric=np.array([n.vector[:] for n in m.corner_normals])
   blend=smooth(np.linalg.norm(after-before,axis=1)/.25)[ids,None]
   normals=normals*(1-blend)+geometric*blend
   normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-10)
  m.normals_split_custom_set(normals.tolist());m.update()
  assert all(face.area>1e-10 for face in m.polygons)
  assert np.array_equal(before[:,[0,2]],after[:,[0,2]])
  assert np.array_equal(before[before[:,2]<=0],after[before[:,2]<=0])
  delta=np.linalg.norm(after-before,axis=1)
  rows.append(dict(previous=original.name,candidate=obj.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers),changed_vertices=int(np.count_nonzero(delta>1e-7)),max_displacement_m=float(delta.max()),minimum_y_derivative=float(dy.min())))
  arrays[obj.name+'_before']=before;arrays[obj.name+'_after']=after
 keep={bpy.data.objects[row[k]] for row in rows for k in ['previous','candidate']}
 for obj in list(bpy.data.objects):
  if obj not in keep:bpy.data.objects.remove(obj,do_unlink=True)
 for im in bpy.data.images:
  if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
 out.mkdir(parents=True);np.savez_compressed(out/'shape-comparison.npz',xs=xs,fitted=fitted,scan_x=sx,scan_z=sz,scan_field=field,**arrays)
 result=dict(result='SOURCE_CANDIDATE',sources={p:h for p,_,h in SOURCES},meshes=rows,scan_missing_filled=missing,scope='Shared monotone compression of oversized left shelves across entrance, plateau, outer front and cave. XZ positions, all surfaces below water and distant sides remain fixed. Joins, tree contacts, visual and native collision review required.')
 (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'));return result

def reconcile(source_revision=63,revision=64):
 from mathutils.bvhtree import BVHTree
 source=ROOT/f'artifacts/environment/continuation/cliff-mass-v{source_revision}'
 out=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
 assert Path(bpy.data.filepath).resolve()==(source/'CliffMass.blend').resolve() and not bpy.data.is_dirty and not out.exists()
 manifest=json.loads((source/'manifest.json').read_text());data=dict(np.load(source/'shape-comparison.npz'));rows=manifest['meshes'];repairs=[]
 # Reconcile the finer boundary against each adjoining coarser triangle.
 # Plateau and outer front already agree exactly with each other.
 for src_index,target_index in [(0,1),(0,2),(3,0),(3,2)]:
  name,target=rows[src_index]['candidate'],rows[target_index]['candidate'];mesh=bpy.data.objects[name].data;tm=bpy.data.objects[target].data
  faces=np.array([p.vertices[:] for p in tm.polygons]);old=data[target+'_before'];new=np.array([v.co[:] for v in tm.vertices])
  tree=BVHTree.FromPolygons(old.tolist(),faces.tolist(),all_triangles=True);current=BVHTree.FromPolygons(new.tolist(),faces.tolist(),all_triangles=True)
  bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table();bm.verts.index_update();boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.free()
  vertices=np.array([v.co[:] for v in mesh.vertices]);normals=np.array([n.vector[:] for n in mesh.corner_normals])
  for i in boundary:
   p=data[name+'_before'][i]
   if np.linalg.norm(vertices[i]-p)<1e-6:continue
   hit,_,face,distance=tree.find_nearest(Vector(p))
   if distance>.001:continue
   _,_,_,gap=current.find_nearest(Vector(vertices[i]))
   if gap<.0001:continue
   ids=faces[face];a,b,c=old[ids];uv=np.linalg.lstsq(np.column_stack((b-a,c-a)),np.array(hit)-a,rcond=None)[0];weights=np.array([1-uv.sum(),uv[0],uv[1]])
   assert weights.min()>-.001 and weights.max()<1.001
   position=vertices[i].copy();position[1]=p[1]+weights@(new[ids,1]-old[ids,1])
   _,_,_,after_gap=current.find_nearest(Vector(position));assert after_gap<.001,(name,i,gap,after_gap)
   assert abs(position[1]-vertices[i,1])<.3
   mesh.vertices[i].co=position;repairs.append(dict(source=name,target=target,vertex=i,before_gap_m=gap,after_gap_m=after_gap,delta_y_m=float(position[1]-vertices[i,1])))
  mesh.update();mesh.normals_split_custom_set(normals.tolist());mesh.update();actual=np.array([v.co[:] for v in mesh.vertices]);assert np.array_equal(actual[:,[0,2]],vertices[:,[0,2]])
  data[name+'_after']=actual
 assert repairs
 for row in rows:
  for phase in ['previous','candidate']:
   old_name=row[phase];new_name=old_name.replace(str(source_revision),str(revision));bpy.data.objects[old_name].name=new_name;row[phase]=new_name
   if phase=='candidate':
    for key in ['before','after']:data[new_name+'_'+key]=data.pop(old_name+'_'+key)
 out.mkdir();np.savez_compressed(out/'shape-comparison.npz',**data)
 manifest.update(seam_source=str(source.relative_to(ROOT)),seam_source_sha256=hashlib.sha256((source/'CliffMass.blend').read_bytes()).hexdigest(),seam_repairs=repairs)
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
 return dict(result='SOURCE_SEAMS_RECONCILED',repairs=len(repairs),max_before_m=max(r['before_gap_m'] for r in repairs),max_after_m=max(r['after_gap_m'] for r in repairs))
