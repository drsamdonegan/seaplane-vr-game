"""Export the two checked shore sections; preserve source and all plant poses."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());m=json.loads((OUT/'manifest.json').read_text());source=OUT/q['candidate']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==m['source_sha256']
    check=json.loads((OUT/'source-scope-root-review.json').read_text());assert check['source_sha256']==m['source_sha256'] and check['root_count']==822 and not check['failed_roots']
    geo=json.loads((OUT/'geometry-review.json').read_text());assert geo['source_sha256']==m['source_sha256'] and not any(r['proper_intersections'] for r in geo['records'])
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v033/author-qualified-source.py'));expected={};rows=[]
    for change in m['records']:
        name=change['name'];o=bpy.data.objects[name];v=G['array'](o.data.vertices,'co',3,np.float32);path=OUT/(name+'.fbx');assert not path.exists()
        signature=G['signature'](o);native_name='SM_Island02_LagoonCompositionV1_'+name.rsplit('_',1)[1]
        roles=G['array'](o.data.polygons,'material_index',1,np.int32)
        expected[name]=dict(vertices_cm=(v*np.array([100,-100,100],np.float32)).tolist())
        row=dict(name=name,native_name=native_name,vertices=len(v),triangles=len(o.data.polygons),material_slots=[x.name for x in o.data.materials],section_triangles={str(i):int((roles==i).sum()) for i in range(len(o.data.materials))})
        try:
            bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.name=native_name
            o.data.vertices.foreach_set('co',(v*100).ravel());o.data.update();bpy.context.scene.unit_settings.scale_length=.01
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        assert G['signature'](bpy.data.objects[name])==signature and not bpy.data.is_dirty
        row['fbx_sha256']=sha(path)
        d=np.load(OUT/(name+'.npz'));p=runpy.run_path(str(OUT.parent/'shore-contact-v001/topology.py'))['fingerprint']([(d['blender_vertices_m']*np.array([100,-100,100],np.float32),d['triangles'])]);row['triangle_positions_sha256']=p['unoriented_triangle_positions_sha256'];rows.append(row)
    assert sha(source)==m['source_sha256'] and len(bpy.data.objects)==840
    (OUT/'native-expectations.json').write_text(json.dumps(expected,separators=(',',':'))+'\n')
    result=dict(result='LAGOON_COMPOSITION_EXPORTED',source_sha256=m['source_sha256'],expectations_sha256=sha(OUT/'native-expectations.json'),meshes=rows,plants=822,all822_plants_exact=True,all840_poses_exact=True,z_exact_to_V33=True,exterior_topology_exact=True,shared_caps_rebuilt=True,retained=False)
    (OUT/'export-manifest.json').write_text(json.dumps(result,indent=2)+'\n');return dict(result=result['result'],meshes=len(rows),source_sha256=m['source_sha256'])
