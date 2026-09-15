from pathlib import Path
import bpy,numpy as np,json,hashlib,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
    source=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    o=bpy.data.objects['SM_Island02_Sector_08'];m=o.data;v=np.array([tuple(x.co) for x in m.vertices],np.float32);f=np.array([tuple(x.vertices) for x in m.polygons],np.int32)
    base=np.load(ROOT/'artifacts/islands/island_02/massing-v030/SM_Island02_Sector_08.npz');assert np.array_equal(v,base['blender_vertices_m'])
    centres=v[f].mean(1);normal=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(normal,axis=1)*.5;normal/=2*area[:,None]
    selected=(centres[:,0]>-30)&(centres[:,0]<-8)&(centres[:,1]<-220)&(centres[:,1]>-249)&(centres[:,2]>.35)&(centres[:,2]<7)
    indices=np.flatnonzero(selected);mi=np.array([x.material_index for x in m.polygons]);sm=np.array([x.use_smooth for x in m.polygons])
    rows=[]
    for lo,hi in ((.35,2.4),(2.4,3.3),(3.3,4.5),(4.5,7)):
        ids=indices[(centres[indices,2]>=lo)&(centres[indices,2]<hi)]
        rows.append(dict(z_range_m=[lo,hi],triangles=len(ids),area_m2=float(area[ids].sum()),largest_area_m2=float(area[ids].max(initial=0)),smooth_faces=int(sm[ids].sum()),material_roles={str(int(k)):int(np.sum(mi[ids]==k)) for k in np.unique(mi[ids])},large_faces=[dict(index=int(i),vertices=v[f[i]].tolist(),normal=normal[i].tolist(),area=float(area[i]),material=int(mi[i])) for i in ids[np.argsort(area[ids])[-6:]]]))
    grid=v[:33640].reshape(145,232,3);profile=[]
    for x in (-10,-15,-20,-25,-28):
        c=int(np.argmin(abs(grid[:,3,0]-x)));xy=grid[c,:,:2]*[1,-1]-[0,161.16];r=np.linalg.norm(xy,axis=1)
        profile.append(dict(column=c,foot_x_m=float(grid[c,3,0]),rows=[dict(row=i,z=float(grid[c,i,2]),radius=float(r[i]),position=grid[c,i].tolist()) for i in range(25)]))
    np.savez_compressed(OUT/'inspected-mesh.npz',vertices=v,faces=f,selected_faces=indices,material_indices=mi,smooth=sm)
    report=dict(result='RETAINED_LOCAL_FOOT_INSPECTED',pid=os.getpid(),objects=len(bpy.data.objects),mesh=o.name,triangles=len(f),vertices=len(v),materials=[x.name for x in m.materials],bands=rows,profiles=profile)
    (OUT/'inspection.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='profiles'}
