"""Read the saved aircraft through Blender MCP; export measured hull/float triangles only."""
from pathlib import Path
import json,hashlib,os
import bpy,bmesh
import numpy as np
ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 out=ROOT/"gates/p3-mass-flight/blender-measure-1";out.mkdir(exist_ok=False)
 cfg=json.loads((ROOT/"scripts/game/mass_properties/profile.json").read_text(encoding="utf-8"))
 source=ROOT/cfg["source_blend"];assert sha(source)==cfg["source_sha256"]
 assert not bpy.data.is_dirty
 bpy.ops.wm.open_mainfile(filepath=str(source));assert len(bpy.data.objects)==86
 datum=np.array(json.loads((ROOT/cfg["datum_profile"]).read_text(encoding="utf-8"))["traversal"]["physics_reference"]["origin_source_root_cm"])
 receipt={"schema":"aircraft-hydrostatic-geometry-v1","pid":os.getpid(),"source":str(source),"source_sha256":sha(source),"script_sha256":sha(__file__),"datum_source_cm":datum.tolist(),"meshes":{},"whole_game_acceptance":False}
 for name in ("Hull","FloatL","FloatR"):
  o=bpy.data.objects[name];assert o.type=="MESH" and not o.modifiers and not o.constraints
  o.data.calc_loop_triangles()
  vertices=(np.array([list(o.matrix_world@v.co) for v in o.data.vertices])-datum)*.01
  vertices[:,1]*=-1
  indices=np.array([list(t.vertices) for t in o.data.loop_triangles])[:,[0,2,1]] # reverse winding after one reflection
  tri=vertices[indices]
  volumes=np.einsum("ij,ij->i",tri[:,0],np.cross(tri[:,1],tri[:,2]))/6
  volume=float(volumes.sum())
  centroid=(volumes[:,None]*tri.sum(axis=1)/4).sum(axis=0)/volume
  bm=bmesh.new()
  for v in vertices:bm.verts.new(tuple(v))
  bm.verts.ensure_lookup_table()
  for ids in indices:bm.faces.new([bm.verts[int(i)] for i in ids])
  bm.normal_update()
  nonmanifold=sum(not e.is_manifold for e in bm.edges);bad_contiguous=sum(not e.is_contiguous for e in bm.edges)
  independent=float(bm.calc_volume(signed=True));bm.free()
  assert nonmanifold==0 and bad_contiguous==0,(name,nonmanifold,bad_contiguous)
  assert volume>0 and abs(independent-volume)<1e-6,(name,volume,independent)
  path=out/(name+".json")
  path.write_text(json.dumps({"vertices_body_m":vertices.tolist(),"triangles":indices.tolist()},separators=(",",":")),encoding="utf-8")
  receipt["meshes"][name]={"path":str(path),"sha256":sha(path),"volume_m3":volume,"bmesh_volume_m3":independent,"volume_centroid_m":centroid.tolist(),"bounds_m":[vertices.min(axis=0).tolist(),vertices.max(axis=0).tolist()],"vertices":len(vertices),"triangles":len(indices),"nonmanifold_edges":nonmanifold,"inconsistent_winding_edges":bad_contiguous}
 assert not bpy.data.is_dirty and sha(source)==cfg["source_sha256"]
 receipt.update(result="MEASURED",geometry_mutated=False,source_preserved=True,objects=86)
 (out/"result.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
 return receipt
