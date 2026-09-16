"""Blender MCP: author a connected two-section cliff study on the complete c26 source."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback,math
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')

def run():
    q=json.loads((H/'config.json').read_text());source=ROOT/q['source'];target=H/q['candidate']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert sha(source)==q['source_sha256'] and not target.exists()
    assert json.loads((H/'source-inspection.json').read_text())['source_sha256']==q['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840
    names=[f'SM_Island02_Sector_{i:02d}' for i in q['sectors']];old={n:a(bpy.data.objects[n].data.vertices,'co',3,np.float32) for n in names}
    deform,cells=runpy.run_path(str(H/'field.py'))['make'](old,q)
    pending={n:deform(n,v) for n,v in old.items()}
    # Identical shared coordinates must receive exactly the same deformation.
    shared={};count=0
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        v=a(o.data.vertices,'co',3,np.float32);n=pending.get(o.name,v)
        for b,c in zip(v,n):
            key=b.tobytes()
            if key in shared:assert shared[key]==c.tobytes();count+=1
            else:shared[key]=c.tobytes()
    assert count==9269
    closure=runpy.run_path(str(H/'closure.py'));plans={n:closure['plan'](bpy.data.objects[n],old[n],pending[n]) for n in names}
    records=[]
    try:
        for name in names:
            o=bpy.data.objects[name];v=old[name];n=pending[name];m=o.data
            f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=a(m.polygons,'material_index',1,np.int32)
            assert np.array_equal(v[:,2],n[:,2]);assert np.array_equal(v[v[:,2]<=3],n[v[:,2]<=3])
            closure['apply'](o,v,n,plans[name]);m=o.data
            changed=np.any(v!=n,axis=1);edges=a(m.edges,'vertices',2,np.int32);sharp=a(m.edges,'use_edge_sharp',1,np.bool_)
            updated=sharp.copy();interior=np.all(changed[edges],axis=1);updated[interior]=False
            # Creases follow the revised geometry, never obsolete radial shard flags.
            bm=bmesh.new();bm.from_mesh(m);bm.normal_update();bm.edges.ensure_lookup_table()
            angle=np.array([e.calc_face_angle(0.0) for e in bm.edges]);bm.free()
            assert len(angle)==len(edges)
            updated[interior & (angle>=math.radians(q['crease_angle_degrees']))]=True
            for i,e in enumerate(edges):
                if tuple(sorted(e)) in plans[name]['perimeters']:updated[i]=sharp[i]
            m.edges.foreach_set('use_edge_sharp',updated);m.update()
            actual=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);capmask=plans[name]['mask']
            assert np.array_equal(actual[~capmask],f[~capmask]) and np.array_equal(roles,a(m.polygons,'material_index',1,np.int32))
            bm=bmesh.new();bm.from_mesh(m);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(x.calc_area() for x in bm.faces);bm.free()
            assert closed and volume>0 and area>1e-10
            control=np.load(H.with_name('cliff-relief-v003')/(name+'.npz'))
            assert np.array_equal(n,control['blender_vertices_m']) and np.array_equal(actual,control['triangles'])
            assert np.array_equal(roles,control['roles'])
            np.savez_compressed(H/(name+'.npz'),before_vertices=v,blender_vertices_m=n,triangles=actual,before_triangles=f,roles=roles,changed_cap_mask=capmask)
            records.append(dict(name=name,changed=True,changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(n-v,axis=1).max()),vertices=len(v),triangles=len(actual),closed=closed,volume_m3=volume,minimum_triangle_area_m2=area,sharp_edges_cleared=int((sharp & ~updated).sum()),sharp_edges_added=int((~sharp & updated).sum()),revised_interior_crease_count=int((updated & interior).sum()),dihedral_degrees_percentiles=np.percentile(np.degrees(angle[interior]),[0,25,50,75,90,95,99,100]).tolist(),closure=plans[name]['records'],all_z_exact=True,below3m_exact=True))
        after=snapshot();assert all(before[n]==after[n] for n in before if n not in names)
        assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['source_sha256']
        write(H/'source-before.json',before);write(H/'source-readback.json',after);write(H/'fragment-layout.json',cells)
        r=dict(result='CLIFF_RELIEF_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],records=records,objects=840,plants=822,unchanged_objects=838,all822_plants_exact=True,all840_poses_exact=True,shared_position_comparisons=count,arch_and_shore_exact=True,v3_geometry_and_roles_bit_exact=True,retained=False,author_sha256=sha(Path(__file__)),config_sha256=sha(H/'config.json'),field_sha256=sha(H/'field.py'))
        write(H/'manifest.json',r);return r
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records))
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
