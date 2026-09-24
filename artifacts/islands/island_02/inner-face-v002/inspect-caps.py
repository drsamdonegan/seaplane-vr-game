from pathlib import Path
import bpy,numpy as np,runpy,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty and 'canopy-v023' in bpy.data.filepath
    G=runpy.run_path(str(OUT.parent/'massing-v032/author-qualified-source.py'));a=G['array']
    ring=runpy.run_path(str(OUT.parent/'lagoon-wall-v003/rebuild-caps.py'))['ring'];records=[]
    for suffix,col in [('02',144),('03',0)]:
        o=bpy.data.objects['SM_Island02_Sector_'+suffix];m=o.data;v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);at=abs(theta-theta[col*232])<1e-6;mask=np.all(at[f],axis=1)
        nf=f[~mask];edges=np.sort(np.concatenate([nf[:,[0,1]],nf[:,[1,2]],nf[:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True)
        boundary=ring(unique[(count==1)&np.all(at[unique],axis=1)].tolist());capverts=np.unique(f[mask]);interior=np.setdiff1d(capverts,boundary)
        records.append(dict(name=o.name,column=col,cap_faces=int(mask.sum()),boundary_vertices=len(boundary),interior_vertices=interior.tolist(),all_materials=[x.name for x in m.materials],custom_normals=m.has_custom_normals))
    r=dict(result='SHARED_CAPS_INSPECTED',records=records);(OUT/'cap-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
