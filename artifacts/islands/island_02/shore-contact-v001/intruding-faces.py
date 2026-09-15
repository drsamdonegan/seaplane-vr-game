from pathlib import Path
import bpy,numpy as np,json
def run():
    rows=[]
    for s,c in ((2,144),(3,144)):
        m=bpy.data.objects[f'SM_Island02_Sector_{s:02d}'].data
        v=np.array([tuple(x.co) for x in m.vertices],np.float32)
        f=np.array([tuple(x.vertices) for x in m.polygons])
        xy=v[:,:2]*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);radius=np.linalg.norm(xy,axis=1)
        at=abs(theta-theta[c*232])<1e-6;caps=np.flatnonzero(np.all(at[f],axis=1));hits=[]
        z=1.
        for i in caps:
            t=f[i]
            for k,j in ((0,1),(1,2),(2,0)):
                a,b=int(t[k]),int(t[j]);az,bz=v[a,2],v[b,2]
                if (az<=z<bz) or (bz<=z<az):hits.append((float(radius[a]+(z-az)/(bz-az)*(radius[b]-radius[a])),int(i),a,b))
        nearest=sorted(hits)[:3];faces=[]
        for r,i,a,b in nearest:
            adj=np.flatnonzero(np.isin(f,[a,b]).sum(1)==2)
            faces.append(dict(radius=r,face=i,vertices=f[i].tolist(),coords=v[f[i]].tolist(),cross_edge=[a,b],adjacent=[dict(face=int(j),vertices=f[j].tolist(),coords=v[f[j]].tolist()) for j in adj]))
        rows.append(dict(sector=s,column=c,faces=faces))
    (Path(__file__).parent/'intruding-faces.json').write_text(json.dumps(rows,indent=2)+'\n');return {'rows':rows}
