"""Validate the new source, retain trunk blend data, and export through Blender MCP."""
from pathlib import Path
import importlib.util,json,os
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]


def main():
    spec=importlib.util.spec_from_file_location('_cluster_export',ROOT/'scripts/game/prepare_pine_material_source.py')
    E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
    p=E.read(ROOT/'scripts/game/pine_cluster_source.json');out=ROOT/p['candidate_directory'];work=ROOT/p['work_directory']
    manifest=E.read(out/'manifest.json');blend=out/'PineClusterSource.blend'
    assert E.sha(ROOT/p['source_blend'])==p['source_sha256'] and E.sha(blend)==manifest['blend_sha256']
    assert Path(bpy.data.filepath).resolve()==blend.resolve() and not bpy.data.is_dirty
    assert not any(out.glob('*.fbx')) and not any(out.glob('*.npz'))
    old=ROOT/'artifacts/environment/pine-material-source-v1'
    rows=[]
    # Review exposed that the newly assembled far meshes retained native UV1
    # but lacked Blender's duplicate Col representation of the same trunk blend.
    # Populate it from the preserved UV1 values; geometry/UVs/normals stay fixed.
    E.write = lambda path,value: path.write_text(json.dumps(value,indent=2),encoding='utf-8')
    before_blend=work/'candidate-before-trunk-col.blend'
    assert not before_blend.exists();before_blend.write_bytes(blend.read_bytes())
    for lod in range(4):
        name='SM_PineCluster_B'+('_LOD'+str(lod) if lod else '')
        obj=bpy.data.objects[name];data=E.snapshot(obj.data)
        uv1=np.asarray([tuple(v.uv) for v in obj.data.uv_layers[1].data],dtype=np.float32)
        if lod<2:
            source=np.load(old/('SM_PineMaterial_B'+('_LOD1' if lod else '')+'.npz'))
            assert all(np.array_equal(value,source[key]) for key,value in data.items())
            assert np.array_equal(uv1,source['uv1'])
            col=np.asarray([tuple(v.color) for v in obj.data.color_attributes['Col'].data],dtype=np.float32)
            assert np.array_equal(col,source['col'])
        else:
            assert not obj.data.color_attributes
            colour=obj.data.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER')
            col=np.zeros((len(colour.data),4),dtype=np.float32);col[:,3]=1
            for face in obj.data.polygons:
                if face.material_index==1:
                    for i in face.loop_indices: col[i,:3]=uv1[i,0]
            colour.data.foreach_set('color',col.ravel())
            assert all(np.array_equal(value,E.snapshot(obj.data)[key]) for key,value in data.items())
        assert len(obj.data.materials)==5 and np.isfinite(data['xyz']).all()
        assert np.max(np.abs(np.linalg.norm(data['normals'],axis=1)-1))<.002
        np.savez_compressed(out/(name+'.npz'),**data,uv1=uv1,col=col)
        row=dict(name=name,lod=lod,triangles=len(data['faces']),triangles_by_role=np.bincount(data['roles'],minlength=5).tolist(),
            uv_channels=2,near_source_arrays_exact=lod<2,blender_col_matches_native_uv1=True,
            bounds_unreal_cm=[(data['xyz']*[100,-100,100]).min(0).tolist(),(data['xyz']*[100,-100,100]).max(0).tolist()])
        rows.append(row)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for row in rows:E.export(bpy.data.objects[row['name']],out/(row['name']+'.fbx'))
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    for row in rows:
        mesh=bpy.data.objects[row['name']].data;expected=np.load(out/(row['name']+'.npz'))
        assert all(np.array_equal(value,expected[key]) for key,value in E.snapshot(mesh).items())
        assert np.array_equal(np.asarray([tuple(v.uv) for v in mesh.uv_layers[1].data],dtype=np.float32),expected['uv1'])
        assert np.array_equal(np.asarray([tuple(v.color) for v in mesh.color_attributes['Col'].data],dtype=np.float32),expected['col'])
    assert not bpy.data.is_dirty and E.sha(ROOT/p['source_blend'])==p['source_sha256']
    manifest.update(result='SOURCE_CLUSTER_EXPORTED',pid=os.getpid(),blend_sha256=E.sha(blend),lods=rows,
        source_status='PROVISIONAL_NATIVE_REVIEW_CANDIDATE',trunk_col_fix='Recreated Blender Col from existing UV1; native values unchanged.',
        files={f.relative_to(out).as_posix():E.sha(f) for f in out.rglob('*') if f.is_file() and f.name!='manifest.json'})
    E.write(out/'manifest.json',manifest)
    return dict(result=manifest['result'],triangles=[r['triangles'] for r in rows],near_arrays_exact=True,source_reopened_clean=True)
