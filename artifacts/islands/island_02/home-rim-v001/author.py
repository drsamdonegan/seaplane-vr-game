"""Blender MCP: connected ridge relief, protected planted top and stable perimeter."""
from pathlib import Path
import bpy,numpy as np,json,os,hashlib,math,runpy,importlib.util,time
from mathutils import Vector
from mathutils.kdtree import KDTree
H=Path(__file__).parent;R=H.parents[3];C=json.loads((H/'config.json').read_text());SOURCE=H/'HomeWoodedRim.blend'
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def refine(v,f,p,w):
 edges,inv=np.unique(np.sort(np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1).reshape(-1,2),axis=1),axis=0,return_inverse=True)
 q=v[edges];take=(w[edges].max(1)>.002)&(np.linalg.norm(q[:,1]-q[:,0],axis=1)>C['maximum_edge_m'])
 mids=np.full(len(edges),-1,int);mids[take]=len(v)+np.arange(take.sum());v=np.r_[v,q[take].mean(1)];w=np.r_[w,w[edges[take]].mean(1)];mid=mids[inv.reshape(-1,3)];flags=(mid>=0).astype(int);codes=flags[:,0]+2*flags[:,1]+4*flags[:,2];out=[];panels=[]
 patterns={0:[[0,1,2]],1:[[0,3,2],[3,1,2]],2:[[0,1,4],[0,4,2]],4:[[0,1,5],[1,2,5]],3:[[3,1,4],[0,3,2],[3,4,2]],5:[[0,3,5],[3,1,2],[3,2,5]],6:[[5,4,2],[0,1,5],[1,4,5]],7:[[0,3,5],[3,1,4],[5,4,2],[3,4,5]]}
 for code,pattern in patterns.items():
  sel=codes==code;a=np.c_[f[sel],mid[sel]];out.append(a[:,np.array(pattern)].reshape(-1,3));panels.append(np.repeat(p[sel],len(pattern)))
 return v,np.concatenate(out),np.concatenate(panels),w,int(take.sum())
