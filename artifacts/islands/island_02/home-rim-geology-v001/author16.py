from pathlib import Path
import bpy,numpy as np,json,math,hashlib,os
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt,tessellate_polygon
from mathutils.kdtree import KDTree
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001');SOURCE=H/'HomeUpperLimestone16.blend'
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 assert not bpy.data.is_dirty and not SOURCE.exists();assert os.getpid()==json.loads((H/'blender-final-owner.json').read_text(encoding='utf-8-sig'))['pid'];bpy.ops.wm.open_mainfile(filepath=str(P/'HomeRimContinuous02.blend'),load_ui=False,use_scripts=False)
 d=np.load(H/'rebuild-plan07.npz');v=d['vertices'];faces=d['triangles'].tolist();original_faces=len(faces);b=d['boundary'];chains=json.loads((H/'cut-chains07.json').read_text());boundary=json.loads((H/'physical-boundary07.json').read_text());chain=boundary['top'];coast=np.load(H/'coast-cut10.npz');cv=coast['vertices'];cf=coast['triangles'];cb=coast['chain'];bottom=np.arange(len(v),len(v)+len(cb)).tolist();v=np.vstack([v,cv[cb]]);bottom[0]=chain[0];bottom[-1]=chain[-1];topv=v[chain];bottomv=v[bottom]
 def parameters(points):
  length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))];arc=length/length[-1];angle=np.arctan2(points[:,1]-195.25,points[:,0]);angle=(angle-angle[0])/(angle[-1]-angle[0]);blocks=[]
  for i,a in enumerate(angle):
   blocks.append([i,i+1,float(a),1])
   while len(blocks)>1 and blocks[-2][2]>blocks[-1][2]:
    y=blocks.pop();x=blocks.pop();n=x[3]+y[3];blocks.append([x[0],y[1],(x[2]*x[3]+y[2]*y[3])/n,n])
  for start,end,value,n in blocks:angle[start:end]=value
  angle=(angle-angle[0])/(angle[-1]-angle[0]);return .98*angle+.02*arc
 tp=parameters(topv);bp=parameters(bottomv)
 # Reconstruct an ordered lip; the previous contour doubled back into itself.
 # Its displacement fades into the retained soil over six metres.
 original_v=v.copy();original_top=topv.copy();regular_top=np.linspace(0,1,1801)
 radius=np.linalg.norm(topv[:,:2]-[0,195.25],axis=1);angle=np.arctan2(topv[:,1]-195.25,topv[:,0]);kernel_top=np.exp(-.5*(np.arange(-30,31)/10)**2);kernel_top/=kernel_top.sum()
 def filtered(values):
  y=np.interp(regular_top,tp,values);y=np.convolve(np.pad(y,30,mode='edge'),kernel_top,mode='valid');return np.interp(tp,regular_top,y)
 rr=filtered(radius);zz=filtered(topv[:,2]);aa=angle[0]+tp*(angle[-1]-angle[0]);target=np.column_stack([rr*np.cos(aa),195.25+rr*np.sin(aa),zz]);edgefade=smooth(tp/.015)*smooth((1-tp)/.015);target=topv+(target-topv)*edgefade[:,None];displacement=target-topv
 kd=KDTree(len(chain))
 for i,p in enumerate(original_top):kd.insert(Vector(p),i)
 kd.balance();changed=[]
 for i in np.unique(np.array(faces)):
  _,j,distance=kd.find(Vector(v[i]))
  if distance<6:
   v[i]+=displacement[j]*float(smooth(1-distance/6));changed.append(int(i))
 v[chain]=target;topv=v[chain];changed=np.unique(np.r_[changed,chain]);np.savez_compressed(H/'lip-deformation16.npz',indices=changed,before=original_v[changed],after=v[changed])
 steps=np.linspace(0,1,1201);tv=np.column_stack([np.interp(steps,tp,topv[:,k]) for k in range(3)]);bv=np.column_stack([np.interp(steps,bp,bottomv[:,k]) for k in range(3)])
 kernel=np.exp(-.5*(np.arange(-36,37)/12)**2);kernel/=kernel.sum()
 def fair(points):return np.column_stack([np.convolve(np.pad(points[:,k],36,mode='edge'),kernel,mode='valid') for k in range(3)])
 ft,fbot=fair(tv),fair(bv);vertices=v.tolist();new_ids=[];rings=[(bp,bottom)];nz=49;scan=np.load(H/'limestone-relief-source.npz');xs,zs,field=scan['xs'],scan['zs'],scan['field']
 for j,w in enumerate(np.linspace(0,1,nz)[1:-1],1):
  row=[]
  for q,t in enumerate(steps):
   if q==0:row.append(chain[0]);continue
   if q==len(steps)-1:row.append(chain[-1]);continue
   p=(1-w)*bv[q]+w*tv[q];weight=float(smooth(w/.06)*smooth((1-w)/.06));p=p*(1-weight)+((1-w)*fbot[q]+w*ft[q])*weight;a=math.atan2(p[1]-195.25,p[0]);s=a*260;z=p[2];u=((s*.78+.15*z-xs[0])/(xs[-1]-xs[0]))%2;u=min(u,2-u);r=((z*.92-zs[0])/(zs[-1]-zs[0]))%2;r=min(r,2-r);x=u*(len(xs)-1);y=r*(len(zs)-1);i=min(int(x),len(xs)-2);k=min(int(y),len(zs)-2);tx=x-i;ty=y-k;erosion=(1-tx)*((1-ty)*field[i,k]+ty*field[i,k+1])+tx*((1-ty)*field[i+1,k]+ty*field[i+1,k+1]);relief=.82*math.tanh(erosion*1.25)+.18*math.sin(s/9.7+z*.17)+.14*math.sin(s/3.8)+(.035+.075*(.5+.5*math.sin(s/9)))*math.cos(z*3.1+.9*math.sin(s/8)+.5*math.sin(s/3))+.045*math.cos(z*5.2+.8*math.sin(s/5));p+=weight*relief*np.array([math.cos(a),math.sin(a),0]);row.append(len(vertices));new_ids.append(len(vertices));vertices.append(p.tolist())
  rings.append((steps,row))
 rings.append((tp,chain));newfaces=[]
 def append_face(ids):
  if len(set(ids))<3:return
  p=np.array([vertices[k] for k in ids]);n=np.cross(p[1]-p[0],p[2]-p[0])
  if np.linalg.norm(n)<1e-9:return
  if math.atan2(topv[-1,1]-195.25,topv[-1,0])<math.atan2(topv[0,1]-195.25,topv[0,0]):ids[1],ids[2]=ids[2],ids[1]
  newfaces.append(ids)
 # Join unequal edge samples once; no duplicated column or T junction.
 for (a,ar),(b,br) in zip(rings,rings[1:]):
  i=j=0
  while i<len(ar)-1 or j<len(br)-1:
   if i<len(ar)-1 and (j==len(br)-1 or a[i+1]<=b[j+1]):append_face([ar[i],ar[i+1],br[j]]);i+=1
   else:append_face([ar[i],br[j+1],br[j]]);j+=1
 faces.extend(newfaces);rock_end=len(faces)
 # Close small retained-ground islands/cavities at the actual cut boundary.
 for loop in chains:
  if loop==chain or len(loop)<3 or len(loop)>500:continue
  pts=[Vector(v[i]) for i in loop];lookup={tuple(p):i for p,i in zip(pts,loop)}
  for row in tessellate_polygon([pts]):
   ids=[loop[p] if isinstance(p,int) else lookup[tuple(p)] for p in row];p=v[ids];n=np.cross(p[1]-p[0],p[2]-p[0])
   if n[2]<0:ids[1],ids[2]=ids[2],ids[1]
   faces.append(ids)
 v=np.array(vertices);f=np.array(faces);mesh=bpy.data.meshes.new('HomeUpperLimestone16');mesh.from_pydata(vertices,[],faces);mesh.update();mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.materials.append(bpy.data.materials['HomeGround']);rock=bpy.data.materials.new('HomeCliff');mesh.materials.append(rock);material_indices=np.zeros(len(f),int);material_indices[original_faces:rock_end]=1;fn=np.cross(v[f[:original_faces,1]]-v[f[:original_faces,0]],v[f[:original_faces,2]]-v[f[:original_faces,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-20);near=np.isin(f[:original_faces],changed).any(axis=1);material_indices[np.flatnonzero(near & (fn[:,2]<.65))]=1;mesh.polygons.foreach_set('material_index',material_indices)
 uv=mesh.uv_layers.new(name='UV0World');vid=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',vid);uv.data.foreach_set('uv',(v[vid,:2]/4).ravel())
 calculated=np.zeros_like(v);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 for k in range(3):np.add.at(calculated,f[:,k],nn)
 calculated/=np.maximum(np.linalg.norm(calculated,axis=1)[:,None],1e-20);normals=calculated.copy();oldnorm=np.load(P/'Plateau-final-source.npz')['normals'];used=np.unique(f);oldcount=len(d['original_vertices']);normals[:oldcount]=oldnorm;normals[changed]=calculated[changed]
 # Give the new 18m join common world-space normals on both adjoining meshes.
 cn=np.zeros_like(cv);cfn=np.cross(cv[cf[:,1]]-cv[cf[:,0]],cv[cf[:,2]]-cv[cf[:,0]])
 for k in range(3):np.add.at(cn,cf[:,k],cfn)
 cn/=np.maximum(np.linalg.norm(cn,axis=1)[:,None],1e-20);coast_oldnorm=np.load(P/'Coast-final-source.npz')['normals'];cn[:len(coast_oldnorm)]=coast_oldnorm
 shared=normals[bottom]+cn[cb];shared/=np.maximum(np.linalg.norm(shared,axis=1)[:,None],1e-20);normals[bottom]=shared;cn[cb]=shared
 cm=bpy.data.meshes.new('HomeCoastLower16');cm.from_pydata(cv.tolist(),[],cf.tolist());cm.update();cm.polygons.foreach_set('use_smooth',np.ones(len(cf),bool));cm.normals_split_custom_set_from_vertices(cn.tolist());cu=cm.uv_layers.new(name='UV0WorldPlanar');ci=np.empty(len(cm.loops),int);cm.loops.foreach_get('vertex_index',ci);cu.data.foreach_set('uv',(cv[ci,:2]/4).ravel());bpy.data.objects['HomeRimJoin_Coast_02'].data=cm
 np.savez_compressed(H/'coast-geometry16.npz',vertices=cv,triangles=cf,normals=cn)
 mesh.normals_split_custom_set_from_vertices(normals.tolist());mesh.update();o=bpy.data.objects.new('HomeUpperLimestone16',mesh);bpy.context.scene.collection.objects.link(o);old=bpy.data.objects['HomeRimJoin_Plateau_02'];old.name='Previous_Plateau';old.hide_render=True;old.hide_set(True)
 np.savez_compressed(H/'upper-geometry16.npz',vertices=v,triangles=f,normals=normals,material_indices=material_indices,original_boundary=b,new_vertices=np.array(new_ids));bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 result=dict(result='RECONSTRUCTED_UPPER_COAST_SOURCE_REVIEW_PENDING',source=str(SOURCE),sha256=digest,vertices=len(v),triangles=len(f),original_retained_triangles=original_faces,new_rock_triangles=len(newfaces),source_vertices_unchanged=False,lip_vertices_adjusted=len(changed),maximum_lip_displacement_m=float(np.linalg.norm(v[changed]-original_v[changed],axis=1).max()),coast_lower_than_18m_retained=True,lower_coast_mesh_changed=True,root_contact_review_required=True);(H/'source16.json').write_text(json.dumps(result,indent=2));return result
