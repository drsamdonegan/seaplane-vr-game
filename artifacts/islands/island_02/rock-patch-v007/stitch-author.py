"""Blender MCP: clip the rebuilt exterior, then stitch it into original terrain."""
from pathlib import Path
import importlib.util,hashlib,json,math
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rock-patch-v007'
CONFIG={
 'feature_id':'island_02','revision':'rock-patch-v007',
 'parent_scene':'artifacts/islands/island_02/canopy-v018/DriftwoodCove_Canopy.blend',
 'parent_sha256':'e06793dc2d783242582ccec896a9ac065e64e4fceed8f047aa4bcd3df6d61b75',
 'solid_scene':'artifacts/islands/island_02/rock-patch-v004/remeshed-patch.blend',
 'solid_sha256':'d44b2ee7edfa4fc08ccaac7efc0ee7abb1b3fe2c6583e2753a6af2f612bcbc72',
 'target':'SM_Island02_Sector_08','centre_xy_m':[0,161.16],
 'angle_deg':99.875,'half_angle_deg':6.8,'z_min_m':12.5,'z_max_m':35.5,
 'back_radial_m':91,'chart_radius_m':84.82524568018049,
 'outer_columns':[12,132],'outer_rows':[27,113],'grid_rows':232,'grid_columns':145,
 'cut_weld_m':0.00001,'cdt_epsilon_m':0.0000001,'uv_tile_m':8,'retention_ready':False
}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,data):
 (OUT/name).write_text(json.dumps(data,indent=2)+'\n');return data
def chart(v):
 native=v*np.array([1,-1,1]);xy=native[:,:2]-CONFIG['centre_xy_m']
 angle=np.arctan2(xy[:,1],xy[:,0]);return np.c_[(angle-math.radians(CONFIG['angle_deg']))*CONFIG['chart_radius_m'],native[:,2]]
def rings(edges):
 adj={}
 for a,b in edges:adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
 assert all(len(v)==2 for v in adj.values()),'Boundary graph must be simple'
 todo=set(adj);loops=[]
 while todo:
  start=min(todo);loop=[start];prev=None
  while True:
   nxt=next(x for x in adj[loop[-1]] if x!=prev)
   if nxt==start:break
   assert nxt not in loop;prev=loop[-1];loop.append(nxt)
  todo.difference_update(loop);loops.append(loop)
 return loops

