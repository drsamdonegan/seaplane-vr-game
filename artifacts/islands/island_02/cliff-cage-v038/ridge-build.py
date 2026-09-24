"""Shape only the new37 interior vertices; preserve topology, UVs and interfaces."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v037')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def build(write_report=True):
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256']
    with np.load(S/'SM_Island02_Sector_04.npz') as pack:d={k:pack[k].copy() for k in pack.files}
    ov=d['blender_vertices_m'].copy();v=ov.astype(float);f=d['triangles'];start=len(v)-len(d['retopology_vertex_source_faces']);ids=np.arange(start,len(v));yz=np.c_[-v[ids,1],v[ids,2]]
    pf=f[d['retopology_faces']];edges=np.sort(np.concatenate([pf[:,[0,1]],pf[:,[1,2]],pf[:,[2,0]]]),axis=1);edge,count=np.unique(edges,axis=0,return_counts=True);boundary=edge[count==1]
    assert len(boundary)==1167 and np.array_equal(np.unique(boundary),np.sort(d['retopology_boundary_vertices']))
    distance=np.full(len(ids),np.inf)
    for e in boundary:
        a=v[e[0],[1,2]]*[-1,1];b=v[e[1],[1,2]]*[-1,1];ab=b-a;t=np.clip((yz-a)@ab/(ab@ab),0,1);distance=np.minimum(distance,np.linalg.norm(yz-(a+t[:,None]*ab),axis=1))
    w=np.clip(distance/q['weathering']['boundary_blend_m'],0,1);w=w*w*(3-2*w)
    oldq=json.loads((S/'config.json').read_text());oldfield=runpy.run_path(str(S/'surface-field.py'))['field'];newfield=runpy.run_path(str(H/'surface-field.py'))['field']
    delta=(newfield(q,yz)-oldfield(oldq,yz))*w;v[ids,0]+=delta;d['blender_vertices_m']=v.astype(np.float32);v=d['blender_vertices_m'].astype(float)
    assert np.array_equal(v[:start],ov[:start]) and np.array_equal(v[:,1:],ov[:,1:])
    maxmove=float(abs(v-ov).max());assert maxmove<=q['weathering']['maximum_additional_displacement_m']
    xyz=v[f];cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);areas=np.linalg.norm(cross,axis=1)*.5;oldxyz=ov[f].astype(float);oldcross=np.cross(oldxyz[:,1]-oldxyz[:,0],oldxyz[:,2]-oldxyz[:,0]);dots=np.einsum('ij,ij->i',cross,oldcross)
    assert areas.min()>1e-10 and np.all(dots>0)
    cm=(d['blender_vertices_m']*np.array([100,-100,100],np.float32)).astype(float);nxyz=cm[f];na=np.linalg.norm(np.cross(nxyz[:,1]-nxyz[:,0],nxyz[:,2]-nxyz[:,0]),axis=1)*.5;assert na.min()>0
    volume=float(np.einsum('ij,ij->i',xyz[:,0],np.cross(xyz[:,1],xyz[:,2])).sum()/6);assert volume>0
    o=bpy.data.objects['SM_Island02_Sector_04'];smooth=np.empty(len(f),bool);o.data.polygons.foreach_get('use_smooth',smooth);assert len(o.data.polygons)==len(f)
    report=dict(result='STAGGERED_BEDDING_AND_FRACTURES_BUILT',source_parent_sha256=sha(source),vertices=len(v),triangles=len(f),closed=True,volume_m3=volume,minimum_triangle_area_m2=float(areas.min()),minimum_native_area_cm2=float(na.min()),added_vertices=0,added_triangles=0,moved_vertices=int(np.any(v!=ov,axis=1).sum()),maximum_additional_displacement_m=maxmove,protected_preexisting_vertices=start,exact_boundary_vertices=len(np.unique(boundary)),y_z_topology_uv_exact37=True,normal_orientation_reversals=int((dots<=0).sum()),maximum_field_delta_m=float(abs(delta).max()),geometry_scope='Only37 inserted interior vertex X coordinates; all boundary positions, topology and UVs exact.')
    if write_report:write(H/'build-result.json',report)
    return d,smooth,report
def survey():
    d,s,r=build(False);r=dict(r,result='READ_ONLY_WEATHERING_PROPOSAL',source_unchanged=True);write(H/'proposal.json',r);return r
