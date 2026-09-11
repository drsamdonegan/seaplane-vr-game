"""Blender MCP: freeze the inspected eastern scan for an unbound native review."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
ROOT=Path(__file__).resolve().parents[2]

def main(revision=8):
    source=ROOT/('artifacts/environment/continuation' if revision>=39 else 'artifacts/environment')/('cliff-mass-v'+str(revision));out=source/'native-export'
    assert Path(bpy.data.filepath).resolve()==(source/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    manifest=json.loads((source/'manifest.json').read_text())
    assert not out.exists();name=manifest.get('candidate_object','SM_CliffMass_01');candidate=bpy.data.objects[name];m=candidate.data
    assert len(m.polygons)==manifest['triangles'] and all(len(f.vertices)==3 for f in m.polygons)
    normals=np.array([n.vector[:] for n in m.corner_normals],np.float32)
    vertices=np.array([v.co[:] for v in m.vertices],np.float32);faces=np.array([p.vertices[:] for p in m.polygons],np.int32)
    out.mkdir();np.savez_compressed(out/'source.npz',vertices=vertices,faces=faces,normals=normals)
    dup=candidate.copy();dup.data=m.copy();dup.name='Export_EasternCliff';bpy.context.scene.collection.objects.link(dup)
    for v in dup.data.vertices:v.co*=100
    prior_normals=dup.data.attributes.get('custom_normal')
    if prior_normals:dup.data.attributes.remove(prior_normals)
    dup.data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.ravel());dup.data.update()
    bpy.ops.object.select_all(action='DESELECT');dup.select_set(True);bpy.context.view_layer.objects.active=dup
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    fbx=out/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    result=dict(triangles=len(faces),vertices=len(vertices),uv_channels=len(m.uv_layers),fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),source_sha256=hashlib.sha256((source/'CliffMass.blend').read_bytes()).hexdigest(),placement='One unbound eastern-wall scanned section for actual Unreal review; no native visual or collision acceptance.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(source/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return result
