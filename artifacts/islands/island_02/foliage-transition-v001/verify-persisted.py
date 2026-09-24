"""Fresh-editor asset serialization proof; no mutations."""
import json,re,array,hashlib
def main(N,s,H):
 U=N.U;R=N.module('probe_production_water');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);saved=json.loads((H/'saved-pilots.json').read_text());stable=lambda x:re.sub(r'0x[0-9A-Fa-f]+','<address>',x);rows=[]
 assert s['selected']=='Original';N.clean_world()
 for row in saved['rows']:
  assert N.sha(N.ROOT/row['file'])==row['sha256'];assert N.sha(H/row['folder']/'native-import.json')==row['import_receipt_sha256'];r=json.loads((H/row['folder']/'native-import.json').read_text());mesh=U.load_asset(row['mesh']);old=U.load_asset(r['group']['mesh']);assert mesh
  assert list(sub.get_lod_screen_sizes(mesh))==r['screens'];assert stable(R.encode(mesh.get_bounds()))==stable(r['bounds']);assert [mesh.get_material(i).get_path_name() if mesh.get_material(i) else None for i in range(4)]==r['default_materials']
  for key in ('collision_trace_flag','double_sided_geometry'):assert mesh.get_editor_property('body_setup').get_editor_property(key)==old.get_editor_property('body_setup').get_editor_property(key)
  for lod,record in enumerate(r['rows']):
   assert stable(R.encode(sub.get_lod_build_settings(mesh,lod)))==stable(r['build_after'][lod]);assert mesh.get_num_sections(lod)==len(record['sections'])
   for section in record['sections']:
    i=section['section'];assert sub.get_lod_material_slot(mesh,lod,i)==section['slot'];assert not sub.is_section_collision_enabled(mesh,lod,i);data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i)
    for key,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:assert hashlib.sha256(array.array(typ,values).tobytes()).hexdigest()==section['files'][key]['sha256'],(row['folder'],lod,i,key)
  rows.append(dict(folder=row['folder'],sha256=row['sha256'],lods=mesh.get_num_lods(),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],render_payloads_exact=True,bounds_materials_build_and_collision_exact=True))
 N.clean_world();return dict(result='UNASSIGNED_PILOTS_FRESH_VERIFIED',rows=rows,production_retained=False,world_original=True)
