"""Verify exact quantized source tie triangles in both actual native meshes."""
import struct
def verify(N,proof,target):
 U=N.U;rows=[]
 def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
 for record in proof['intersections'][:2]:
  mesh=target(dict(name=record['mesh'])).static_mesh_component.static_mesh
  expected=sorted(tuple(f32(c*s) for c,s in zip(point,[100,-100,100])) for point in record['triangle_blender_m'])
  matches=[]
  for section in range(mesh.get_num_sections(0)):
   data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);points=[tuple(N.xyz(v)) for v in data[0]]
   if not set(expected)<=set(points):continue
   for j in range(0,len(data[1]),3):
    if sorted(points[int(i)] for i in data[1][j:j+3])==expected:matches.append(dict(section=section,triangle=j//3))
  assert matches,'Actual native tied triangle absent: '+record['mesh']
  rows.append(dict(mesh=record['mesh'],native_path=mesh.get_path_name(),triangle_native_cm=expected,matches=matches))
 assert rows[0]['triangle_native_cm']==rows[1]['triangle_native_cm']
 return dict(result='EXACT_NATIVE_COINCIDENT_BOUNDARY_TRIANGLES',label=proof['ray']['label'],records=rows)
