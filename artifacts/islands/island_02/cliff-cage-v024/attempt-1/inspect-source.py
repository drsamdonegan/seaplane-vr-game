"""Read current V35 inner-wall geometry through Blender MCP before any edit."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;ROOT=H.parents[3]
SOURCE=H.with_name('canopy-v026')/'DriftwoodCove_Canopy.blend'
SHA='6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a'

def run():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA and len(bpy.data.objects)==840
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    records=[]
    for i in (3,4,5,6):
        name=f'SM_Island02_Sector_{i:02d}';o=bpy.data.objects[name];m=o.data
        v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        d=np.load(H.with_name('massing-v035')/(name+'.npz'))
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles'])
        assert not o.modifiers and np.array_equal(np.asarray(o.matrix_world),np.eye(4))
        grid=v[:33640].reshape(145,232,3);xy=grid[:,:,:2]*[1,-1]-[0,161.16]
        theta=np.unwrap(np.arctan2(xy[:,:,1],xy[:,:,0]),axis=0);r=np.linalg.norm(xy,axis=2)
        edges=a(m.edges,'vertices',2,np.int32);sharp=a(m.edges,'use_edge_sharp',1,np.bool_)
        ids=np.zeros(len(v),bool);ids[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
        inner_edges=np.all(ids[edges],axis=1)
        records.append(dict(name=name,vertices=len(v),triangles=len(f),custom_normals=m.has_custom_normals,
            inner_z_monotonic=bool(np.all(np.diff(grid[:,3:132,2],axis=1)>0)),
            radial_spacing_u_m=np.quantile(np.linalg.norm(np.diff(grid[:,30,:2],axis=0),axis=1),[0,.5,1]).tolist(),
            vertical_spacing_m=np.quantile(np.diff(grid[:,3:132,2],axis=1),[0,.5,1]).tolist(),
            angles_at_midheight_degrees=np.degrees(theta[[0,-1],70]).tolist(),
            inner_edges=int(inner_edges.sum()),inner_sharp_edges=int((inner_edges&sharp).sum()),
            smooth_triangles=int(a(m.polygons,'use_smooth',1,np.bool_).sum()),
            inner_heights_m=[float(grid[:,3,2].min()),float(grid[:,131,2].max())]))
    assert not bpy.data.is_dirty
    result=dict(result='V35_INNER_RELIEF_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=SHA,objects=840,plants=822,records=records,unchanged=True)
    (H/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result
