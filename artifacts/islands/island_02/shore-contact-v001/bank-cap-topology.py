from pathlib import Path
import bpy,numpy as np,json
def run():
    rows=[]
    for s in range(16):
        m=bpy.data.objects[f'SM_Island02_Sector_{s:02d}'].data
        f=np.array([tuple(p.vertices) for p in m.polygons])
        for c in (0,144):
            if (s,c) in ((0,0),(15,144)):continue
            ids=np.array([c*232+i for i in (1,2,3)])
            found=np.flatnonzero(np.all(np.sort(f,axis=1)==ids,axis=1))
            adjacent=np.flatnonzero(np.isin(f,[ids[0],ids[2]]).sum(1)==2)
            rows.append(dict(sector=s,column=c,face=found.tolist(),edge_faces=[dict(id=int(i),vertices=f[i].tolist(),normal=list(m.polygons[int(i)].normal),smooth=m.polygons[int(i)].use_smooth) for i in adjacent]))
    (Path(__file__).parent/'bank-cap-topology.json').write_text(json.dumps(rows,indent=2)+'\n')
    return dict(examples=rows[3:9],count=len(rows),simple_caps=sum(len(x['face'])==1 and len(x['edge_faces'])==2 for x in rows))
