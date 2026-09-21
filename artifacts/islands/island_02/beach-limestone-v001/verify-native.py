"""Read-only fresh-editor validation of the four saved native render buffers."""
import json,collections,math
def run(N,H):
 U=N.U;rows=[];manifest=json.loads((H/'export02-manifest.json').read_text());imports=json.loads((H/'import02-proof.json').read_text())['meshes']
 for row,imp in zip(manifest['meshes'],imports):
  mesh=U.load_asset(imp['mesh']);assert mesh and mesh.get_num_triangles(0)==row['triangles'] and mesh.get_num_sections(0)==1
  assert mesh.get_material(0).get_path_name()=='/Game/SeaplaneVR/Islands/Island02/BeachOcclusion_V1Trial/M_BeachPebble03_Contact01.M_BeachPebble03_Contact01'
  assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
  expected=json.loads((H/(row['mesh']+'-expected.json')).read_text());d=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,0);nearest=[];error=0
  for point in d[0]:
   v=N.xyz(point);distances=[sum((a-b)**2 for a,b in zip(v,p)) for p in expected['vertices_cm']];idx=min(range(len(distances)),key=distances.__getitem__);error=max(error,math.sqrt(distances[idx]));nearest.append(idx)
  assert error<.001
  actual=collections.Counter(tuple(sorted(nearest[j] for j in d[1][i:i+3])) for i in range(0,len(d[1]),3));assert actual==collections.Counter(tuple(sorted(t)) for t in expected['triangles'])
  normals={vi:expected['corner_normals'][index] for index,vi in enumerate(v for face in expected['triangles'] for v in face)};normal_error=0
  for i,n in enumerate(d[2]):
   a=N.xyz(n);b=normals[nearest[i]];dot=sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a)*sum(y*y for y in b));normal_error=max(normal_error,math.degrees(math.acos(max(-1,min(1,dot)))))
  assert normal_error<.5;rows.append(dict(mesh=mesh.get_path_name(),triangles=row['triangles'],vertex_error_cm=error,normal_error_degrees=normal_error,topology_exact=True))
 N.write(H/('fresh-render-proof-'+str(__import__('os').getpid())+'.json'),dict(result='BEACH_STONES_FRESH_RENDER_VERIFIED',meshes=rows));return rows
