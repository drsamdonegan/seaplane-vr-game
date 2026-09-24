"""Blender MCP: replace oversized scan relief on the current02B wall."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,runpy
from mathutils import Vector,noise
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]
def smooth(t):
 t=float(np.clip(t,0,1));return t*t*(3-2*t)
def main(revision=60):
 assert revision in [60,61] and not bpy.data.is_dirty
 source=ROOT/'artifacts/environment/continuous-cliff-v10/ContinuousCliff.blend'
 assert hashlib.sha256(source.read_bytes()).hexdigest()=='07b300d9f487bb854e1236ff8a96aee9975f7968988e5a566b5e3646e817e87c'
 out=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}';assert not out.exists()
 bpy.ops.wm.open_mainfile(filepath=str(source));wall=bpy.data.objects['SM_ContinuousCliff_02B'];assert len(wall.data.polygons)==97039
 scanfile=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
 with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
 scan=dst.objects[0];bpy.context.scene.collection.objects.link(scan)
 xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
 # Filter the measured field to the final mesh sampling scale.
 for axis,sigma in [(0,1.1),(1,1.5)]:
  radius=math.ceil(3*sigma);k=np.arange(-radius,radius+1);k=np.exp(-.5*(k/sigma)**2);k/=k.sum()
  field=np.apply_along_axis(lambda a:np.convolve(np.pad(a,radius,mode='edge'),k,mode='valid'),axis,field)
 stations=[];fits=[]
 for angle in np.arange(-4,45,.25):
  a=math.radians(angle);rows=[]
  for z in np.arange(1,47,.5):
   hit,p,_,_=wall.ray_cast(Vector((0,100,float(z))),Vector((math.cos(a),math.sin(a),0)),distance=350)
   if hit:rows.append((z,math.hypot(p.x,p.y-100)))
  if len(rows)>20:
   q=np.asarray(rows);stations.append(angle);fits.append(np.polyfit(q[:,0],q[:,1],1))
 assert len(stations)>120
 stations=np.array(stations);fits=np.array(fits)
 # Suppress large blocks across azimuth as well as height, retaining the cove curve.
 k=np.arange(-12,13);k=np.exp(-.5*(k/5)**2);k/=k.sum()
 for col in range(2):fits[:,col]=np.convolve(np.pad(fits[:,col],12,mode='edge'),k,mode='valid')
 def sample(u,z):
  u+=.45*math.sin(z*.15);z+=.12*math.sin(u*.17)
  a=((u-xs[0])/(xs[-1]-xs[0]))%2;b=((z-zs[0])/(zs[-1]-zs[0]))%2
  a=min(a,2-a)*(len(xs)-1);b=min(b,2-b)*(len(zs)-1)
  i=min(int(a),len(xs)-2);j=min(int(b),len(zs)-2);x=a-i;y=b-j
  return (1-x)*((1-y)*field[i,j]+y*field[i,j+1])+x*((1-y)*field[i+1,j]+y*field[i+1,j+1])
 def relief(u,z):
  cell=math.floor(u/9);w=smooth(u/9-cell)
  def patch(n):
   h=(math.sin(n*127.1+31.7)*43758.5453)%1
   return sample(u/(.55 if revision==61 else 1)+h*31,z/(.55 if revision==61 else 1)+h*11)
  return patch(cell)*(1-w)+patch(cell+1)*w
 candidate=wall.copy();candidate.data=wall.data.copy();candidate.name='SM_PierLimestone_02B';bpy.context.scene.collection.objects.link(candidate);m=candidate.data
 bm=bmesh.new();bm.from_mesh(m)
 for _ in range(3):
  edges=[e for e in bm.edges if e.calc_length()>(.3 if revision==61 else .4) and all(-.2<v.co.z<45 for v in e.verts)]
  if not edges:break
  bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
 # Partial edge subdivision leaves collinear ngon corners; a centre fan avoids
 # zero-area ears while retaining those shared edge vertices and their UVs.
 bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED');bm.verts.ensure_lookup_table();bm.verts.index_update();boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.to_mesh(m);bm.free()
 before=np.array([v.co[:] for v in m.vertices]);after=before.copy();weights=np.zeros(len(before));kd=KDTree(len(boundary))
 for n,i in enumerate(boundary):kd.insert(Vector(before[i]),n)
 kd.balance()
 for i,(x,y,z) in enumerate(before):
  if z<=.3 or z>=46:continue
  a=math.degrees(math.atan2(y-100,x));r=math.hypot(x,y-100)
  if not stations[0]<a<stations[-1]:continue
  _,_,distance=kd.find(Vector((x,y,z)));w=smooth((distance-.8)/3.2)*smooth((z-.3)/2.7)
  if not w:continue
  slope=np.interp(a,stations,fits[:,0]);offset=np.interp(a,stations,fits[:,1]);fitted=slope*z+offset
  u=math.radians(a-stations[0])*r*.7
  # Most original giant joints are removed; small measured relief supplies strata.
  delta=.9*(fitted-r)+(.4 if revision==61 else .9)*relief(u,z)+.5*noise.noise(Vector((u/9,z/13,9.7)))
  delta=4*math.tanh(delta/4);target=r+w*delta
  after[i,:2]=[x*target/r,100+(y-100)*target/r];weights[i]=w
 assert np.array_equal(before[:,2],after[:,2]) and np.array_equal(before[boundary],after[boundary])
 m.vertices.foreach_set('co',after.ravel())
 for key in ['custom_normal','sharp_edge']:
  a=m.attributes.get(key)
  if a:m.attributes.remove(a)
 for p in m.polygons:p.use_smooth=True
 m.update();assert all(p.area>1e-10 for p in m.polygons)
 for o in list(bpy.data.objects):
  if o not in [wall,candidate]:bpy.data.objects.remove(o,do_unlink=True)
 for im in bpy.data.images:
  if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
 out.mkdir(parents=True);np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=boundary,weights=weights)
 result=dict(result='SOURCE_CANDIDATE',source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),scan_sha256=hashlib.sha256(scanfile.read_bytes()).hexdigest(),triangles=len(m.polygons),vertices=len(m.vertices),boundary_vertices=len(boundary),changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),heights_and_boundary_preserved=True,uv_channels=len(m.uv_layers),scope='02B source candidate; native visual and collision acceptance pending')
 result['candidate_object']=candidate.name
 (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'));return result
