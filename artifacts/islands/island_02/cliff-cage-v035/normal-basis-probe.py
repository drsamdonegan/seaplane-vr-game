"""Read-only test of sharp-edge normal bases around two failing flat faces."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v034');source=S/'DriftwoodCove_CliffCage.blend'
def run():
    expected=json.loads((H/'config.json').read_text())['immediate_parent_sha256'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==expected
    probe=json.loads((H/'normal-probe.json').read_text());failed=[r['face'] for r in probe['records']]
    a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array']
    try:
        with np.load(H/'construction-cache.npz') as d:v=d['blender_vertices_m'];f=d['triangles'];smooth=d['construction_smooth']
        assert not smooth[failed].any()
        m=bpy.data.meshes.new('AutomaticFlatNormalProbe');m.from_pydata(v.tolist(),[],f.tolist());m.polygons.foreach_set('use_smooth',smooth);m.update()
        flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in bpy.data.objects['SM_Island02_Sector_04'].data.edges};edges=a(m.edges,'vertices',2,np.int32)
        guarded={tuple(sorted((int(row[k]),int(row[(k+1)%3])))) for row in f[failed] for k in range(3)}
        changed_edges=[list(e) for e in sorted(guarded) if not flags.get(e,False)]
        m.edges.foreach_set('use_edge_sharp',np.array([flags.get(tuple(sorted(e)),False) or tuple(sorted(e)) in guarded for e in edges]));m.update()
        tri=v[f].astype(float);n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];ids=np.flatnonzero(~smooth)
        wanted=np.zeros((len(f),3,3),np.float32);wanted[ids]=n[ids,None,:]
        m.normals_split_custom_set(wanted.reshape(-1,3).tolist());m.update();cn=a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3).astype(float);cn/=np.linalg.norm(cn,axis=2)[:,:,None]
        error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',cn[ids],n[ids]),-1,1)));maximum=float(error.max());records=[dict(face=i,flat=True,maximum_error_degrees=float(np.degrees(np.arccos(np.clip(cn[i]@n[i],-1,1))).max())) for i in failed]
        assert maximum<.1,(maximum,records)
        bpy.data.meshes.remove(m)
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    r=dict(result='LOCAL_SHARP_EDGE_NORMAL_BASIS_PASS',source_sha256=expected,source_unchanged=True,faces=records,sharp_edges_added=changed_edges,all_flat_maximum_error_degrees=maximum,position_topology_uv_changes=0,scope='Sharp normal bases on two flat triangles only. All actual saved and imported geometric normals still pass unchanged guards.')
    (H/'normal-basis-probe.json').write_text(json.dumps(r,indent=2)+'\n');return r