def extract():
 parent=ROOT/CONFIG['parent_scene'];solid=ROOT/CONFIG['solid_scene']
 assert sha(parent)==CONFIG['parent_sha256'] and sha(solid)==CONFIG['solid_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False)
 assert len(bpy.data.objects)==840 and not bpy.data.is_dirty
 with bpy.data.libraries.load(str(solid),link=False) as (available,loaded):
  assert available.objects==['REPAIR_LOCAL'];loaded.objects=['REPAIR_LOCAL']
 obj=loaded.objects[0];bm=bmesh.new();bm.from_mesh(obj.data)
 bpy.data.objects.remove(obj,do_unlink=True)
 a=math.radians(CONFIG['angle_deg']);h=math.radians(CONFIG['half_angle_deg'])
 origin=Vector((0,-161.16,0));radial=Vector((math.cos(a),-math.sin(a),0))
 planes=[(origin+radial*CONFIG['back_radial_m'],radial),
   (Vector((0,0,CONFIG['z_max_m'])),Vector((0,0,1))),
   (Vector((0,0,CONFIG['z_min_m'])),Vector((0,0,-1)))]
 # Blender Y reflection: these normals point out of the angular wedge.
 for angle,sign in ((a+h,1),(a-h,-1)):
  planes.append((origin,Vector((-math.sin(angle)*sign,-math.cos(angle)*sign,0))))
 for point,normal in planes:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,
    plane_co=point,plane_no=normal,clear_outer=True,clear_inner=False)
 loose=[v for v in bm.verts if not v.link_faces]
 if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
 # The remesher may retain tiny closed internal cavities. Only the connected
 # front exterior belongs in this stitched surface; record every component.
 todo=set(bm.verts);components=[]
 while todo:
  seed=next(iter(todo));part={seed};todo.remove(seed);stack=[seed]
  while stack:
   v=stack.pop()
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in todo:todo.remove(w);part.add(w);stack.append(w)
  components.append(part)
 keep=max(components,key=len);discard=set().union(*(x for x in components if x is not keep))
 component_sizes=sorted([len(x) for x in components],reverse=True)
 if discard:bmesh.ops.delete(bm,geom=list(discard),context='VERTS')
 border={v for e in bm.edges if e.is_boundary for v in e.verts}
 bmesh.ops.remove_doubles(bm,verts=list(border),dist=CONFIG['cut_weld_m'])
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bm.verts.ensure_lookup_table();bm.verts.index_update()
 boundary=[tuple(v.index for v in e.verts) for e in bm.edges if e.is_boundary]
 loops=rings(boundary)
 v=np.array([tuple(x.co) for x in bm.verts]);f=np.array([[x.index for x in face.verts] for face in bm.faces],np.int32)
 report=dict(result='RECONSTRUCTED_EXTERIOR_EXTRACTED',vertices=len(v),triangles=len(f),
   components=component_sizes,boundary_loops=[len(x) for x in loops],
   bad_edges=sum(len(e.link_faces) not in (1,2) for e in bm.edges),zero_area_faces=sum(face.calc_area()<1e-10 for face in bm.faces))
 write('extract-review.json',report)
 assert len(loops)==1 and report['bad_edges']==0 and report['zero_area_faces']==0,report
 np.savez_compressed(OUT/'exterior.npz',vertices=v,triangles=f,boundary=np.array(loops[0],np.int32),chart=chart(v))
 write('stitch-config.json',CONFIG);bm.free();return report

