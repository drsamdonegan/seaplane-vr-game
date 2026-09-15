"""Blender MCP: replace two bounded cap regions; preserve source positions and exterior shading."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent;PARENT=OUT.parent/'shore-rock-v001'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    plan=json.loads((OUT/'region-plan.json').read_text());source=PARENT/'DriftwoodCove_ShoreRock.blend';target=OUT/'DriftwoodCove_ShoreCap.blend'
    assert plan['all_solved'] and not target.exists() and not bpy.data.is_dirty
    assert Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==plan['parent_sha256']
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v031/author-qualified-source.py'));arr=G['array']
    def snapshot():
        cache={};r={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            r[o.name]=dict(cache[key],matrix=[list(x) for x in o.matrix_world])
        return r
    before=snapshot();assert len(before)==840;records=[]
    try:
        for row in plan['records']:
            name=row['name'];o=bpy.data.objects[name];old=o.data;d=np.load(OUT/(name+'-plan.npz'))
            v=arr(old.vertices,'co',3,np.float32);f=arr(old.loops,'vertex_index',1,np.int32).reshape(-1,3)
            assert np.array_equal(v,d['vertices']) and np.array_equal(f,d['before_triangles'])
            nf=d['after_triangles'];changed=d['changed_faces'];keep=np.ones(len(f),bool);keep[changed]=False
            uv=arr(old.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);mi=arr(old.polygons,'material_index',1,np.int32);sm=arr(old.polygons,'use_smooth',1,np.bool_)
            normals=arr(old.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
            chart=np.c_[np.linalg.norm(v[:,:2]-[0,-161.16],axis=1),v[:,2]];newuv=uv.copy();newuv[changed]=(chart[nf[changed]]/8).astype(np.float32)
            mesh=bpy.data.meshes.new(old.name+'_BoundedCaps');mesh.from_pydata(v.tolist(),[],nf.tolist());mesh.update()
            for m in old.materials:mesh.materials.append(m)
            assert len(old.uv_layers)==1
            mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',newuv.ravel())
            mesh.polygons.foreach_set('material_index',mi);mesh.polygons.foreach_set('use_smooth',sm)
            attr=old.attributes.get('sharp_edge')
            if attr:
                flags={tuple(sorted(e.vertices)):bool(attr.data[e.index].value) for e in old.edges}
                mesh.attributes.new('sharp_edge','BOOLEAN','EDGE').data.foreach_set('value',np.array([flags.get(tuple(sorted(e.vertices)),False) for e in mesh.edges],bool))
            mesh.update();o.data=mesh
            bm=bmesh.new();bm.from_mesh(mesh);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);area=min(f.calc_area() for f in bm.faces);volume=bm.calc_volume(signed=True);bm.free()
            assert closed and area>1e-10 and volume>0
            actual=arr(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);errors=np.max(abs(actual-normals),axis=(1,2));error=float(errors[keep].max())
            record=dict(name=name,changed_cap_triangles=len(changed),closed_manifold=closed,minimum_area_m2=area,positive_volume_m3=volume,unchanged_face_max_normal_error=error,normal_limit=1e-5,excess_normal_faces=np.flatnonzero(keep&(errors>=1e-5)).tolist())
            records.append(record);(OUT/'author-diagnostics.json').write_text(json.dumps(records,indent=2)+'\n')
            assert error<1e-5,('Unchanged face normals changed',name,error)
            assert np.array_equal(arr(mesh.vertices,'co',3,np.float32),v)
            assert np.array_equal(arr(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)[keep],f[keep])
            assert np.array_equal(arr(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)[keep],uv[keep])
            assert np.array_equal(arr(mesh.polygons,'material_index',1,np.int32),mi) and not mesh.has_custom_normals
            np.savez_compressed(OUT/(name+'.npz'),blender_vertices_m=v,triangles=nf)
        after=snapshot();names={r['name'] for r in records}
        assert all(before[n]==after[n] for n in before if n not in names)
        assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(source)==plan['parent_sha256']
        result=dict(result='BOUNDED_CAP_REPAIR_SAVED_REOPENED',source_sha256=sha(target),parent_sha256=plan['parent_sha256'],pid=os.getpid(),records=records,all840_positions_and_poses_exact=True,all822_plants_exact=True,other838_objects_exact=True,custom_normals=False,retained=False,author_sha256=sha(Path(__file__)),plan_sha256=sha(OUT/'region-plan.json'))
        (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n')
        return result
    except Exception:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        raise
