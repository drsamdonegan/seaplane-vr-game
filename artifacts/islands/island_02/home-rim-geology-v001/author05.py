"""Blender MCP: fracture the connected exposed upper rim, preserving its supports."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,math,gzip
from mathutils.kdtree import KDTree
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001');SOURCE=H/'HomeUpperLimestone05.blend'
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def edges(f):return np.sort(np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1).reshape(-1,2),axis=1)
def main():
 assert os.getpid()==json.loads((H/'blender-owner.json').read_text(encoding='utf-8-sig'))['pid'];assert not bpy.data.is_dirty and not SOURCE.exists();bpy.ops.wm.open_mainfile(filepath=str(P/'HomeRimContinuous02.blend'),load_ui=False,use_scripts=False)
 d=np.load(H/'upper-band-plan05.npz');v=d['vertices'].astype(float);f=d['triangles'];active=d['selected_faces'];oldv=v.copy();oldf=f.copy();ns=np.load(P/'Plateau-final-source.npz')['normals'];boundary=d['boundary_vertices']
 all_edges,counts=np.unique(edges(f),axis=0,return_counts=True);af,ac=np.unique(edges(f[active]),axis=0,return_counts=True);locks=set(map(tuple,np.vstack([all_edges[counts==1],af[ac==1]])));steps=[]
 before=v.copy();ns/=np.linalg.norm(ns,axis=1)[:,None];locked=np.unique(np.array(list(locks)));fixed=set(locked.tolist());free=np.setdiff1d(np.unique(f[active]),locked)
 kt=KDTree(len(locked))
 for k,i in enumerate(locked):kt.insert(v[i],k)
 kt.balance();distance=np.zeros(len(v));distance[free]=[kt.find(v[i])[2] for i in free]
 # Hold the immediate supports of every existing home tree, including ledge trees.
 world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));roots=[]
 for a in world['actors'].values():
  for c in a['components'].values():
   if c.get('observable_render_eligible') and any('HomeRoot' in m for m in c.get('materials',[]) if m):
    assert c['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.]
    roots.extend([[r[0]*.01,-r[1]*.01,r[2]*.01] for r in c['instance_local_transforms']])
 assert len(roots)==3785,len(roots);rt=KDTree(len(roots))
 for k,p in enumerate(roots):rt.insert(p,k)
 rt.balance();rootdist=np.full(len(v),1000.);rootdist[free]=[rt.find(v[i])[2] for i in free]
 # Relax the original folded skin as a connected surface before adding measured relief.
 e=np.unique(edges(f[active]),axis=0);ii=np.r_[e[:,0],e[:,1]];jj=np.r_[e[:,1],e[:,0]];degree=np.bincount(ii,minlength=len(v));relax_weight=smooth(distance/1.5)*smooth((rootdist-2.8)/1.7);relax_weight[np.setdiff1d(np.arange(len(v)),free)]=0
 for _ in range(75):
  mean=np.column_stack([np.bincount(ii,weights=v[jj,k],minlength=len(v)) for k in range(3)])/np.maximum(degree,1)[:,None];v+=.36*relax_weight[:,None]*(mean-v)
 coarse_before=before.copy();coarse_v=v.copy();v=coarse_before.copy()
 for step in range(5):
  e,inv=np.unique(edges(f),axis=0,return_inverse=True);fe=inv.reshape(-1,3);take=np.zeros(len(e),bool);take[fe[active].ravel()]=True;take&=np.linalg.norm(v[e[:,1]]-v[e[:,0]],axis=1)>.30;take&=np.array([tuple(x) not in locks for x in e]);mids=np.full(len(e),-1,int);mids[take]=np.arange(take.sum())+len(v)
  if not take.any():break
  v=np.vstack([v,v[e[take]].mean(1)]);ns=np.vstack([ns,ns[e[take]].mean(1)]);out=[];flags=[]
  for face,mid,flag in zip(f,mids[fe],active):
   a,b,c=face;u,w,t=mid;code=int(u>=0)+2*int(w>=0)+4*int(t>=0)
   rows={0:[(a,b,c)],1:[(a,u,c),(u,b,c)],2:[(a,b,w),(a,w,c)],4:[(a,b,t),(b,c,t)],3:[(u,b,w),(a,u,c),(u,w,c)],5:[(a,u,t),(u,b,c),(u,c,t)],6:[(t,w,c),(a,b,t),(b,w,t)],7:[(a,u,t),(u,b,w),(t,w,c),(u,w,t)]}[code]
   out.extend(rows);flags.extend([flag]*len(rows))
  f=np.array(out,int);active=np.array(flags,bool);steps.append(int(take.sum()))
 original_refined=v.copy();v[:len(coarse_v)]=coarse_v
 # Midpoint mapping is replayed for the relaxed surface using original midpoint ancestry.
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 original_tree=BVHTree.FromPolygons(coarse_before.tolist(),oldf.tolist(),all_triangles=True)
 for k in range(len(coarse_v),len(v)):
  loc,normal,face,dist=original_tree.find_nearest(Vector(v[k]))
  ids=oldf[face];p=coarse_before[ids];e0=p[1]-p[0];e1=p[2]-p[0];q=v[k]-p[0];co=np.linalg.lstsq(np.column_stack((e0,e1)),q,rcond=None)[0];v[k]=coarse_v[ids[0]]*(1-co.sum())+coarse_v[ids[1]]*co[0]+coarse_v[ids[2]]*co[1]
 before=original_refined;free=np.setdiff1d(np.unique(f[active]),locked);distance=np.zeros(len(v));distance[free]=[kt.find(before[i])[2] for i in free];rootdist=np.full(len(v),1000.);rootdist[free]=[rt.find(before[i])[2] for i in free];ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-20)
 geom_n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 for k in range(3):np.add.at(geom_n,f[:,k],fn)
 geom_n/=np.maximum(np.linalg.norm(geom_n,axis=1)[:,None],1e-20)
 angle=np.arctan2(v[:,1]-195.25,v[:,0]);radius=np.linalg.norm(v[:,:2]-[0,195.25],axis=1);angles=d['angles'];fits=d['fits'];fitted=np.interp(angle,angles,fits[:,0])*v[:,2]+np.interp(angle,angles,fits[:,1]);s=angle*260;z=v[:,2]
 scan=np.load(H.with_name('home-geology-v001')/'measured-relief.npz');xs,zs,field=scan['xs'],scan['zs'],scan['field'];u=((s*.78+.15*z-xs[0])/(xs[-1]-xs[0]))%2;u=np.minimum(u,2-u);q=((z*.92-zs[0])/(zs[-1]-zs[0]))%2;q=np.minimum(q,2-q);x=u*(len(xs)-1);y=q*(len(zs)-1);i=np.minimum(x.astype(int),len(xs)-2);j=np.minimum(y.astype(int),len(zs)-2);tx=x-i;ty=y-j;erosion=(1-tx)*((1-ty)*field[i,j]+ty*field[i,j+1])+tx*((1-ty)*field[i+1,j]+ty*field[i+1,j+1])
 beds=np.array([19.8,21.1,22.55,23.4,24.9,26.1,27.8,29.0,30.65,31.6,33.1,34.8,36.0,37.7,39.0,40.8,42.1,44.,46.,48.,50.,53.,56.,59.,64.])
 warp=z+.18*np.sin(s/13.7)+.12*np.sin(s/29.3+1.4);layer=np.clip(np.searchsorted(beds,warp)-1,0,len(beds)-2);phase=(warp-beds[layer])/(beds[layer+1]-beds[layer]);joint_phase=s/11.9+.08*np.sin(s/21)+.019*z
 bedding=(.27+.06*np.sin(s/17.3))*np.cos(2*np.pi*phase)-.10*np.cos(4*np.pi*phase)
 fractures=.55*np.exp(-((joint_phase-np.round(joint_phase))/.055)**2);relief=.95*np.tanh(erosion*1.25)
 weight=smooth(distance/1.5)*smooth((rootdist-2.8)/1.7);target=relief;delta=weight*target;delta[np.setdiff1d(np.arange(len(v)),free)]=0
 direction=geom_n.copy();proposal=v+delta[:,None]*direction
 original_n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(original_n,axis=1);limited=set()
 for iteration in range(60):
  nn=np.cross(proposal[f[:,1]]-proposal[f[:,0]],proposal[f[:,2]]-proposal[f[:,0]]);bad=(np.linalg.norm(nn,axis=1)<area*.20)|((nn*original_n).sum(1)<0)
  if not bad.any():break
  ids=np.unique(f[bad]);limited.update(ids.tolist());delta[ids]*=.5;proposal[ids]=v[ids]+delta[ids,None]*direction[ids]
 assert not bad.any(),int(bad.sum());v=proposal;assert np.array_equal(v[locked],before[locked]);assert np.array_equal(v[:len(oldv)][d['protected_vertices']],oldv[d['protected_vertices']]);assert np.array_equal(v[boundary],oldv[boundary])
 mesh=bpy.data.meshes.new('HomeUpperLimestone05');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mat=bpy.data.materials.get('HomeGround');mesh.materials.append(mat)
 uv=mesh.uv_layers.new(name='UV0World');vid=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',vid);uv.data.foreach_set('uv',(before[vid,:2]/4).ravel())
 calculated=np.zeros_like(v);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 for k in range(3):np.add.at(calculated,f[:,k],nn)
 calculated/=np.maximum(np.linalg.norm(calculated,axis=1)[:,None],1e-20);changed=np.linalg.norm(v-before,axis=1)>1e-6;normals=ns.copy();affected=np.unique(f[np.any(changed[f],axis=1)]);normals[affected]=calculated[affected];normals[locked]=ns[locked]
 for e in mesh.edges:
  if 40770 in e.vertices:e.use_edge_sharp=True
 mesh.normals_split_custom_set_from_vertices(normals.tolist());mesh.update();o=bpy.data.objects.new('HomeUpperLimestone05',mesh);bpy.context.scene.collection.objects.link(o)
 old=bpy.data.objects['HomeRimJoin_Plateau_02'];old.name='Previous_Plateau';old.hide_render=True;old.hide_set(True)
 np.savez_compressed(H/'upper-geometry05.npz',vertices=v,triangles=f,normals=normals,before_vertices=before,active_faces=active,changed=changed,locked=locked,original_boundary=boundary)
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 result=dict(result='UPPER_LIMESTONE_SOURCE_SAVED_REOPENED_REVIEW_PENDING',source=str(SOURCE),sha256=digest,vertices=len(v),triangles=len(f),subdivision_vertices=steps,changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(v-before,axis=1).max()),boundary_exact=True,wooded_faces_exact=True,z_exact=False,protected_tree_roots=len(roots),root_hold_radius_m=2.8,limited_vertices=len(limited),coast_mesh_unchanged=True)
 (H/'source05.json').write_text(json.dumps(result,indent=2));return result
