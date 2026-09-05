"""Export only LOD1/2/3 from the retained candidate through official Blender MCP."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy,numpy as np
from mathutils import Matrix
HERE=Path(__file__).resolve().parent;OUT=HERE/'cycle-2'
spec=importlib.util.spec_from_file_location('lod_export_helpers',HERE/'author_lods.py');H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def export_one(row):
    name=row['object'];base=row['prototype'];obj=bpy.data.objects[name];a=H.arrays(obj.data);expected=np.load(OUT/row['array_file']);assert all(np.array_equal(a[k],expected[k]) for k in a)
    path=OUT/'fbx'/('LOD'+str(row['lod']))/(base+'.fbx');assert not path.exists();path.parent.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene;temporary=bpy.data.scenes.new('TEMP_LOD_EXPORT');bpy.context.window.scene=temporary;temporary.unit_settings.system='METRIC';temporary.unit_settings.scale_length=.01
    occupied_obj=bpy.data.objects.get(base);occupied_mesh=bpy.data.meshes.get(base)
    if occupied_obj:occupied_obj.name='PRESERVED_'+base
    if occupied_mesh:occupied_mesh.name='PRESERVED_'+base
    clone=bpy.data.objects.new(base,obj.data.copy());clone.data.name=base;temporary.collection.objects.link(clone);clone.data.transform(Matrix.Scale(100,4));clone.matrix_world=Matrix.Identity(4)
    clone.select_set(True);temporary.view_layers[0].objects.active=clone
    try:
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
            axis_forward='X',axis_up='Z',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,colors_type='LINEAR',use_space_transform=False,
            bake_space_transform=False,path_mode='STRIP',embed_textures=False,add_leaf_bones=False,bake_anim=False)
    finally:
        mesh=clone.data;bpy.data.objects.remove(clone,do_unlink=True);bpy.data.meshes.remove(mesh);bpy.data.scenes.remove(temporary);bpy.context.window.scene=scene
        if occupied_obj:occupied_obj.name=base
        if occupied_mesh:occupied_mesh.name=base
    assert path.exists() and path.stat().st_size>1000
    record={**row,'fbx':path.relative_to(OUT).as_posix(),'fbx_sha256':sha(path),'bytes':path.stat().st_size,'canonical_model_geometry':base,
        'model_transform':'identity','fbx_vertex_units':'centimetres','axes':'X forward/Y left/Z up; native import reflects Y once','source_array_sha256':sha(OUT/row['array_file']),
        'source_saved_readback_sha256':sha(OUT/'saved-readback.json'),'exporter_sha256':sha(__file__)}
    H.write(OUT/'exports'/(name+'.json'),record);return record
def export_batch(start='0',count='7'):
    saved=json.loads((OUT/'saved-readback.json').read_text());source=OUT/saved['blend'];assert sha(source)==saved['blend_sha256'];bpy.ops.wm.open_mainfile(filepath=str(source))
    before=json.loads((OUT/'source-before.json').read_text())['preserved_signatures'];names=sorted({r['prototype'] for r in saved['records']})[int(start):int(start)+int(count)];rows=[]
    for row in saved['records']:
        if row['prototype'] in names:rows.append(export_one(row))
    for name,signature in before.items():assert H.signature(bpy.data.objects[name])==signature
    bpy.ops.wm.open_mainfile(filepath=str(source));assert sha(source)==saved['blend_sha256']
    return {'prototypes':len(names),'exports':len(rows),'bytes':sum(r['bytes'] for r in rows),'saved_source_unchanged':True}
