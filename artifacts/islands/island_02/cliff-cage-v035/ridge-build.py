"""Change the bounded surface field on exact saved34 topology via Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,bmesh
H=Path(__file__).parent;S=H.with_name('cliff-cage-v034')
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def build():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not (H/'build-result.json').exists()
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest()==q['immediate_parent_sha256']
    name='SM_Island02_Sector_04'
    with np.load(S/(name+'.npz')) as pack:d={k:pack[k] for k in pack.files}
    v=d['blender_vertices_m'];f=d['triangles'];mesh=bpy.data.objects[name].data
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array'];assert np.array_equal(a(mesh.vertices,'co',3,np.float32),v)
    previous=runpy.run_path(str(S/'surface-field.py'));oldq=json.loads((S/'config.json').read_text());surface=runpy.run_path(str(H/'surface-field.py'));coords=np.c_[-v[:,1],v[:,2]].astype(float)
    oldtarget,oldweight=previous['field'](oldq,coords);target,weight=surface['field'](q,coords);assert np.array_equal(oldweight,weight)
    allowed=np.any(v!=d['parent29_surface_vertices'],axis=1);allowed[d['common_cap_vertex_ids']]=False
    nv=v.copy();nv[:,0]=v[:,0].astype(float)+allowed*weight*(target-oldtarget)
    changed=np.any(nv!=v,axis=1);lo,hi,zlo,zhi=q['surface_patch']['bounds'];assert not np.any(changed&~((coords[:,0]>=lo)&(coords[:,0]<=hi)&(coords[:,1]>=zlo)&(coords[:,1]<=zhi)))
    assert np.array_equal(nv[d['common_cap_vertex_ids']],v[d['common_cap_vertex_ids']]) and np.array_equal(nv[:,1:],v[:,1:])
    tri=nv[f].astype(float);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;assert area.min()>1e-10,float(area.min())
    cm=(nv*np.array([100,-100,100],np.float32)).astype(float);narea=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)*.5;assert narea.min()>0,np.flatnonzero(narea==0).tolist()
    bm=bmesh.new();bm.from_mesh(mesh)
    for vert,pos in zip(bm.verts,nv):vert.co=pos
    closed=all(ed.is_manifold and ed.is_contiguous for ed in bm.edges);volume=bm.calc_volume(signed=True);bm.free();assert closed and volume>0
    report=dict(result='STEPPED_LIMESTONE_EXISTING_TOPOLOGY_BUILT',vertices=len(nv),triangles=len(f),closed=closed,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),minimum_native_area_cm2=float(narea.min()),added_vertices=0,added_triangles=0,vertices_moved=int(changed.sum()),maximum_additional_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),shared_cap_exact=True,all_topology_uv_roles_exact34=True,outside_patch_exact34=True,same_feather_boundary=True)
    write(H/'surface-controls.json',surface['report'](q));write(H/'build-result.json',report)
    return dict(d,blender_vertices_m=nv),a(mesh.polygons,'use_smooth',1,np.bool_),report
