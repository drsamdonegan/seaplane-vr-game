"""Blender MCP: export all four connected cliff candidates with provenance."""
from pathlib import Path
import bpy, numpy as np, json, hashlib
ROOT=Path(__file__).resolve().parents[2]

def main(revision=54):
    source=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
    assert Path(bpy.data.filepath).resolve()==(source/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    out=source/'native-export'; assert not out.exists(); out.mkdir()
    manifest=json.loads((source/'manifest.json').read_text()); results=[]
    source_hash=hashlib.sha256((source/'CliffMass.blend').read_bytes()).hexdigest()
    for row in manifest['meshes']+manifest.get('collision_meshes',[]):
        name=row['candidate']; candidate=bpy.data.objects[name]; mesh=candidate.data
        normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32)
        assert np.isfinite(normals).all() and np.linalg.norm(normals,axis=1).min()>.99
        vertices=np.array([v.co[:] for v in mesh.vertices],np.float32); faces=np.array([p.vertices[:] for p in mesh.polygons],np.int32)
        folder=out/name;folder.mkdir();np.savez_compressed(folder/'source.npz',vertices=vertices,faces=faces,normals=normals)
        dup=candidate.copy();dup.data=mesh.copy();dup.name='Export_ConnectedCliff';bpy.context.scene.collection.objects.link(dup)
        for v in dup.data.vertices:v.co*=100
        prior=dup.data.attributes.get('custom_normal')
        if prior:dup.data.attributes.remove(prior)
        dup.data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.ravel());dup.data.update()
        bpy.ops.object.select_all(action='DESELECT');dup.select_set(True);bpy.context.view_layer.objects.active=dup
        bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
        fbx=folder/(name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        result=dict(name=name,triangles=len(faces),vertices=len(vertices),uv_channels=len(mesh.uv_layers),fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),source_sha256=source_hash,placement='Four connected source candidates; integrate together. No native visual/collision acceptance.')
        (folder/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result)
        bpy.data.objects.remove(dup,do_unlink=True)
    (out/'manifest.json').write_text(json.dumps(dict(parts=results),indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(source/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return dict(result='CONNECTED_SOURCE_PARTS_EXPORTED' if manifest.get('collision_meshes') else 'FOUR_SOURCE_PARTS_EXPORTED',parts=results)
