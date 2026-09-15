"""Blender MCP: restore inspected cap/exterior sharp edges; change no geometry."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());plan=json.loads((OUT/'edge-plan.json').read_text());parent=ROOT/q['parent'];target=OUT/q['candidate']
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty and sha(parent)==q['parent_sha256']==plan['source_sha256'] and not target.exists()
    G=runpy.run_path(str(OUT.parent/'massing-v032/author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            k=o.data.as_pointer()
            if k not in cache:cache[k]=G['signature'](o)
            result[o.name]=dict(cache[k],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840;records=[]
    for row in plan['records']:
        o=bpy.data.objects[row['name']];m=o.data;v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        uv=a(m.uv_layers.active.data,'uv',2,np.float32);roles=a(m.polygons,'material_index',1,np.int32);normals=a(m.corner_normals,'vector',3,np.float32)
        sharp=a(m.edges,'use_edge_sharp',1,np.bool_);edges={tuple(sorted(e.vertices)):e for e in m.edges};restore=[tuple(e) for e in row['edges_to_restore']]
        assert restore and all(not edges[e].use_edge_sharp for e in restore)
        for e in restore:edges[e].use_edge_sharp=True
        m.update();actual=a(m.corner_normals,'vector',3,np.float32);fan=np.isin(f.ravel(),np.unique(np.array(restore).ravel()))
        error=float(np.max(abs(actual[~fan]-normals[~fan])));assert error<1e-5
        assert np.count_nonzero(sharp!=a(m.edges,'use_edge_sharp',1,np.bool_))==len(restore)
        assert np.array_equal(v,a(m.vertices,'co',3,np.float32)) and np.array_equal(f,a(m.loops,'vertex_index',1,np.int32).reshape(-1,3))
        assert np.array_equal(uv,a(m.uv_layers.active.data,'uv',2,np.float32)) and np.array_equal(roles,a(m.polygons,'material_index',1,np.int32)) and not m.has_custom_normals
        records.append(dict(name=o.name,restored_sharp_edges=len(restore),incident_corners=int(fan.sum()),outside_incident_normals_max_error=error,normal_limit=1e-5,positions_topology_uv_roles_exact_to_V2=True,custom_normals=False))
    after=snapshot();names={r['name'] for r in records}
    assert all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    report=dict(result='CAP_EDGE_NORMAL_SEPARATION_SAVED_REOPENED',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],records=records,all840_geometry_uv_materials_poses_exact_to_V2=True,all822_plants_exact=True,unchanged_objects=838,source_reopened_exact=True,retained=False,author_sha256=sha(Path(__file__)),config_sha256=sha(OUT/'config.json'),plan_sha256=sha(OUT/'edge-plan.json'))
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n');return report
