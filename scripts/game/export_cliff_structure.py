"""Blender MCP transport of reviewed structural geometry for a native shape comparison."""
from pathlib import Path
import hashlib,json
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-structure-v7'


def main(corrected=False,cycle=7):
    global SOURCE
    if corrected:SOURCE=ROOT/'artifacts/environment/cliff-structure-v7-transport'
    elif cycle==8:SOURCE=ROOT/'artifacts/environment/cliff-structure-v8'
    file=SOURCE/'CliffStructure.blend';pin=hashlib.sha256(file.read_bytes()).hexdigest()
    assert Path(bpy.data.filepath).resolve()==file.resolve() and not bpy.data.is_dirty
    out=SOURCE/'native-export';assert not out.exists();out.mkdir()
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_A'];m=o.data
    assert (len(m.polygons)==201721 if cycle==7 else 201721<len(m.polygons)<400000) and all(len(p.vertices)==3 for p in m.polygons)
    payload=dict(vertices=np.array([tuple(v.co) for v in m.vertices],dtype=np.float32),
                 faces=np.array([tuple(p.vertices) for p in m.polygons],dtype=np.int32),
                 normals=np.array([tuple(n.vector) for n in m.corner_normals],dtype=np.float32))
    np.savez_compressed(out/'source.npz',**payload)
    d=o.copy();d.data=m.copy();d.name='SM_CliffStructure_02A';bpy.context.scene.collection.objects.link(d)
    for v in d.data.vertices:v.co*=100
    for f in d.data.polygons:f.use_smooth=True
    # Explicit corner normals survive the scale conversion; native readback is required.
    if d.data.attributes.get('custom_normal'):d.data.attributes.remove(d.data.attributes['custom_normal'])
    d.data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',payload['normals'].ravel());d.data.update()
    assert np.max(np.abs(np.array([tuple(n.vector) for n in d.data.corner_normals])-payload['normals']))<1e-6
    bpy.ops.object.select_all(action='DESELECT');d.select_set(True);bpy.context.view_layer.objects.active=d
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    fbx=out/'SM_CliffStructure_02A.fbx'
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(file.read_bytes()).hexdigest()==pin
    result=dict(source_sha256=pin,fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),triangles=len(payload['faces']),
                vertices=len(payload['vertices']),bounds_unreal_cm=[(payload['vertices']*[100,-100,100]).min(0).tolist(),(payload['vertices']*[100,-100,100]).max(0).tolist()],
                scope='Shape-only native preview using the existing limestone material. Source scanned colour is not approved. Existing collision stays unchanged during this unsaved diagnostic; a final saved geometry change requires matching collision and route verification.',source_clean=True)
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
