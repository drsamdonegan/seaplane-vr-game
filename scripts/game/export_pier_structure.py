"""Blender MCP export with explicit source corner normals after centimetre conversion."""
from pathlib import Path
import hashlib, json, runpy, shutil
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=json.loads((ROOT/'scripts/game/pier_structure.json').read_text());out=ROOT/p['source_directory'];m=json.loads((out/'manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve()==(out/'PierStructure.blend').resolve() and not bpy.data.is_dirty
    assert all(sha(out/k)==v for k,v in m['files'].items())
    backup=ROOT/'gates/pier-structure/source-1/export-1';assert not backup.exists();backup.mkdir()
    shutil.copyfile(out/'manifest.json',backup/'manifest.json')
    A=runpy.run_path(str(ROOT/'scripts/game/author_pier_structure.py'))['arrays']
    for row in m['lods']:
        name=row['name'];file=out/(name+'.fbx');shutil.copyfile(file,backup/file.name)
        obj=bpy.data.objects[name];data=A(obj.data);obj.name='AUTHORING_'+name
        mesh=bpy.data.meshes.new(name+'_Export');mesh.from_pydata(np.asarray(data['xyz']*100,dtype=np.float32).tolist(),[],data['faces'].tolist())
        for mat in obj.data.materials:mesh.materials.append(mat)
        for face,role in zip(mesh.polygons,data['roles']):face.material_index=int(role);face.use_smooth=True
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',data['uv'].ravel())
        mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER').data.foreach_set('color',data['col'].ravel())
        mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',data['normals'].ravel())
        mesh.update();assert np.abs(np.asarray([tuple(x.vector) for x in mesh.corner_normals])-data['normals']).max()<1e-6
        temp=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(temp)
        bpy.ops.object.select_all(action='DESELECT');temp.select_set(True);bpy.context.view_layer.objects.active=temp;bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        bpy.data.objects.remove(temp,do_unlink=True);bpy.data.meshes.remove(mesh);obj.name=name
    bpy.ops.wm.open_mainfile(filepath=str(out/'PierStructure.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    for row in m['lods']:
        expected=np.load(out/(row['name']+'.npz'));assert all(np.array_equal(v,expected[k]) for k,v in A(bpy.data.objects[row['name']].data).items())
    assert sha(ROOT/p['source_blend'])==p['source_sha256'] and sha(out/'PierStructure.blend')==m['files']['PierStructure.blend']
    m['export_correction']='Explicit custom corner normals preserve source shading across float32 centimetre conversion. Initial three FBXs retained; source geometry/UVs/colours/blend unchanged.'
    m['files']={f.name:sha(f) for f in out.iterdir() if f.is_file() and f.name!='manifest.json'}
    (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    return dict(result='PIER_STRUCTURE_EXPORT_NORMALS_PRESERVED',source_reopened_clean=True,blend_unchanged=True)
