"""Retessellate closed sector caps around the newly shaped front boundary."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/hero-wall-v005'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ring(edges):
 adj={}
 for a,b in edges:adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
 assert all(len(x)==2 for x in adj.values());r=[min(adj)];prev=None
 while True:
  nxt=next(x for x in adj[r[-1]] if x!=prev)
  if nxt==r[0]:break
  assert nxt not in r;prev=r[-1];r.append(nxt)
 assert len(r)==len(adj);return r
def run():
 parent=ROOT/'artifacts/islands/island_02/hero-wall-v004/DriftwoodCove_HeroWall.blend';assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty and sha(parent)=='14bddf4ed2391cbc53bb83510d93fd41b390cbbac504edced815743db9d6654a'
 records=[];arrays={}
 for name in ['SM_Island02_Sector_07','SM_Island02_Sector_08']:
  obj=bpy.data.objects[name];old=obj.data;v=np.array([tuple(x.co) for x in old.vertices],np.float32);f=np.array([tuple(x.vertices) for x in old.polygons],np.int32);mi=np.array([p.material_index for p in old.polygons]);sm=np.array([p.use_smooth for p in old.polygons]);uv=np.array([tuple(x.uv) for x in old.uv_layers.active.data],np.float32).reshape(-1,3,2)
  xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];radial=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,1],xy[:,0]);chart=np.c_[radial,v[:,2]];remove=np.zeros(len(f),bool);newcaps=[];caproles=[]
  for col in [0,144]:
   at=abs(theta-theta[col*232])<1e-6;mask=np.all(at[f],axis=1);assert mask.sum()==232;remove|=mask
   e=np.sort(np.concatenate([f[mask][:,[0,1]],f[mask][:,[1,2]],f[mask][:,[2,0]]]),axis=1);e,c=np.unique(e,axis=0,return_counts=True);boundary=ring(e[c==1].tolist());coords=chart[boundary]
   if np.sum(coords[:,0]*np.roll(coords[:,1],-1)-coords[:,1]*np.roll(coords[:,0],-1))<0:boundary.reverse();coords=chart[boundary]
   cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[list(range(len(coords)))],0,1e-7,True)
   assert len(cv)==len(coords) and all(len(x)==1 for x in orig);mapped=np.array([x[0] for x in orig]);tris=np.array(cf)[np.array([0 in ids for ids in regions])];cap=np.array(boundary)[mapped[tris]];assert len(cap)==232
   newcaps.append(cap);caproles.extend([int(np.bincount(mi[mask]).argmax())]*len(cap))
  nf=np.vstack([f[~remove],*newcaps]);newuv=np.concatenate([uv[~remove],chart[np.vstack(newcaps)]/8]);nmi=np.r_[mi[~remove],caproles];nsm=np.r_[sm[~remove],np.zeros(464,bool)]
  mesh=bpy.data.meshes.new(name+'_HeroBedsV5');mesh.from_pydata(v.tolist(),[],nf.tolist());mesh.update()
  for m in old.materials:mesh.materials.append(m)
  mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',newuv.astype(np.float32).ravel());mesh.polygons.foreach_set('material_index',nmi.astype(np.int32));mesh.polygons.foreach_set('use_smooth',nsm)
  attr=old.attributes['sharp_edge'];flags={tuple(sorted(e.vertices)):bool(attr.data[e.index].value) for e in old.edges};mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',np.array([flags.get(tuple(sorted(e.vertices)),False) for e in mesh.edges],bool))
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));report={'name':name,'vertices':len(bm.verts),'triangles':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges),'zero_area_faces':sum(face.calc_area()<1e-10 for face in bm.faces),'volume_m3':bm.calc_volume(signed=True)};assert report['nonmanifold_edges']==report['inconsistent_edges']==report['zero_area_faces']==0
  bm.to_mesh(mesh);bm.free();obj.data=mesh;mesh.update();nv=np.array([tuple(x.co) for x in mesh.vertices],np.float32);assert np.array_equal(nv,v);arrays[name+'_vertices_m']=nv;arrays[name+'_triangles']=np.array([tuple(p.vertices) for p in mesh.polygons],np.int32);records.append(report)
 np.savez_compressed(OUT/'hero-surfaces.npz',**arrays);source=OUT/'DriftwoodCove_HeroWall.blend';assert not source.exists();bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 for name in ['SM_Island02_Sector_07','SM_Island02_Sector_08']:assert np.array_equal(arrays[name+'_vertices_m'],np.array([tuple(x.co) for x in bpy.data.objects[name].data.vertices],np.float32))
 plants=json.loads((parent.parent/'plant-manifest.json').read_text());plants['source_sha256']=sha(source);plants['cap_repair_parent_sha256']=sha(parent);(OUT/'plant-manifest.json').write_text(json.dumps(plants,indent=2)+chr(10));report={'result':'HERO_CAPS_RETESSSELLATED','records':records,'source_sha256':sha(source),'all_vertex_positions_exact_v4':True,'source_reopened_exact':True,'retention_ready':False};(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+chr(10));return report
