"""Blender MCP: repair only the diagnosed Cage18 transition folds and shared cap ear."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,runpy,hashlib,math,traceback,os
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v018');R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def run():
    source=OLD/'DriftwoodCove_CliffCage.blend';target=H/source.name;q=json.loads((H/'config.json').read_text())
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not target.exists()
    assert sha(source)=='01619a67a4fa82f6e21e1a3b72ef301bc3c52a81a2a7ee802d96de10417678e6'
    proof=json.loads((H/'coupled-repair-screen.json').read_text());assert proof['source_sha256']==sha(source) and not any(x['proper_intersections'] for x in proof['geometry'])
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};out={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return json.loads(json.dumps(out))
    before=snapshot();assert len(before)==840
    ds,repairs=runpy.run_path(str(H/'repair-transitions.py'))['build'](repair_cap=True);assert repairs==proof['repairs'];records=[]
    try:
        for name,d in ds.items():
            old=np.load(OLD/(name+'.npz'));o=bpy.data.objects[name];m=o.data
            assert np.array_equal(a(m.vertices,'co',3,np.float32),old['blender_vertices_m']) and np.array_equal(a(m.loops,'vertex_index',1,np.int32).reshape(-1,3),old['triangles'])
            v=d['blender_vertices_m'];f=d['triangles'];smooth=a(m.polygons,'use_smooth',1,np.bool_);sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in m.edges};materials=list(m.materials)
            mesh=bpy.data.meshes.new(m.name+'_TransitionRepair');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
            for mat in materials:mesh.materials.append(mat)
            mesh.uv_layers.new(name=m.uv_layers.active.name).data.foreach_set('uv',d['uv'].ravel());mesh.polygons.foreach_set('material_index',d['roles']);mesh.polygons.foreach_set('use_smooth',smooth)
            edges=a(mesh.edges,'vertices',2,np.int32);flags=np.array([sharp.get(tuple(sorted(edge)),False) for edge in edges]);moved=np.any(v!=old['blender_vertices_m'],axis=1);affected=np.any(moved[edges],axis=1)
            bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update();bm.edges.ensure_lookup_table();angles=np.array([e.calc_face_angle(0.) for e in bm.edges]);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
            flags[affected]=angles[affected]>=math.radians(q['crease_angle_degrees']);mesh.edges.foreach_set('use_edge_sharp',flags);mesh.update()
            xyz=a(mesh.vertices,'co',3,np.float32).astype(float);area=np.linalg.norm(np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]),axis=1)*.5;assert closed and volume>0 and area.min()>1e-10
            assert np.array_equal(v[:int(d['original_vertex_count'])],old['blender_vertices_m'][:int(d['original_vertex_count'])])
            assert np.array_equal(v[:,2],old['blender_vertices_m'][:,2]) and np.linalg.norm(v-d['before_vertices'],axis=1).max()<q['maximum_displacement_m']
            normal=runpy.run_path(str(H/'apply-flat-normals.py'))['run'](mesh,v,f,smooth,d['before_vertices'],int(d['common_cap_face_count']));o.data=mesh
            if m.users==0:bpy.data.meshes.remove(m)
            d['corner_normals_blender']=normal['corner_normals_blender'];d['explicit_flat_normal_faces']=normal['explicit_flat_normal_faces'];np.savez_compressed(H/(name+'.npz'),**d)
            records.append(dict(name=name,changed=True,vertices=len(v),triangles=len(f),closed=closed,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),maximum_displacement_m=float(np.linalg.norm(v-d['before_vertices'],axis=1).max()),normal_correction=normal['report'],common_cap_triangles=int(d['common_cap_face_count']),original_vertices_exact_to_cage18=True,all_z_exact_to_cage18=True,local_repair_vertices=int(moved.sum())))
        after=snapshot();assert all(before[n]==after[n] for n in before if n not in ds) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
        canonical=json.loads((OLD/'source-before.json').read_text());assert all(canonical[n]==after[n] for n in canonical if n not in ds)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert snapshot()==after and not bpy.data.is_dirty and sha(R/q['source'])==q['source_sha256']
        write(H/'source-before.json',canonical);write(H/'source-readback.json',after)
        r=dict(result='LOCAL_TRANSITION_AND_CAP_REPAIR_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,repairs=repairs,objects=840,plants=822,unchanged_objects=838,all822_plants_exact=True,all840_poses_exact=True,arch_and_shore_exact=True,retained=False,full_AAA_complete=False)
        write(H/'manifest.json',r);return r
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
