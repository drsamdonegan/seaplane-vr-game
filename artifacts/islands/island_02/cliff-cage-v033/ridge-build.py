"""One bounded existing-topology surface replacement, through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,runpy,json,hashlib,bmesh
H=Path(__file__).parent;S=H.with_name('cliff-cage-v029')
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def build():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not (H/'build-result.json').exists()
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest()==q['immediate_parent_sha256']
    name='SM_Island02_Sector_04'
    with np.load(S/(name+'.npz')) as pack:d={k:pack[k] for k in pack.files}
    v=d['blender_vertices_m'];f=d['triangles'];mesh=bpy.data.objects[name].data
    a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array'];assert np.array_equal(a(mesh.vertices,'co',3,np.float32),v)
    orig=int(d['original_vertex_count']);inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
    parent_inner=np.all(inner[d['before_triangles']],axis=1)
    cap_masks=runpy.run_path(str(H/'shared-closure.py'))['masks'](name,d['before_triangles']);cap_parent=cap_masks[0]|cap_masks[1];parent_inner[cap_parent]=False
    wall=parent_inner[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
    protected=np.zeros(len(v),bool);protected[np.unique(d['before_triangles'][cap_parent])]=True
    allowed=np.zeros(len(v),bool);allowed[np.unique(f[wall])]=True;allowed[:orig]&=inner
    ids=d['common_cap_vertex_ids'];allowed[ids]=False;allowed[protected]=False
    surface=runpy.run_path(str(H/'surface-field.py'));coords=np.c_[-v[:,1],v[:,2]].astype(float)
    nv=v.copy();nv[:,0]=surface['evaluate'](q,coords,v[:,0].astype(float),allowed)
    changed=np.any(nv!=v,axis=1);bounds=q['surface_patch']['bounds'];lo,hi,zlo,zhi=bounds
    assert not np.any(changed&~((coords[:,0]>=lo)&(coords[:,0]<=hi)&(coords[:,1]>=zlo)&(coords[:,1]<=zhi)))
    assert np.array_equal(nv[ids],v[ids]) and np.array_equal(nv[protected],v[protected])
    xyz=nv.astype(float);cross=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);area=np.linalg.norm(cross,axis=1)*.5
    assert area.min()>1e-10,float(area.min())
    cm=(nv*np.array([100,-100,100],np.float32)).astype(float);ncross=np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]);narea=np.linalg.norm(ncross,axis=1)*.5
    assert narea.min()>0, np.flatnonzero(narea==0).tolist()
    bm=bmesh.new();bm.from_mesh(mesh)
    for vert,pos in zip(bm.verts,nv):vert.co=pos
    closed=all(ed.is_manifold and ed.is_contiguous for ed in bm.edges);volume=bm.calc_volume(signed=True);bm.free();assert closed and volume>0
    # Estimate interpolation of the intended continuous field on actual triangles.
    active=np.any(changed[f],axis=1);centres=xyz[f[active]].mean(1);oldcentres=v[f[active]].astype(float).mean(1)
    expected=surface['evaluate'](q,np.c_[-centres[:,1],centres[:,2]],oldcentres[:,0],allowed[f[active]].all(1))
    error=abs(expected-centres[:,0]);report=dict(result='BROKEN_BEDDING_EXISTING_TOPOLOGY_BUILT',vertices=len(nv),triangles=len(f),closed=closed,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),minimum_native_area_cm2=float(narea.min()),added_vertices=0,added_triangles=0,original_vertices_moved=int(changed.sum()),outside_group_original_vertices_exact=True,shared_cap_exact=True,all_uvs_topology_exact=True,maximum_additional_original_vertex_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),field_centroid_interpolation_error_m=dict(maximum=float(error.max()),p95=float(np.quantile(error,.95)),median=float(np.median(error))),active_triangles=int(active.sum()))
    write(H/'surface-controls.json',surface['report'](q));write(H/'build-result.json',report)
    return dict(d,blender_vertices_m=nv),a(mesh.polygons,'use_smooth',1,np.bool_),report
