"""Export3: include the source's deliberately hidden collision objects in selected FBX."""
from pathlib import Path
import hashlib
import json
import bpy
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[2]
BUNDLE=ROOT/'artifacts/navigation/gangway-clearance-v1/cycle-2'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath)==BUNDLE/'GangwayClearance.blend'
    old=BUNDLE/'manifest.json'
    assert sha(old)=='385d751027b051dd0ffd920ffc799bc9f081a6a752f431d21b9e368312276ebf'
    manifest=json.loads(old.read_text(encoding='utf-8'))
    out=BUNDLE/'exports-3';out.mkdir(exist_ok=False)
    for name,row in manifest['assets'].items():
        bpy.ops.wm.open_mainfile(filepath=str(BUNDLE/'GangwayClearance.blend'))
        obj=bpy.data.objects[name]
        # Source collision objects are hidden; selecting them without unhiding
        # silently produces an empty FBX. These are export-copy flags only.
        obj.hide_viewport=False;obj.hide_set(False);obj.hide_select=False;obj.hide_render=False
        for collection in obj.users_collection: collection.hide_viewport=False
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True);bpy.context.view_layer.objects.active=obj
        assert obj.select_get() and obj.visible_get() and list(bpy.context.selected_objects)==[obj]
        for v in obj.data.vertices: v.co*=100
        obj.matrix_world=Matrix.Identity(4);bpy.context.scene.unit_settings.scale_length=.01
        file=out/(name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,
            apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',
            use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',
            use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        row['file']=str(file.relative_to(BUNDLE));manifest['sha256'][row['file']]=sha(file)
        assert file.stat().st_size>10000
    bpy.ops.wm.open_mainfile(filepath=str(BUNDLE/'GangwayClearance.blend'))
    assert not bpy.data.is_dirty and sha(BUNDLE/'GangwayClearance.blend')==manifest['sha256']['GangwayClearance.blend']
    manifest.update(exporter_sha256=sha(__file__),previous_manifest_sha256=sha(old),export_pass=3)
    output=BUNDLE/'exports-3.json';output.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return {'result':'EXPORTED_HIDDEN_COLLIDERS_INCLUDED','manifest':str(output),'sha256':sha(output)}
