"""Blender MCP: export the saved normals derivative; original files stay untouched."""
from pathlib import Path
import importlib.util,json,hashlib
import bpy,bmesh,numpy as np
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('_canopy_author',ROOT/'scripts/game/author_canopy_normals.py')
H=importlib.util.module_from_spec(s);s.loader.exec_module(H)

def triangle_arrays(mesh):
    mesh.calc_loop_triangles()
    loops=np.array([list(t.loops) for t in mesh.loop_triangles],dtype=np.int32)
    return {'vertices_cm':H.array(mesh.vertices,'co',3),
      'faces':np.array([list(t.vertices) for t in mesh.loop_triangles],dtype=np.int32),
      'material_indices':np.array([t.material_index for t in mesh.loop_triangles],dtype=np.int32),
      'corner_normals':H.array(mesh.corner_normals,'vector',3)[loops].reshape(-1,3)}

def canonical(a):
    faces=a['faces'];rotation=np.argmin(faces,axis=1)
    indices=(rotation[:,None]+np.arange(3))%3
    keys=np.take_along_axis(faces,indices,axis=1)
    order=np.lexsort(keys.T[::-1])
    return keys[order],a['material_indices'][order],np.take_along_axis(a['corner_normals'].reshape(-1,3,3),indices[:,:,None],axis=1)[order]

def main(start=0,count=21):
    p=H.read(H.PROFILE);out=ROOT/p['destination'];report=H.read(out/'author.json')
    source=ROOT/report['saved_blend'];assert H.sha(source)==report['saved_blend_sha256']
    assert Path(bpy.data.filepath).resolve()==source.resolve()
    plan=H.read(ROOT/p['plan']);rows=[]
    for row in plan['prototypes'][int(start):int(start)+int(count)]:
      base=row['prototype']
      for lod in range(4):
        name=base+('' if lod==0 else '_LOD'+str(lod));o=bpy.data.objects[name]
        assert H.geometry(o)==next(r['geometry'] for r in report['rows'] if r['object']==name)
        assert not o.data.uv_layers and not o.data.color_attributes
        expected=triangle_arrays(o.data);expected['vertices_cm']*=np.float32(100)
        path=out/'export-1'/('LOD'+str(lod))/(base+'.fbx');assert not path.exists();path.parent.mkdir(parents=True,exist_ok=True)
        scene=bpy.context.scene;temp=bpy.data.scenes.new('TEMP_CANOPY_EXPORT');bpy.context.window.scene=temp
        temp.unit_settings.system='METRIC';temp.unit_settings.scale_length=.01
        occupied=bpy.data.objects.get(base);occupied_mesh=bpy.data.meshes.get(base)
        if occupied:occupied.name='PRESERVED_'+base
        if occupied_mesh:occupied_mesh.name='PRESERVED_'+base
        clone=bpy.data.objects.new(base,o.data.copy());clone.data.name=base;temp.collection.objects.link(clone)
        clone.data.transform(Matrix.Scale(100,4));clone.matrix_world=Matrix.Identity(4)
        try:
            bm=bmesh.new();bm.from_mesh(clone.data)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='FIXED',ngon_method='EAR_CLIP')
            bm.to_mesh(clone.data);bm.free();clone.data.update()
            actual=triangle_arrays(clone.data)
            assert np.array_equal(actual['vertices_cm'],expected['vertices_cm']),'Export-copy vertices changed'
            ek,em,en=canonical(expected);ak,am,an=canonical(actual)
            assert np.array_equal(ek,ak) and np.array_equal(em,am),'Export-copy oriented topology/materials changed'
            error=float(np.max(np.abs(en-an)));assert error<.002,'Export-copy normals changed'
            clone.select_set(True);temp.view_layers[0].objects.active=clone
            bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,
              apply_scale_options='FBX_SCALE_UNITS',axis_forward='X',axis_up='Z',use_mesh_modifiers=False,mesh_smooth_type='FACE',
              use_tspace=False,colors_type='LINEAR',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',
              embed_textures=False,add_leaf_bones=False,bake_anim=False)
            npz=path.with_suffix('.npz');np.savez_compressed(npz,**actual)
            record={'prototype':base,'lod':lod,'object':name,'fbx':path.relative_to(ROOT).as_posix(),'fbx_sha256':H.sha(path),
              'arrays':npz.relative_to(ROOT).as_posix(),'arrays_sha256':H.sha(npz),'triangles':len(actual['faces']),
              'material_slots':[v.material.name for v in clone.material_slots],'normal_copy_error':error}
            path.with_suffix('.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8');rows.append(record)
        finally:
            mesh=clone.data;bpy.data.objects.remove(clone,do_unlink=True);bpy.data.meshes.remove(mesh)
            bpy.data.scenes.remove(temp);bpy.context.window.scene=scene
            if occupied:occupied.name=base
            if occupied_mesh:occupied_mesh.name=base
    bpy.ops.wm.open_mainfile(filepath=str(source));assert H.sha(source)==report['saved_blend_sha256']
    return {'status':'EXPORTED','rows':rows,'source_unchanged':True,'exporter_sha256':H.sha(__file__)}
