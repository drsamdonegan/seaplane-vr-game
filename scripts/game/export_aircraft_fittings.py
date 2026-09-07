"""Blender MCP: export identity-pivot fittings with explicit surface/glass roles."""
from pathlib import Path
import hashlib,json,os
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    profile=ROOT/'scripts/game/aircraft_fittings.json';p=json.loads(profile.read_text());out=ROOT/p['source_directory'];m=json.loads((out/'manifest.json').read_text());source=out/'S21_Fittings.blend'
    assert p['stage']=='BAKED' and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    assert all(sha(out/k)==v for k,v in m['files'].items());blend_sha=sha(source)
    for row in m['parts']:
        name=row['name'];file=out/(name+'.fbx');assert not file.exists();a=np.load(out/(name+'.npz'));obj=bpy.data.objects[name]
        assert np.array_equal(np.array([tuple(v.co) for v in obj.data.vertices],dtype=np.float32),a['xyz']) and np.array_equal(np.array([tuple(f.vertices) for f in obj.data.polygons]),a['faces'])
        assert np.array_equal(np.array([tuple(v.uv) for v in obj.data.uv_layers[0].data],dtype=np.float32),a['uv']) and np.abs(np.array([tuple(n.vector) for n in obj.data.corner_normals])-a['normals']).max()<1e-6
        obj.name='AUTHORING_'+name;mesh=bpy.data.meshes.new(name+'_Export');mesh.from_pydata(a['xyz'].tolist(),[],a['faces'].tolist())
        slots=['FittingsGlass','FittingsSurface'] if row['part']=='Windscreen' else ['FittingsSurface'];roles=np.where(a['roles']==4,0,1) if len(slots)==2 else np.zeros(len(a['faces']),dtype=int)
        for slot in slots:mesh.materials.append(bpy.data.materials.get(slot) or bpy.data.materials.new(slot))
        for face,role in zip(mesh.polygons,roles):face.use_smooth=True;face.material_index=int(role)
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',a['uv'].ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',a['normals'].ravel());mesh.update()
        temp=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(temp);bpy.ops.object.select_all(action='DESELECT');temp.select_set(True);bpy.context.view_layer.objects.active=temp
        assert abs(bpy.context.scene.unit_settings.scale_length-.01)<1e-8
        bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        row.update(export_material_slots=slots,export_role_triangles={slot:int((roles==i).sum()) for i,slot in enumerate(slots)})
        bpy.data.objects.remove(temp,do_unlink=True);bpy.data.meshes.remove(mesh);obj.name=name
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(source)==blend_sha and sha(ROOT/p['source_blend'])==p['source_sha256']
    m.update(result='AIRCRAFT_FITTINGS_SOURCE_EXPORTED',source_reopened_clean=True,pid=os.getpid(),normal_convention='OpenGL tangent +Y; native normal texture flips green')
    m['files']={f.name:sha(f) for f in out.iterdir() if f.is_file() and f.name!='manifest.json'};(out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');p.update(stage='EXPORTED',paint_specular=.5,source_manifest_sha256=sha(out/'manifest.json'));profile.write_text(json.dumps(p,indent=2)+'\n')
    return dict(result=m['result'],parts=len(m['parts']),source_reopened_clean=True,filepath=bpy.data.filepath,pid=os.getpid())
