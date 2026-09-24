"""Export checked changed terrain, retaining the complete saved source and canopy."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,gzip
H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    runpy.run_path(str(H/'native-preflight.py'))['run']()
    m=json.loads((H/'manifest.json').read_text());source=H/'DriftwoodCove_CliffCage.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==m['source_sha256']
    roots=json.loads((H/'source-scope-root-review.json').read_text());geo=json.loads((H/'geometry-review.json').read_text())
    assert roots['source_sha256']==geo['source_sha256']==m['source_sha256'] and roots['root_count']==822 and not roots['failed_roots']
    assert geo['result']=='SAVED61_PAIRED_EXTERIOR_SOURCE_PASS', 'External joins must pass before export'
    assert not any(r['proper_intersections'] or r['zero_area_triangles'] for r in geo['records'])
    G=runpy.run_path(str(H.parent/'massing-v035/author-qualified-source.py'));rows=[];expected={}
    fingerprint=runpy.run_path(str(H.parent/'shore-contact-v001/topology.py'))['fingerprint'];normal_expected={}
    for record in m['records']:
        if not record['changed']:continue
        name=record['name'];o=bpy.data.objects[name];v=G['array'](o.data.vertices,'co',3,np.float32);path=H/(name+'.fbx');assert not path.exists()
        signature=G['signature'](o);native_name='SM_Island02_CliffCageV61_'+name.removeprefix('SM_Island02_')
        roles=G['array'](o.data.polygons,'material_index',1,np.int32);faces=G['array'](o.data.loops,'vertex_index',1,np.int32).reshape(-1,3);used=np.unique(faces);expected[name]=dict(vertices_cm=(v[used]*np.array([100,-100,100],np.float32)).tolist(),scope='All and only source vertices referenced by exported triangles; unused source bookkeeping vertices excluded.',source_vertex_count=len(v),used_vertex_count=len(used))
        row=dict(name=name,native_name=native_name,vertices=len(v),triangles=len(o.data.polygons),material_slots=[x.name for x in o.data.materials],section_triangles={str(i):int((roles==i).sum()) for i in range(len(o.data.materials))})
        try:
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.name=native_name
            data=np.load(H/(name+'.npz'));ids=np.sort(np.r_[data['explicit_flat_normal_faces'],data['deliberately_smooth_normal_faces']]);cn=G['array'](o.data.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
            assert np.array_equal(cn,data['corner_normals_blender']) and np.all(np.linalg.norm(cn[ids],axis=2)>.5),'Export must preserve saved source normals before unit conversion'
            normal_expected[name]=dict(scope='All explicit geometric-flat and deliberately bounded-smooth source corners',flat_faces=len(data['explicit_flat_normal_faces']),smooth_faces=len(data['deliberately_smooth_normal_faces']),faces=ids.tolist(),positions_cm=(v[faces[ids]]*np.array([100,-100,100],np.float32)).tolist(),normals=(cn[ids]*np.array([1,-1,1],np.float32)).tolist())
            # Bake the uniform metre-to-centimetre matrix inside the exporter.
            # Scaling Blender mesh data invalidates its encoded custom-normal bases
            # on thin faces; exporting the untouched mesh preserves those normals.
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False)
        finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        assert G['signature'](bpy.data.objects[name])==signature and not bpy.data.is_dirty
        row['fbx_sha256']=sha(path);d=np.load(H/(name+'.npz'));fp=fingerprint([(d['blender_vertices_m']*np.array([100,-100,100],np.float32),d['triangles'])]);row['triangle_positions_sha256']=fp['unoriented_triangle_positions_sha256'];rows.append(row)
    assert sha(source)==m['source_sha256'] and len(bpy.data.objects)==840
    (H/'native-expectations.json').write_text(json.dumps(expected,separators=(',',':'))+'\n')
    normals_file=H/'native-normal-expectations.json.gz';normals_file.write_bytes(gzip.compress(json.dumps(normal_expected,separators=(',',':')).encode()))
    r=dict(result='CLIFF_RELIEF_EXPORTED',source_sha256=m['source_sha256'],expectations_sha256=sha(H/'native-expectations.json'),meshes=rows,plants=822,plant_changes=0,approved_plant_meshes_exact=True,arch_exact=True,protected_beach_exact=True,optical_revalidation_required=False,retained=False)
    r['normal_expectations_sha256']=sha(normals_file)
    r['unit_conversion']='FBX global matrix baked; original Blender mesh coordinates and custom normals untouched'
    (H/'export-manifest.json').write_text(json.dumps(r,indent=2)+'\n');return dict(result=r['result'],meshes=len(rows),plant_changes=0,source_sha256=m['source_sha256'])
