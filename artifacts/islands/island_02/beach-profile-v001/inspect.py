"""Read the retained source's actual lagoon beach profiles and face roles."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,math
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
    source=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    digest=hashlib.sha256(source.read_bytes()).hexdigest();assert digest=='b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    records=[];profiles=[]
    for sector in range(16):
        o=bpy.data.objects[f'SM_Island02_Sector_{sector:02d}'];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32)
        canonical=np.load(ROOT/'artifacts/islands/island_02/massing-v030'/(o.name+'.npz'))['blender_vertices_m'];assert np.array_equal(v,canonical)
        g=v[:33640].reshape(145,232,3);xy=g[:,:,:2]*[1,-1]-[0,161.16];radius=np.linalg.norm(xy,axis=2)
        width=radius[:,3]-radius[:,2];slope=np.degrees(np.arctan2(g[:,3,2]-g[:,2,2],width))
        mats={str(i):m.name for i,m in enumerate(o.data.materials)};rolecounts={str(i):0 for i in mats}
        for poly in o.data.polygons:rolecounts[str(poly.material_index)]+=1
        records.append(dict(name=o.name,materials=mats,face_counts=rolecounts,beach_width_m=[float(width.min()),float(width.max())],beach_slope_deg=[float(slope.min()),float(slope.max())],narrow_columns_under3m=int((width<3).sum())))
        for col in (0,36,72,108,144):
            profiles.append(dict(sector=sector,column=col,guide_vertices_unreal_local_m=(g[col,:8]*[1,-1,1]).tolist(),beach_width_m=float(width[col]),beach_slope_deg=float(slope[col])))
    assert len(bpy.data.objects)==840 and sum(o.name.startswith('Island02_Tree_') for o in bpy.data.objects)==822
    result=dict(result='BEACH_PROFILE_INSPECT_PASS',pid=os.getpid(),source_sha256=digest,objects=840,plants=822,records=records)
    (OUT/'inspection.json').write_text(json.dumps(result,indent=2)+'\n');(OUT/'profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
    return result
