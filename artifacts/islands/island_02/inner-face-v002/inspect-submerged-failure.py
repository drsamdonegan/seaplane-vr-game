from pathlib import Path
import bpy,numpy as np,runpy,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def run():
    G=runpy.run_path(str(OUT.parent/'massing-v032/author-qualified-source.py'));a=G['array'];rows=[]
    for suffix,col in [('02',144),('03',0)]:
        name='SM_Island02_Sector_'+suffix;o=bpy.data.objects[name];n=a(o.data.vertices,'co',3,np.float32);d=np.load(OUT.parent/'massing-v032'/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);mask=np.all((abs(theta-theta[col*232])<1e-6)[f],axis=1);changed=np.any(n!=v,axis=1)
        ids=np.flatnonzero(np.any(v[f,2]<=0,axis=1)&~mask&np.any(changed[f],axis=1))
        rows.append(dict(name=name,changed_vertices=int(changed.sum()),affected_faces=len(ids),examples=[dict(face=int(i),indices=f[i].tolist(),old=v[f[i]].tolist(),new=n[f[i]].tolist(),angles=np.degrees(theta[f[i]]).tolist()) for i in ids[:12]]))
    r=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,records=rows);(OUT/'submerged-failure-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
