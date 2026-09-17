"""Read-only diagnostic: compare cyclic vertex orders for failing flat normals."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v035');source=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    expected=json.loads((H/'config.json').read_text())['immediate_parent_sha256'];assert sha(source)==expected and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    proof=json.loads((H/'construction-cache.json').read_text());assert sha(H/'construction-cache.npz')==proof['cache_sha256']
    a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array'];records=[]
    try:
        with np.load(H/'construction-cache.npz') as pack:v=pack['blender_vertices_m'];f=pack['triangles'];smooth=pack['construction_smooth']
        m=bpy.data.meshes.new('NormalPrecisionProbe');m.from_pydata(v.tolist(),[],f.tolist());m.polygons.foreach_set('use_smooth',smooth);m.update()
        old=bpy.data.objects['SM_Island02_Sector_04'].data;old_flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in old.edges};edges=a(m.edges,'vertices',2,np.int32);m.edges.foreach_set('use_edge_sharp',np.array([old_flags.get(tuple(sorted(e)),False) for e in edges]));m.update()
        xyz=v.astype(float);n=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None];ids=np.flatnonzero(~smooth);wanted=np.zeros((len(f),3,3),np.float32);wanted[ids]=n[ids,None,:]
        m.normals_split_custom_set(wanted.reshape(-1,3).tolist());m.update();actual=a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3).astype(float);actual/=np.linalg.norm(actual,axis=2)[:,:,None]
        err=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',actual[ids],n[ids]),-1,1)));bad=ids[err.max(1)>=.1];assert 0<len(bad)<=16
        for face in bad:
            points=v[f[face]];tests=[]
            for rotation in range(3):
                indices=np.roll(np.arange(3),-rotation);small=bpy.data.meshes.new('IsolatedNormalProbe');small.from_pydata(points.tolist(),[],[indices.tolist()]);small.update()
                automatic=np.array(small.polygons[0].normal,float);automatic/=np.linalg.norm(automatic)
                small.normals_split_custom_set(np.tile(n[face],(3,1)).tolist());small.update();result=np.array([tuple(c.vector) for c in small.corner_normals],float);result/=np.linalg.norm(result,axis=1)[:,None]
                tests.append(dict(rotation=rotation,automatic_error_degrees=float(np.degrees(np.arccos(np.clip(automatic@n[face],-1,1)))),corner_error_degrees=float(np.degrees(np.arccos(np.clip(result@n[face],-1,1))).max())))
                bpy.data.meshes.remove(small)
            records.append(dict(face=int(face),vertices=f[face].tolist(),positions=points.tolist(),whole_mesh_error_degrees=float(err[np.where(ids==face)[0][0]].max()),isolated_cyclic_tests=tests,best_rotation=min(tests,key=lambda t:t['corner_error_degrees'])['rotation']))
        bpy.data.meshes.remove(m)
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(source)==expected
    result=dict(result='FLAT_NORMAL_CYCLIC_ORDER_DIAGNOSIS',source_unchanged=True,source_sha256=expected,records=records);(H/'normal-probe.json').write_text(json.dumps(result,indent=2)+'\n');return result
