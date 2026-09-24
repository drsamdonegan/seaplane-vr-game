"""Read the complete canonical source and both closures of the main lagoon wall."""
from pathlib import Path
import bpy,numpy as np,runpy,json,hashlib,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
def run():
    source=ROOT/'artifacts/islands/island_02/canopy-v024/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='dabdc1180c4144ec8874b89126b108939223cada7fb3feb1ee9f969f4a8d4a81'
    G=runpy.run_path(str(HERE.parent/'massing-v033/author-qualified-source.py'));a=G['array'];rows=[]
    for sector in range(2,14):
        name=f'SM_Island02_Sector_{sector:02d}';o=bpy.data.objects[name];m=o.data;v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        expected=np.load(HERE.parent/'massing-v033'/(name+'.npz'));assert np.array_equal(v,expected['blender_vertices_m']) and np.array_equal(f,expected['triangles'])
        xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);caps=[]
        for col in (0,144):
            anchor=theta[col*232];at=abs(np.arctan2(np.sin(theta-anchor),np.cos(theta-anchor)))<1e-6;mask=np.all(at[f],axis=1)
            edges=np.sort(np.concatenate([f[mask][:,[0,1]],f[mask][:,[1,2]],f[mask][:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True)
            boundary=unique[count==1];vertices=np.unique(boundary);all_vertices=np.unique(f[mask]);flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in m.edges}
            caps.append(dict(column=col,angle_deg=float(np.degrees(anchor)),faces=int(mask.sum()),vertices=len(all_vertices),boundary_edges=len(boundary),boundary_vertices=len(vertices),interior_vertices=len(set(all_vertices)-set(vertices)),sharp_boundary_edges=sum(flags[tuple(e)] for e in boundary),boundary_vertex_ids=vertices.tolist()))
        grid=v[:33640].reshape(145,232,3)
        rows.append(dict(name=name,vertices=len(v),triangles=len(f),materials=[x.name for x in m.materials],uv_layers=[x.name for x in m.uv_layers],custom_normals=m.has_custom_normals,monotonic_columns=int((np.diff(grid[:,3:132,2],axis=1).min(1)>0).sum()),caps=caps))
    report=dict(result='MAIN_LAGOON_SOURCE_AND_CLOSURES_INSPECTED',pid=os.getpid(),source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),objects=len(bpy.data.objects),plants=sum(o.name.startswith('Island02_Tree_') for o in bpy.data.objects),selected=[o.name for o in bpy.context.selected_objects],rows=rows)
    (HERE/'source-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
    return dict(result=report['result'],pid=os.getpid(),objects=report['objects'],plants=report['plants'],rows=[dict(name=r['name'],vertices=r['vertices'],triangles=r['triangles'],monotonic_columns=r['monotonic_columns'],caps=[{k:v for k,v in c.items() if k!='boundary_vertex_ids'} for c in r['caps']]) for r in rows])
