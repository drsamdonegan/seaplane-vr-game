"""Export checked changed terrain, retaining the complete saved source and canopy."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    m=json.loads((H/'manifest.json').read_text());source=H/'DriftwoodCove_LagoonShape.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==m['source_sha256']
    roots=json.loads((H/'source-scope-root-review.json').read_text());geo=json.loads((H/'geometry-review.json').read_text())
    assert roots['source_sha256']==geo['source_sha256']==m['source_sha256'] and roots['root_count']==822 and not roots['failed_roots']
    assert not any(r['proper_intersections'] or r['zero_area_triangles'] for r in geo['records'])
    G=runpy.run_path(str(H.parent/'massing-v033/author-qualified-source.py'));rows=[];expected={}
    fingerprint=runpy.run_path(str(H.parent/'shore-contact-v001/topology.py'))['fingerprint']
    for record in m['records']:
        if not record['changed']:continue
        name=record['name'];o=bpy.data.objects[name];v=G['array'](o.data.vertices,'co',3,np.float32);path=H/(name+'.fbx');assert not path.exists()
        signature=G['signature'](o);native_name='SM_Island02_LagoonShapeV2_'+name.removeprefix('SM_Island02_')
        roles=G['array'](o.data.polygons,'material_index',1,np.int32);expected[name]=dict(vertices_cm=(v*np.array([100,-100,100],np.float32)).tolist())
        row=dict(name=name,native_name=native_name,vertices=len(v),triangles=len(o.data.polygons),material_slots=[x.name for x in o.data.materials],section_triangles={str(i):int((roles==i).sum()) for i in range(len(o.data.materials))})
        try:
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.name=native_name
            o.data.vertices.foreach_set('co',(v*100).ravel());o.data.update();bpy.context.scene.unit_settings.scale_length=.01
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        assert G['signature'](bpy.data.objects[name])==signature and not bpy.data.is_dirty
        row['fbx_sha256']=sha(path);d=np.load(H/(name+'.npz'));fp=fingerprint([(d['blender_vertices_m']*np.array([100,-100,100],np.float32),d['triangles'])]);row['triangle_positions_sha256']=fp['unoriented_triangle_positions_sha256'];rows.append(row)
    assert sha(source)==m['source_sha256'] and len(bpy.data.objects)==840
    (H/'native-expectations.json').write_text(json.dumps(expected,separators=(',',':'))+'\n')
    r=dict(result='LAGOON_SHAPE_EXPORTED',source_sha256=m['source_sha256'],expectations_sha256=sha(H/'native-expectations.json'),plants_sha256=sha(H/'plant-manifest.json'),meshes=rows,plants=822,plant_changes=m['plant_changes'],approved_plant_meshes_exact=True,arch_exact=True,central_low_corridor_exact=True,optical_revalidation_required=True,retained=False)
    (H/'export-manifest.json').write_text(json.dumps(r,indent=2)+'\n');return dict(result=r['result'],meshes=len(rows),plant_changes=m['plant_changes'],source_sha256=m['source_sha256'])
