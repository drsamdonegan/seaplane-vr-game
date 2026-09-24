"""Independently recover actual imported LOD0 topology and all shared edges."""
import json
def verify(N,meshes,directory,export):
 p=directory/'shared-boundary-expectations.json';assert N.sha(p)==export['shared_boundary_expectations_sha256'];expected=json.loads(p.read_text());assert expected['source_sha256']==export['source_sha256'];records=[];boundaries=[]
 for name,mesh in meshes:
  vertex_map={};positions=[];edges={};face_count=0
  def index(v):
   q=tuple(N.xyz(v))
   if q not in vertex_map:vertex_map[q]=len(positions);positions.append(q)
   return vertex_map[q]
  for section in range(mesh.get_num_sections(0)):
   values=N.U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);ids=[index(v) for v in values[0]];f=values[1];assert len(f)%3==0
   for k in range(0,len(f),3):
    a,b,c=[ids[j] for j in f[k:k+3]];assert len({a,b,c})==3;face_count+=1
    for a,b in ((a,b),(b,c),(c,a)):
     key=(min(a,b),max(a,b));entry=edges.setdefault(key,[0,0]);entry[0]+=1;entry[1]+=1 if a<b else -1
  assert face_count==expected['meshes'][name]['triangles']
  assert all(count in (1,2) and (count==1 or winding==0) for count,winding in edges.values())
  boundary={tuple(sorted((positions[a],positions[b]))):w*(1 if positions[a]<positions[b] else -1) for (a,b),(count,w) in edges.items() if count==1}
  wanted={tuple(sorted(tuple(p) for p in edge)) for edge in expected['meshes'][name]['boundary_edges_cm']};assert set(boundary)==wanted and len(boundary)==1050
  records.append(dict(name=name,triangles=face_count,welded_vertices=len(positions),internal_edges_closed_and_wound=True,exact_source_shared_edges=len(boundary)));boundaries.append(boundary)
 assert set(boundaries[0])==set(boundaries[1]);assert all(boundaries[0][key]+boundaries[1][key]==0 for key in boundaries[0])
 return dict(result='NATIVE63_PAIRED_EXTERIOR_CLOSED_AND_WOUND',records=records,triangles=sum(r['triangles'] for r in records),shared_edges=1050,unmatched_boundary_edges=0,bad_union_winding_edges=0,scope='Exact actual LOD0 coordinate weld within each chunk; all internal edges have2 opposite faces; all1050 exterior boundary edges match the saved source and the other chunk with opposite direction. Does not claim collision or final visual acceptance.')
