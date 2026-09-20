"""Read-only bounded live render-buffer and metadata comparisons of copied meshes."""
import json,array,hashlib,re

def verify(N,H):
 U=N.U;V=N.module('make_navigation_scene');R=N.module('probe_production_water');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);path=H/'mid-geometry-proof.json';proof=json.loads(path.read_text()) if path.exists() else {};prepared=json.loads((H/'mid-prepared.json').read_text());done=0
 def signature(mesh):
  rows=[]
  for lod in range(4):
   sections=[]
   for i in range(mesh.get_num_sections(lod)):
    data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);hashes={}
    for key,typ,values in [('positions','f',(v for p in data[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in data[2] for v in (p.x,p.y,p.z))),('uvs','f',(v for p in data[3] for v in (p.x,p.y))),('indices','I',data[1])]:hashes[key]=hashlib.sha256(array.array(typ,values).tobytes()).hexdigest()
    sections.append(dict(section=i,slot=sub.get_lod_material_slot(mesh,lod,i),collision=sub.is_section_collision_enabled(mesh,lod,i),vertices=len(data[0]),triangles=len(data[1])//3,hashes=hashes))
   rows.append(dict(lod=lod,sections=sections))
  def encode(v):return re.sub(r'0x[0-9a-fA-F]+','ADDR',json.dumps(R.encode(v),sort_keys=True))
  return dict(rows=rows,bounds=encode(mesh.get_bounds()),build=[encode(sub.get_lod_build_settings(mesh,i)) for i in range(4)],body={k:encode(mesh.get_editor_property('body_setup').get_editor_property(k)) for k in ('collision_trace_flag','double_sided_geometry')},materials=[mesh.get_material(i).get_path_name() if mesh.get_material(i) else None for i in range(len(mesh.get_editor_property('static_materials')))],positive=N.xyz(mesh.get_editor_property('positive_bounds_extension')),negative=N.xyz(mesh.get_editor_property('negative_bounds_extension')))
 for src,row in prepared.items():
  if src in proof:continue
  a=signature(U.load_asset(src));b=signature(U.load_asset(row['candidate']));V.C.equal(a,b,'All four LOD geometry buffers, slots, section collision, bounds and build settings exact');proof[src]=dict(candidate=row['candidate'],signature=a,result='MID_HOLD_GEOMETRY_AND_METADATA_EXACT');N.write(path,proof);done+=1
  if done==3:break
 return dict(result='MID_HOLD_GEOMETRY_VERIFIED',completed=len(proof),total=18)