def detail(v,tex):
 a=np.arctan2(v[:,1]-C['center_world_m'][1],v[:,0]);z=v[:,2];s=a*100
 u=(s+.45*np.sin(s*.05)+.18*np.sin(z*.12))/C['scan_scale_m'];t=(z+.24*np.sin(s*.047+.8))/C['scan_scale_m']
 tx=(u%1)*tex.shape[1];tz=(t%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
 dr=-((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*C['scan_relief_m']
 for b in C['macro_buttresses']:
  distance=(a-math.radians(b['angle_degrees']))*100;dr-=b['outward_m']*np.exp(-.5*(distance/b['width_m'])**2)*(.75+.25*np.cos(z*.27+distance*.08))
 return np.clip(dr,-C['maximum_radial_delta_m'],C['maximum_radial_delta_m']),a
def make(name,v,f,m):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
 for n in ['HomeRidgeGround','HomeRidgeLimestone']:mesh.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
 mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',m)
 uv=mesh.uv_layers.new(name='UV0World');uvs=np.c_[v[:,0],v[:,2]]/4;idx=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',idx);uv.data.foreach_set('uv',uvs[idx].ravel());return o
def main():
 assert os.getpid()==17280 and not bpy.data.is_dirty and not bpy.data.filepath and not SOURCE.exists()
 started=time.monotonic();d=np.load(H/'ridge-source.npz');ov=d['vertices'];of=d['triangles'];op=d['panels'];n=np.cross(ov[of[:,1]]-ov[of[:,0]],ov[of[:,2]]-ov[of[:,0]]);fn=n/np.linalg.norm(n,axis=1)[:,None]
 vn=np.zeros_like(ov)
 for i in range(3):np.add.at(vn,of[:,i],n)
 vn/=np.linalg.norm(vn,axis=1)[:,None];radial=ov[:,:2]-np.array(C['center_world_m']);radial/=np.linalg.norm(radial,axis=1)[:,None]
 front=(vn[:,:2]*radial).sum(1)<C['front_normal_dot'];w=front.astype(float)*(1-smooth((abs(vn[:,2])-.3)/.4));w[ov[:,1]>C['front_limit_y_m']]=0
 planted=np.unique(of[fn[:,2]>=C['top_normal_z']]);locked=np.unique(np.r_[d['boundary'].ravel(),planted,np.flatnonzero(ov[:,1]>C['front_limit_y_m'])]);tree=KDTree(len(locked))
 for i,p in enumerate(ov[locked]):tree.insert(Vector(p),i)
 tree.balance();distance=np.array([tree.find(Vector(v))[2] for v in ov]);w*=smooth(distance/C['locked_vertex_fade_m']);w[locked]=0
 v,f,p,w=ov.copy(),of.copy(),op.copy(),w.copy();steps=[]
 for _ in range(C['subdivide_passes']):
  v,f,p,w,num=refine(v,f,p,w);steps.append(num)
  if not num:break
 base=v.copy();q=json.loads((H.with_name('cliff-topology-v011')/'config.json').read_text())['scan'];spec=importlib.util.spec_from_file_location('_ridge_scan208',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':q})
 dr,a=detail(v,scan.FIELD);dr*=w;v[:,0]+=dr*np.cos(a);v[:,1]+=dr*np.sin(a)
 # Zero-weight points are restored exactly, avoiding floating arithmetic noise.
 v[w==0]=base[w==0];assert np.array_equal(v[locked],ov[locked]) and np.array_equal(v[:,2],base[:,2])
 before=np.cross(base[f[:,1]]-base[f[:,0]],base[f[:,2]]-base[f[:,0]]);after=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ba=np.linalg.norm(before,axis=1);aa=np.linalg.norm(after,axis=1);bad=(aa<ba*.03)|(aa<1e-12)
 assert not bad.any(),int(bad.sum())
 normals=before/ba[:,None];centroid=base[f].mean(1);rv=centroid[:,:2]-np.array(C['center_world_m']);rv/=np.linalg.norm(rv,axis=1)[:,None]
 rock=(abs(normals[:,2])<C['top_normal_z'])&((normals[:,:2]*rv).sum(1)<C['front_normal_dot'])&(centroid[:,1]<C['front_limit_y_m']);materials=rock.astype(int)
 arrays=[];reports=[]
 for panel in range(3,14):
  faces=f[p==panel];ids,inv=np.unique(faces,return_inverse=True);oldfaces=of[op==panel];oldids,oldinv=np.unique(oldfaces,return_inverse=True);newfaces=inv.reshape(-1,3);oldfaces=oldinv.reshape(-1,3);m=materials[p==panel]
  arrays.append((panel,ov[oldids],oldfaces,v[ids],newfaces,m));changed=np.any(abs(v[ids]-base[ids])>1e-8,axis=1)
  reports.append(dict(panel=panel,triangles=len(faces),old_triangles=len(oldfaces),changed_vertices=int(changed.sum()),rock_faces=int(m.sum()),requires_replacement=bool(changed.any() or m.any())))
  np.savez_compressed(H/('r'+str(panel)+'-geometry.npz'),vertices=v[ids],triangles=newfaces,materials=m,base_vertices=base[ids],global_vertex_ids=ids)
 np.savez_compressed(H/'ridge-geometry.npz',vertices=v,triangles=f,materials=materials,panels=p,base_vertices=base,weights=w,delta=dr,locked_vertices=locked)
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 for panel,oldv,oldf,newv,newf,m in arrays:
  old=make('Previous_R'+str(panel),oldv,oldf,np.zeros(len(oldf),int));old.hide_render=True;old.hide_set(True);make('HomeRim_R'+str(panel)+'_01',newv,newf,m)
 backing=make('HomeRim_Backing_01',v,f,np.zeros(len(f),int));backing.hide_render=True;backing.hide_set(True)
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 report=dict(result='CONNECTED_HOME_RIDGE_SOURCE_SAVED_REOPENED',source=str(SOURCE),sha256=digest,triangles=len(f),old_triangles=len(of),panels=reports,subdivision_steps=steps,locked_original_vertices=len(locked),planted_original_vertices_exact=len(planted),z_exact=True,changed_vertices=int((abs(dr)>1e-8).sum()),maximum_displacement_m=float(abs(dr).max()),minimum_area_m2=float(aa.min()*.5),visual_review_pending=True,elapsed=time.monotonic()-started)
 (H/'source.json').write_text(json.dumps(report,indent=2));return report