def assemble():
 assert Path(bpy.data.filepath).resolve()==(ROOT/CONFIG['parent_scene']).resolve() and len(bpy.data.objects)==840
 source=OUT/'DriftwoodCove_RockPatch.blend';assert not source.exists()
 donor=np.load(OUT/'exterior.npz');dv=donor['vertices'];df=donor['triangles'];inner=donor['boundary'];dc=donor['chart']
 obj=bpy.data.objects[CONFIG['target']];old=obj.data;ov=np.array([tuple(x.co) for x in old.vertices]);of=np.array([tuple(x.vertices) for x in old.polygons],np.int32)
 oc=chart(ov);rows=CONFIG['grid_rows'];j0,j1=CONFIG['outer_columns'];k0,k1=CONFIG['outer_rows']
 cut=np.array([j*rows+k for j in range(j0,j1+1) for k in range(k0,k1+1)],np.int32)
 remove=np.all(np.isin(of,cut),axis=1);assert int(remove.sum())==2*(j1-j0)*(k1-k0)
 mat=np.array([p.material_index for p in old.polygons]);assert np.all(mat[remove]==0)
 kept=of[~remove];edges=np.sort(np.concatenate([kept[:,[0,1]],kept[:,[1,2]],kept[:,[2,0]]]),axis=1)
 edges,counts=np.unique(edges,axis=0,return_counts=True);outer=np.array(rings(edges[counts==1].tolist())[0],np.int32)
 # Retain original grid samples in the join. The clipped surface perimeter
 # is axis-aligned in this cylindrical chart, away from the scan's overhangs.
 lo=dc[inner].min(0);hi=dc[inner].max(0)
 outside=((oc[cut]<lo-1e-5)|(oc[cut]>hi+1e-5)).any(1)
 grid_ids=cut[outside&~np.isin(cut,outer)]
 coords=np.vstack([oc[outer],dc[inner],oc[grid_ids]]);n=len(outer);m=len(inner)
 polys=[list(range(n)),list(range(n,n+m))]
 for poly in polys:
  q=coords[poly]
  if np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))<0:poly.reverse()
 cv,ce,cf,orig,_,regions=delaunay_2d_cdt([Vector(x) for x in coords],[],polys,0,CONFIG['cdt_epsilon_m'],True)
 assert len(cv)==len(coords) and all(len(x)==1 for x in orig),dict(input=len(coords),output=len(cv),merged=sum(len(x)!=1 for x in orig))
 faces=np.array(cf,np.int32);mapped=np.array([x[0] for x in orig],np.int32)[faces]
 annulus=mapped[np.array([0 in ids and 1 not in ids for ids in regions])]
 assert len(annulus)==n+m+2*len(grid_ids)
 ids=np.r_[outer,inner+len(ov),grid_ids];join=ids[annulus]
 av=np.vstack([ov,dv]);af=np.vstack([kept,df+len(ov),join])
 old_uv=np.array([tuple(x.uv) for x in old.uv_layers.active.data],np.float32).reshape(-1,3,2)
 uv=np.concatenate([old_uv[~remove],dc[df]/CONFIG['uv_tile_m'],coords[annulus]/CONFIG['uv_tile_m']])
 material=np.r_[mat[~remove],np.zeros(len(df)+len(join),np.int32)]
 smooth=np.r_[np.array([p.use_smooth for p in old.polygons])[~remove],np.ones(len(df)+len(join),bool)]
 used=np.unique(af);lookup=np.full(len(av),-1,np.int32);lookup[used]=np.arange(len(used));af=lookup[af];av=av[used]
 mesh=bpy.data.meshes.new(CONFIG['target']+'_StitchedVolume');mesh.from_pydata(av.tolist(),[],af.tolist());mesh.update()
 for material_slot in old.materials:mesh.materials.append(material_slot)
 mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel())
 mesh.polygons.foreach_set('material_index',material.astype(np.int32));mesh.polygons.foreach_set('use_smooth',smooth)
 sharp=old.attributes['sharp_edge'];flags={tuple(sorted(e.vertices)):bool(sharp.data[e.index].value) for e in old.edges}
 current=np.array([flags.get(tuple(sorted(used[list(e.vertices)])),False) for e in mesh.edges],bool)
 mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',current)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 topo=dict(vertices=len(bm.verts),triangles=len(bm.faces),bad_edges=sum(not e.is_manifold for e in bm.edges),
   inconsistent_edges=sum(not e.is_contiguous for e in bm.edges),volume_m3=bm.calc_volume(signed=True))
 write('joined-topology.json',topo);assert topo['bad_edges']==topo['inconsistent_edges']==0 and topo['volume_m3']>0,topo
 bm.to_mesh(mesh);bm.free();obj.data=mesh;mesh.update()
 v=np.array([tuple(x.co) for x in mesh.vertices],np.float32);f=np.array([tuple(x.vertices) for x in mesh.polygons],np.int32)
 np.savez_compressed(OUT/'joined-surface.npz',blender_vertices_m=v,triangles=f)
 bpy.context.scene['NI_AAA_ROCK_PATCH']='Direct stitched reconstructed exterior. Source pilot; native and visual acceptance remain pending.'
 bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 read=bpy.data.objects[CONFIG['target']].data
 assert np.array_equal(v,np.array([tuple(x.co) for x in read.vertices],np.float32)) and np.array_equal(f,np.array([tuple(x.vertices) for x in read.polygons],np.int32))
 return write('manifest.json',dict(result='ROCK_PATCH_STITCHED_SOURCE_PILOT',source_sha256=sha(source),author_sha256=sha(Path(__file__)),
   config_sha256=sha(OUT/'stitch-config.json'),topology=topo,objects=len(bpy.data.objects),donor_triangles=len(df),join_triangles=len(join),
   retained_grid_vertices=len(grid_ids),retained_sharp_edges=int(current.sum()),source_readback_exact=True,retention_ready=False))
