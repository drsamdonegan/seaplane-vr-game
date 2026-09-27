from pathlib import Path
import bpy,numpy as np,json,math,hashlib,os
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt,tessellate_polygon
from mathutils.kdtree import KDTree
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001');SOURCE=H/'HomeUpperLimestone06.blend'
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 assert not bpy.data.is_dirty and not SOURCE.exists();assert os.getpid()==json.loads((H/'blender-owner.json').read_text(encoding='utf-8-sig'))['pid'];bpy.ops.wm.open_mainfile(filepath=str(P/'HomeRimContinuous02.blend'),load_ui=False,use_scripts=False)
 d=np.load(H/'rebuild-plan06.npz');v=d['vertices'];faces=d['triangles'].tolist();original_faces=len(faces);b=d['boundary'];ba=np.arctan2(v[b,1]-195.25,v[b,0]);chains=json.loads((H/'cut-chains06.json').read_text());chain=max(chains,key=len);ca=np.arctan2(v[chain,1]-195.25,v[chain,0])
 if ca[-1]<ca[0]:chain.reverse();ca=ca[::-1]
 bottom=b[(ba>ca[0])&(ba<ca[-1])];bottom=np.r_[chain[0],bottom,chain[-1]];contour=np.r_[bottom,np.array(chain[-2:0:-1])];co=v[contour];xy=np.column_stack((np.arctan2(co[:,1]-195.25,co[:,0])*260,co[:,2]));area=np.sum(xy[:,0]*np.roll(xy[:,1],-1)-xy[:,1]*np.roll(xy[:,0],-1))
 if area<0:contour=contour[::-1];xy=xy[::-1]
 # The constrained triangulation retains the exact wooded-rim and lower-coast edges.
 grid=[]
 for x in np.arange(xy[:,0].min()+.19,xy[:,0].max(),.38):
  low=np.interp(x/260,ba,v[b,2]);top=np.interp(x/260,d['angles'],d['heights'])
  for z in np.arange(low+.19,top,.38):grid.append((x,z))
 coords=[Vector(p) for p in xy]+[Vector(p) for p in grid];out= delaunay_2d_cdt(coords,[],[list(range(len(contour)))],1,1e-7,True);points,ed,tri,orig,oe,of=out;vertices=v.tolist();mapping=[];new_ids=[];boundary_tree=KDTree(len(contour))
 for k,p in enumerate(xy):boundary_tree.insert((p[0],p[1],0),k)
 boundary_tree.balance();top_order=np.argsort(ca);ta=ca[top_order];tv=v[np.array(chain)[top_order]];tr=np.linalg.norm(tv[:,:2]-[0,195.25],axis=1);br=np.linalg.norm(v[b,:2]-[0,195.25],axis=1);scan=np.load(H.with_name('home-geology-v001')/'measured-relief.npz');xs,zs,field=scan['xs'],scan['zs'],scan['field']
 for p,sourceids in zip(points,orig):
  border=[i for i in sourceids if i<len(contour)]
  if border:mapping.append(int(contour[border[0]]));continue
  s,z=p;a=s/260;lo=np.interp(a,ba,v[b,2]);hi=np.interp(a,ta,tv[:,2]);t=np.clip((z-lo)/max(.01,hi-lo),0,1);rad=(1-t)*np.interp(a,ba,br)+t*np.interp(a,ta,tr)
  u=((s*.78+.15*z-xs[0])/(xs[-1]-xs[0]))%2;u=min(u,2-u);q=((z*.92-zs[0])/(zs[-1]-zs[0]))%2;q=min(q,2-q);x=u*(len(xs)-1);y=q*(len(zs)-1);i=min(int(x),len(xs)-2);j=min(int(y),len(zs)-2);tx=x-i;ty=y-j;erosion=(1-tx)*((1-ty)*field[i,j]+ty*field[i,j+1])+tx*((1-ty)*field[i+1,j]+ty*field[i+1,j+1])
  dist=boundary_tree.find((s,z,0))[2];weight=float(smooth(dist/1.2));relief=.58*math.tanh(erosion*1.25)+.18*math.sin(s/9.7+z*.17)+.14*math.sin(s/3.8)
  rad+=weight*relief;mapping.append(len(vertices));new_ids.append(len(vertices));vertices.append((rad*math.cos(a),195.25+rad*math.sin(a),z))
 newfaces=[]
 for row in tri:
  assert len(row)==3
  ids=[mapping[i] for i in row];p=np.array([vertices[i] for i in ids]);n=np.cross(p[1]-p[0],p[2]-p[0]);mid=p.mean(0)-[0,195.25,0];mid[2]=0
  if np.dot(n,mid)<0:ids[1],ids[2]=ids[2],ids[1]
  if len(set(ids))==3 and np.linalg.norm(n)>1e-9:newfaces.append(ids)
 faces.extend(newfaces);rock_end=len(faces)
 # Close small retained-ground islands/cavities at the actual cut boundary.
 for loop in chains:
  if loop==chain or len(loop)<3 or len(loop)>500:continue
  pts=[Vector(v[i]) for i in loop];lookup={tuple(p):i for p,i in zip(pts,loop)}
  for row in tessellate_polygon([pts]):
   ids=[loop[p] if isinstance(p,int) else lookup[tuple(p)] for p in row];p=v[ids];n=np.cross(p[1]-p[0],p[2]-p[0])
   if n[2]<0:ids[1],ids[2]=ids[2],ids[1]
   faces.append(ids)
 v=np.array(vertices);f=np.array(faces);mesh=bpy.data.meshes.new('HomeUpperLimestone06');mesh.from_pydata(vertices,[],faces);mesh.update();mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.materials.append(bpy.data.materials['HomeGround']);rock=bpy.data.materials.new('HomeCliff');mesh.materials.append(rock);material_indices=np.zeros(len(f),int);material_indices[original_faces:rock_end]=1;mesh.polygons.foreach_set('material_index',material_indices)
 uv=mesh.uv_layers.new(name='UV0World');vid=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',vid);uv.data.foreach_set('uv',(v[vid,:2]/4).ravel())
 calculated=np.zeros_like(v);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 for k in range(3):np.add.at(calculated,f[:,k],nn)
 calculated/=np.maximum(np.linalg.norm(calculated,axis=1)[:,None],1e-20);normals=calculated.copy();oldnorm=np.load(P/'Plateau-final-source.npz')['normals'];used=np.unique(f);oldcount=len(d['original_vertices']);normals[:oldcount]=oldnorm;normals[d['boundary']]=oldnorm[d['boundary']]
 mesh.normals_split_custom_set_from_vertices(normals.tolist());mesh.update();o=bpy.data.objects.new('HomeUpperLimestone06',mesh);bpy.context.scene.collection.objects.link(o);old=bpy.data.objects['HomeRimJoin_Plateau_02'];old.name='Previous_Plateau';old.hide_render=True;old.hide_set(True)
 np.savez_compressed(H/'upper-geometry06.npz',vertices=v,triangles=f,normals=normals,material_indices=material_indices,original_boundary=b,new_vertices=np.array(new_ids));bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 result=dict(result='RECONSTRUCTED_UPPER_COAST_SOURCE_REVIEW_PENDING',source=str(SOURCE),sha256=digest,vertices=len(v),triangles=len(f),original_retained_triangles=original_faces,new_rock_triangles=len(newfaces),source_vertices_unchanged=True,coast_mesh_unchanged=True,root_contact_review_required=True);(H/'source06.json').write_text(json.dumps(result,indent=2));return result
