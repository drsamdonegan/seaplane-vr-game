"""Blender MCP derives compact closed buoyancy boundaries; original assets stay unchanged."""
from pathlib import Path
import bpy,bmesh,hashlib,json,os,re
import numpy as np
ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(run_id):
 assert re.fullmatch(r"geometry-derive-[123]",run_id)
 out=ROOT/"gates/p3-hull-hydrostatics"/run_id;out.mkdir(exist_ok=False)
 cfg=json.loads((ROOT/"scripts/game/hydrostatics/geometry_profile.json").read_text(encoding="utf-8"));source=ROOT/cfg["source_blend"]
 assert sha(source)==cfg["source_sha256"] and not bpy.data.is_dirty
 bpy.ops.wm.open_mainfile(filepath=str(source));assert len(bpy.data.objects)==86
 datum=np.array(json.loads((ROOT/cfg["datum_profile"]).read_text(encoding="utf-8"))["traversal"]["physics_reference"]["origin_source_root_cm"])
 original={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.objects if o.type=="MESH"}
 all_vertices=[];all_triangles=[];parts=[];copies=[]
 for name in cfg["meshes"]:
  src=bpy.data.objects[name];assert src.type=="MESH" and not src.modifiers and not src.constraints
  obj=src.copy();obj.data=src.data.copy();obj.name="Hydrostatic_"+name;bpy.context.scene.collection.objects.link(obj);copies.append(obj)
  modifier=obj.modifiers.new("MeasuredBoundaryReduction","DECIMATE");modifier.ratio=cfg["decimate_ratio"][name];modifier.use_collapse_triangulate=True
  graph=bpy.context.evaluated_depsgraph_get();evaluated=obj.evaluated_get(graph);mesh=evaluated.to_mesh();mesh.calc_loop_triangles()
  vertices=(np.array([list(evaluated.matrix_world@v.co) for v in mesh.vertices])-datum)*.01;vertices[:,1]*=-1
  # Float POD positions are the actual runtime precision; validate these same coordinates later.
  vertices=vertices.astype(np.float32).astype(np.float64)
  indices=np.array([list(t.vertices) for t in mesh.loop_triangles])[:,[0,2,1]]
  bm=bmesh.new()
  for v in vertices:bm.verts.new(tuple(v))
  bm.verts.ensure_lookup_table()
  for face in indices:bm.faces.new([bm.verts[int(i)] for i in face])
  bm.normal_update();assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
  volume=bm.calc_volume(signed=True);bm.free();assert volume>0
  start=len(all_vertices);all_vertices.extend(vertices.tolist());all_triangles.extend((indices+start).tolist())
  parts.append(dict(name=name,vertices=len(vertices),triangles=len(indices),volume_m3=volume))
  evaluated.to_mesh_clear()
 assert len(all_vertices)<=cfg["max_vertices"] and len(all_triangles)<=cfg["max_triangles"],(len(all_vertices),len(all_triangles))
 # Preserve the exact Blender reduction setup as a separate library without overwriting the source.
 library=out/"HydrostaticBoundaries.blend";bpy.data.libraries.write(str(library),set(copies),fake_user=True)
 for o in copies:
  mesh=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if mesh.users==0:bpy.data.meshes.remove(mesh)
 assert {o.name:(len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.objects if o.type=="MESH"}==original
 assert sha(source)==cfg["source_sha256"]
 geometry={'version':1,'vertices_body_m':all_vertices,'triangles':all_triangles,'parts':parts}
 (out/"geometry.json").write_text(json.dumps(geometry,separators=(",",":")),encoding="utf-8")
 bpy.ops.wm.open_mainfile(filepath=str(source));assert not bpy.data.is_dirty and len(bpy.data.objects)==86
 r={'schema':'buoyancy-boundary-derivation-v1','result':'DERIVED_UNAPPLIED','pid':os.getpid(),'vertices':len(all_vertices),'triangles':len(all_triangles),'parts':parts,'source_sha256':sha(source),'geometry_sha256':sha(out/"geometry.json"),'library_sha256':sha(library),'script_sha256':sha(__file__),'profile_sha256':sha(ROOT/"scripts/game/hydrostatics/geometry_profile.json"),'source_preserved':True,'whole_game_acceptance':False}
 (out/"result.json").write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8");return r
