"""Blender MCP exports the reviewed source pilot without modifying its saved scene."""
from pathlib import Path
import bpy,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/beach-stone-patch-conformed-v2'
OUT=ROOT/'artifacts/environment/beach-stone-patch-export-v4'
def main():
    assert Path(bpy.data.filepath)==SOURCE/'BeachStonePatchConformed.blend' and not bpy.data.is_dirty
    assert not OUT.exists(),'Preserve existing export';OUT.mkdir(parents=True)
    rows=[];source_sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    for lod,name in enumerate(['SM_BeachStonePatch','SM_BeachStonePatch_LOD1','SM_BeachStonePatch_LOD2']):
        original=bpy.data.objects[name];mesh=original.data
        assert all(len(p.vertices)==3 for p in mesh.polygons)
        data=dict(xyz=np.array([v.co[:] for v in mesh.vertices],dtype=np.float32),faces=np.array([p.vertices[:] for p in mesh.polygons],dtype=np.int32),normals=np.array([n.vector[:] for n in mesh.corner_normals],dtype=np.float32),uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data],dtype=np.float32),colour=np.array([v.color[:] for v in mesh.color_attributes['StoneBlend'].data],dtype=np.float32))
        np.savez_compressed(OUT/(name+'.npz'),**data)
        obj=original.copy();obj.data=original.data.copy();bpy.context.scene.collection.objects.link(obj);obj.location=(0,0,0)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        obj.data.color_attributes.active_color_index=0
        for v in obj.data.vertices:v.co*=100
        obj.data.update()
        # Set custom normals after the scale bake: their local storage basis depends on geometry.
        obj.data.normals_split_custom_set(data['normals'].tolist())
        bpy.context.view_layer.update()
        normal_error=float(np.max(np.abs(np.array([n.vector[:] for n in obj.data.corner_normals])-data['normals'])))
        bpy.context.scene.unit_settings.scale_length=.01
        path=OUT/(name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
        bpy.data.objects.remove(obj,do_unlink=True)
        rows.append(dict(lod=lod,name=name,triangles=len(data['faces']),vertices=len(data['xyz']),pre_export_normal_error=normal_error,fbx_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),arrays_sha256=hashlib.sha256((OUT/(name+'.npz')).read_bytes()).hexdigest(),local_bounds_unreal_cm=[(data['xyz']*[100,-100,100]).min(0).tolist(),(data['xyz']*[100,-100,100]).max(0).tolist()]))
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'BeachStonePatchConformed.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==source_sha
    result=dict(source_sha256=source_sha,source_reopened_clean=True,actor_location_unreal_cm=[6500,-18400,0],colour_encoding='LINEAR',colour_role='StoneBlend.R rock-versus-sand blend, A edge coverage',lods=rows)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
