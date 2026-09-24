"""Expand the limestone treatment through Blender MCP, on exact saved35 topology."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,bmesh
H=Path(__file__).parent;S=H.with_name('cliff-cage-v035')
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def build():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not (H/'build-result.json').exists()
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest()==q['immediate_parent_sha256']
    name='SM_Island02_Sector_04'
    with np.load(S/(name+'.npz')) as pack:d={k:pack[k] for k in pack.files}
    survey=np.load(H/'macro-survey.npz');v=d['blender_vertices_m'];f=d['triangles'];mesh=bpy.data.objects[name].data
    a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array'];assert np.array_equal(a(mesh.vertices,'co',3,np.float32),v)
    surface=runpy.run_path(str(H/'surface-field.py'));previous=runpy.run_path(str(S/'surface-field.py'));oldq=json.loads((S/'config.json').read_text());coords=np.c_[-v[:,1],v[:,2]].astype(float)
    oldtarget,oldweight=previous['field'](oldq,coords);target,weight=surface['field'](q,coords)
    eligible=survey['allowed'].copy()
    # Inner-wall faces share boundary vertices with the protected exterior caps.
    # Excluding cap faces alone is insufficient: preserve every incident vertex.
    cap_masks=runpy.run_path(str(H/'shared-closure.py'))['masks'](name,d['before_triangles'])
    protected=np.unique(d['before_triangles'][cap_masks[0]|cap_masks[1]])
    eligible[protected]=False
    # Fade before the external end, rather than leave an abrupt stationary ring.
    u=survey['u'];external_u=float(np.median(u[np.unique(d['before_triangles'][cap_masks[0]])]))
    weight*=surface['smooth'](0,3,abs(u-external_u))*eligible*(1-oldweight)
    # Keep a small amount of existing relief to preserve sub-float32 face separation.
    strength=weight*(1-q['macro_surface']['retained_fine_fraction']);nv=v.copy();nv[:,0]=v[:,0]+strength*(target-v[:,0])
    changed=np.any(nv!=v,axis=1);assert not np.any(changed&~eligible)
    assert np.array_equal(nv[d['common_cap_vertex_ids']],v[d['common_cap_vertex_ids']]) and np.array_equal(nv[:,1:],v[:,1:])
    tri=nv[f].astype(float);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;assert area.min()>1e-10,float(area.min())
    cm=(nv*np.array([100,-100,100],np.float32)).astype(float);narea=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)*.5;assert narea.min()>0,np.flatnonzero(narea==0).tolist()
    bm=bmesh.new();bm.from_mesh(mesh)
    for vert,pos in zip(bm.verts,nv):vert.co=pos
    closed=all(ed.is_manifold and ed.is_contiguous for ed in bm.edges);volume=bm.calc_volume(signed=True);bm.free();assert closed and volume>0
    report=dict(result='EXPANDED_CURVED_LIMESTONE_BUILT',vertices=len(nv),triangles=len(f),closed=closed,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),minimum_native_area_cm2=float(narea.min()),added_vertices=0,added_triangles=0,vertices_moved=int(changed.sum()),maximum_additional_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),shared_cap_exact=True,all_topology_uv_roles_exact35=True,outside_patch_exact35=True,existing35_core_exact=bool(np.array_equal(nv[oldweight==1],v[oldweight==1])))
    write(H/'surface-controls.json',surface['report'](q));write(H/'build-result.json',report)
    return dict(d,blender_vertices_m=nv),a(mesh.polygons,'use_smooth',1,np.bool_),report
