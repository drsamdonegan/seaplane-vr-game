"""Read actual V34 low shore faces/roles and guide cross-sections via Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
SOURCE=HERE.with_name('canopy-v025')/'DriftwoodCove_Canopy.blend'
SOURCE_SHA='2c8366d30b597341eb7d6ef7d6122e5f4fdcb655f16ac74ea6387599be1dfbc6'
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,w,dtype):
    a=np.empty(len(c)*w,dtype);c.foreach_get(k,a);return a.reshape(-1,w) if w>1 else a
def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==SOURCE_SHA
    assert len(bpy.data.objects)==840 and sum(o.name.startswith('Island02_Tree_') for o in bpy.data.objects)==822
    names=[f'SM_Island02_Sector_{i:02d}' for i in range(16)]+['SM_Island02_LagoonFloor','SM_Island02_EntranceArch'];records=[];profiles=[]
    datafolder=HERE/'low-shore-inputs';datafolder.mkdir(exist_ok=False)
    for name in names:
        o=bpy.data.objects[name];m=o.data;v=array(m.vertices,'co',3,np.float32);f=array(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=array(m.polygons,'material_index',1,np.int32)
        native=np.load(HERE.with_name('massing-v034')/(name+'.npz'));assert np.array_equal(v,native['blender_vertices_m']) and np.array_equal(f,native['triangles'])
        assert np.array_equal(np.asarray(o.matrix_world),np.eye(4)) and not o.modifiers
        xyz=v*np.array([1,-1,1],np.float32);c=array(m.polygons,'center',3,np.float32)*[1,-1,1];n=array(m.polygons,'normal',3,np.float32)*[1,-1,1];area=array(m.polygons,'area',1,np.float32)
        radial=np.linalg.norm(c[:,:2]-[0,161.16],axis=1);z=xyz[f,2]
        selected=(z.min(1)<8)&(z.max(1)>-5)&(radial<120)&(c[:,1]>85)
        dest=datafolder/(name+'.npz');np.savez_compressed(dest,vertices_m=xyz,triangles=f[selected],roles=roles[selected],centres_m=c[selected],normals=n[selected],area_m2=area[selected])
        counts=[]
        for i,mat in enumerate(m.materials):
            ids=selected&(roles==i)
            if not ids.any():continue
            dry=ids&(c[:,2]>=0)&(c[:,2]<3);points=xyz[np.unique(f[ids])]
            counts.append(dict(role=mat.name,low_triangles=int(ids.sum()),low_area_m2=float(area[ids].sum()),dry_low_area_m2=float(area[dry].sum()),bounds_m=[points.min(0).tolist(),points.max(0).tolist()],dry_normal_z_quantiles=np.quantile(n[dry,2],[0,.25,.5,.75,1]).tolist() if dry.any() else []))
        records.append(dict(name=name,triangles=len(f),low_triangles=int(selected.sum()),roles=counts,arrays_sha256=sha(dest)))
        if name.startswith('SM_Island02_Sector_'):
            # Historical guide topology is only reported, never trusted as an edit mask.
            g=xyz[:33640].reshape(145,232,3)
            for col in (0,36,72,108,144):profiles.append(dict(name=name,column=col,first8=g[col,:8].tolist()))
    result=dict(result='CURRENT_LOW_SHORE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=SOURCE_SHA,objects=840,plants=822,records=records,scene_unchanged=True)
    assert not bpy.data.is_dirty and sha(SOURCE)==SOURCE_SHA
    (HERE/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');(HERE/'profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
    return dict(result=result['result'],pid=os.getpid(),objects=840,plants=822,sections=len(records),low_triangles=sum(x['low_triangles'] for x in records),source_unchanged=True)
