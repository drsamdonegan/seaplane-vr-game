"""Blender MCP: resample the same connected cliff field, extending connected shoulders while preserving outside vertices."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/hero-wall-v010'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ring(edges):
 adj={}
 for a,b in edges:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
 assert all(len(x)==2 for x in adj.values());r=[min(adj)];prev=None
 while True:
  nxt=next(x for x in adj[r[-1]] if x!=prev)
  if nxt==r[0]:break
  assert nxt not in r;prev=r[-1];r.append(nxt)
 assert len(r)==len(adj);return r

def run():
 cfg=json.loads((OUT/'density-config.json').read_text());parent=Path(cfg['parent_source']);assert sha(parent)==cfg['parent_sha256'] and not bpy.data.is_dirty
 field_path=Path(cfg['field_author']);assert sha(field_path)==cfg['field_author_sha256'];F={'__file__':str(field_path)};exec(field_path.read_text(),F);q=F['CONFIG'];names=[f'SM_Island02_Sector_{i:02d}' for i in q['target_sectors']]
 baseline=ROOT/q['source_scene'];assert sha(baseline)==q['source_sha256'];bpy.ops.wm.open_mainfile(filepath=str(baseline),use_scripts=False,load_ui=False)
 canonical={name:np.array([tuple(x.co) for x in bpy.data.objects[name].data.vertices],float) for name in names}
 bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False);assert len(bpy.data.objects)==840
 original_refs=F['bed_samples'](128);refs=[]
 for a,b in zip(original_refs[:-1],original_refs[1:]):refs.extend(np.linspace(a,b,int(math.ceil((b-a)/cfg['maximum_reference_spacing_m']))+1)[:-1])
 refs=np.r_[refs,original_refs[-1]];assert np.all(np.diff(refs)>0) and np.max(np.diff(refs))<=cfg['maximum_reference_spacing_m']+1e-9
 reference_index={float(z):i for i,z in enumerate(original_refs)};t=(refs-refs[0])/(refs[-1]-refs[0]);records=[];arrays={}
 for name in names:
  obj=bpy.data.objects[name];old=obj.data;v=np.array([tuple(x.co) for x in old.vertices],np.float32);f=np.array([tuple(x.vertices) for x in old.polygons],np.int32);mi=np.array([x.material_index for x in old.polygons],np.int32);sm=np.array([x.use_smooth for x in old.polygons],bool);uv=np.array([tuple(x.uv) for x in old.uv_layers.active.data],np.float32).reshape(-1,3,2)
  grid=canonical[name][:33640].reshape(145,232,3);xy=grid[:,:,:2]*[1,-1]-q['centre_xy_m'];rr=np.linalg.norm(xy,axis=2);angle=np.arctan2(xy[:,:,1],xy[:,:,0]);u=(angle[:,5]-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];blend=1-F['smooth'](q['lateral_full_width_m']/2-q['edge_transition_m'],q['lateral_full_width_m']/2,abs(u))
  Z=grid[:,5,2,None]*(1-t)+grid[:,132,2,None]*t;Z+=(q['bed_dip_m_per_m']*u[:,None]+np.interp(u,q['lateral_knots_m'],q['bedding_warp_m'])[:,None])*np.sin(t*np.pi)
  B=rr[:,5,None]*(1-t)+rr[:,132,None]*t;U=np.broadcast_to(u[:,None],Z.shape)
  radius=B+(F['relief'](U,np.broadcast_to(refs,Z.shape))+F['grain'](U,Z))*F['window'](t[None,:],0,1,.045)
  Z+=F['edge_height'](U,np.broadcast_to(refs,Z.shape))*F['window'](t[None,:],0,1,.045);assert np.all(np.diff(Z,axis=1)>0)
  target=np.stack([radius*np.cos(angle[:,5,None]),-(161.16+radius*np.sin(angle[:,5,None])),Z],axis=-1)
  original=np.empty_like(target)
  for j in range(145):
   for axis in range(3):original[j,:,axis]=np.interp(refs,original_refs,grid[j,5:133,axis])
  positions=original+blend[:,None,None]*(target-original)
  positions[:,0]=grid[:,5];positions[:,-1]=grid[:,132]
  is_grid=np.all(f<33640,axis=1);cols=f//232;rows=f%232;front=is_grid&(rows.min(1)>=5)&(rows.max(1)<=132)&(np.ptp(cols,axis=1)==1)&(np.ptp(rows,axis=1)==1);assert front.sum()==2*144*127
  # Each old triangle owns its UV chart. Split dense strips along the original
  # diagonal, preserving that discontinuity with separate corner UVs.
  roles={};uv_charts={};uv_transforms={};diagonal_ascending={}
  for face,role,coords in zip(f[front],mi[front],uv[front]):
   c=face//232;r=face%232;side=0 if int(np.sum(c==c.max()))==2 else 1;key=(int(c.min()),int(r.min()),side);roles[key]=int(role)
   uv_charts[key]={(int(a-c.min()),int(b-r.min())):value for a,b,value in zip(c,r,coords)}
  assert len(roles)==int(front.sum())
  for j in range(144):
   for row in range(5,132):
    left=uv_charts[(j,row,1)];right=uv_charts[(j,row,0)];shared=set(left)&set(right)
    assert shared in [{(0,0),(1,1)},{(1,0),(0,1)}]
    diagonal_ascending[(j,row)]=shared=={(0,0),(1,1)}
    for side,chart_uv in [(0,right),(1,left)]:
     st=np.array([[S,T,1] for S,T in chart_uv],float);values=np.array(list(chart_uv.values()))
     uv_transforms[(j,row,side)]=np.linalg.solve(st,values)

  nv=v.tolist();dense=np.empty((145,len(refs)),np.int32)
  for j in range(145):
   for k,z in enumerate(refs):
    if float(z) in reference_index:
     index=j*232+5+reference_index[float(z)];dense[j,k]=index;nv[index]=positions[j,k].tolist()
    else:dense[j,k]=len(nv);nv.append(positions[j,k].tolist())
  newfront=[];newuv=[];newroles=[];diagonal_points={}
  def diagonal(j,k,fraction):
   if abs(fraction)<1e-9:return int(dense[j,k])
   if abs(fraction-1)<1e-9:return int(dense[j+1,k])
   key=(j,k)
   if key not in diagonal_points:
    diagonal_points[key]=len(nv);nv.append(((1-fraction)*np.array(nv[dense[j,k]])+fraction*np.array(nv[dense[j+1,k]])).tolist())
   return diagonal_points[key]
  for j in range(144):
   for k in range(len(refs)-1):
    index=min(126,int(np.searchsorted(original_refs,(refs[k]+refs[k+1])*.5,side='right')-1));oldrow=5+index;lo,hi=original_refs[index:index+2];t0=(refs[k]-lo)/(hi-lo);t1=(refs[k+1]-lo)/(hi-lo)
    s0,s1=(t0,t1) if diagonal_ascending[(j,oldrow)] else (1-t0,1-t1)
    l0=int(dense[j,k]);r0=int(dense[j+1,k]);l1=int(dense[j,k+1]);r1=int(dense[j+1,k+1]);d0=diagonal(j,k,s0);d1=diagonal(j,k+1,s1)
    candidates=[(0,[(d0,s0,t0),(r0,1,t0),(r1,1,t1)]),(0,[(d0,s0,t0),(r1,1,t1),(d1,s1,t1)]),(1,[(l0,0,t0),(d0,s0,t0),(d1,s1,t1)]),(1,[(l0,0,t0),(d1,s1,t1),(l1,0,t1)])]
    for side,corners in candidates:
     ids=[x[0] for x in corners]
     if len(set(ids))<3:continue
     transform=uv_transforms[(j,oldrow,side)];uvs=[]
     for vertex,S,T in corners:
      value=np.array([S,T,1])@transform
      uvs.append(value)
     newfront.append(ids);newuv.append(uvs);newroles.append(roles[(j,oldrow,side)])
  nv=np.array(nv,np.float32);outside=np.ones(len(v),bool);outside[np.array([j*232+r for j in range(145) for r in range(6,132)])]=False
  assert np.array_equal(nv[:len(v)][outside],v[outside])
  old_changed=np.any(nv[:len(v)]!=v,axis=1)
  oldxy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];oldtheta=np.arctan2(oldxy[:,1],oldxy[:,0]);caps=np.zeros(len(f),bool);cap_roles=[]
  for col in [0,144]:
   mask=np.all((abs(oldtheta-oldtheta[col*232])<1e-6)[f],axis=1);assert mask.sum()==232;caps|=mask;cap_roles.append(int(np.bincount(mi[mask]).argmax()))
  keep=~(front|caps);nf=np.vstack([f[keep],np.array(newfront,np.int32)]);nuv=np.concatenate([uv[keep],np.array(newuv,np.float32)]);nmi=np.r_[mi[keep],newroles].astype(np.int32);nsm=np.r_[sm[keep],np.ones(len(newfront),bool)]
  # Close each actual subdivided boundary, rather than inheriting obsolete cap triangles.
  xy=nv[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];radial=np.linalg.norm(xy,axis=1);theta=np.arctan2(xy[:,1],xy[:,0]);chart=np.c_[radial,nv[:,2]];edges=np.sort(np.concatenate([nf[:,[0,1]],nf[:,[1,2]],nf[:,[2,0]]]),axis=1);edges,counts=np.unique(edges,axis=0,return_counts=True);open_edges=edges[counts==1]
  cap_tris=[];cap_mi=[]
  for cap_index,col in enumerate([0,144]):
   at=abs(theta-theta[col*232])<1e-6;boundary=ring(open_edges[np.all(at[open_edges],axis=1)].tolist());coords=chart[boundary]
   if np.sum(coords[:,0]*np.roll(coords[:,1],-1)-coords[:,1]*np.roll(coords[:,0],-1))<0:boundary.reverse();coords=chart[boundary]
   cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],[list(range(len(coords)))],0,1e-7,True);assert len(cv)==len(coords) and all(len(x)==1 for x in orig)
   mapped=np.array([x[0] for x in orig]);tris=np.array(cf)[np.array([0 in ids for ids in regions])];cap=np.array(boundary)[mapped[tris]];assert len(cap)==len(boundary)-2;cap_tris.extend(cap.tolist());cap_mi.extend([cap_roles[cap_index]]*len(cap))
  cap_tris=np.array(cap_tris,np.int32);nf=np.vstack([nf,cap_tris]);nuv=np.concatenate([nuv,(chart[cap_tris]/8).astype(np.float32)]);nmi=np.r_[nmi,cap_mi].astype(np.int32);nsm=np.r_[nsm,np.zeros(len(cap_tris),bool)]
  mesh=bpy.data.meshes.new(name+'_DenseBedsV10');mesh.from_pydata(nv.tolist(),[],nf.tolist());mesh.update()
  for mat in old.materials:mesh.materials.append(mat)
  mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',nuv.ravel());mesh.polygons.foreach_set('material_index',nmi);mesh.polygons.foreach_set('use_smooth',nsm)
  attr=old.attributes['sharp_edge'];flags={tuple(sorted(e.vertices)):bool(attr.data[e.index].value) for e in old.edges};mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',np.array([flags.get(tuple(sorted(e.vertices)),False) for e in mesh.edges],bool))
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.verts.ensure_lookup_table();bm.verts.index_update();front_ids=set(dense.ravel().tolist())|set(diagonal_points.values())
  for edge in bm.edges:
   if edge.is_manifold and all(x.index in front_ids for x in edge.verts):edge.smooth=edge.calc_face_angle(0)<=math.radians(cfg['crease_degrees'])
  record={'name':name,'vertices':len(bm.verts),'triangles':len(bm.faces),'old_vertices_preserved':int((~old_changed).sum()),'old_vertices_changed':int(old_changed.sum()),'added_vertices':len(nv)-len(v),'reference_rows':len(refs),'maximum_reference_step_m':float(np.max(np.diff(refs))),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges),'zero_area_faces':sum(x.calc_area()<1e-10 for x in bm.faces),'volume_m3':bm.calc_volume(signed=True),'old_nonfront_noncap_triangles':int(keep.sum())}
  assert record['nonmanifold_edges']==record['inconsistent_edges']==record['zero_area_faces']==0 and record['volume_m3']>0,record
  bm.to_mesh(mesh);bm.free();obj.data=mesh;mesh.update();actual=np.array([tuple(x.co) for x in mesh.vertices],np.float32);assert np.array_equal(actual,nv);records.append(record);arrays[name+'_vertices_m']=actual;arrays[name+'_triangles']=np.array([tuple(x.vertices) for x in mesh.polygons],np.int32)
 np.savez_compressed(OUT/'hero-surfaces.npz',**arrays);source=OUT/'DriftwoodCove_HeroWall.blend';assert not source.exists();bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 for name in names:assert np.array_equal(arrays[name+'_vertices_m'],np.array([tuple(x.co) for x in bpy.data.objects[name].data.vertices],np.float32))
 report={'result':'DENSE_HERO_SOURCE_SAVED','source_sha256':sha(source),'config_sha256':sha(OUT/'density-config.json'),'author_sha256':sha(Path(__file__)),'parent_sha256':sha(parent),'records':records,'objects':len(bpy.data.objects),'outside_inner_face_vertices_exact':True,'reopened_exact':True,'plants_reprojected':False,'retention_ready':False};(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+chr(10));return report
