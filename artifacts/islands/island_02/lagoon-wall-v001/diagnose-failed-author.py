from pathlib import Path
import bpy, bmesh, numpy as np, json, hashlib, os
OUT=Path(__file__).parent
def run():
    base=np.load(OUT/'retained-arrays.npz');rows=[]
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if not o.name.startswith('SM_Island02_Sector_'):continue
        m=o.data;v=np.array([tuple(x.co) for x in m.vertices],np.float32);old=base[o.name+'_vertices']
        changed=np.any(v!=old,axis=1)
        if not changed.any():continue
        bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
        areas=np.array([f.calc_area() for f in bm.faces]);indices=np.argsort(areas)[:5]
        bm.faces.ensure_lookup_table()
        faces=[dict(index=int(i),area=float(areas[i]),ids=[v.index for v in bm.faces[int(i)].verts]) for i in indices]
        for f in faces:
            f['old']=old[f['ids']].tolist();f['new']=v[f['ids']].tolist()
        rows.append(dict(name=o.name,changed=int(changed.sum()),nonmanifold=sum(not e.is_manifold for e in bm.edges),noncontiguous=sum(not e.is_contiguous for e in bm.edges),volume=bm.calc_volume(signed=True),minimum_area=float(areas.min()),faces=faces))
        bm.free()
    report=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects),candidate_saved=(OUT/'DriftwoodCove_LagoonWall.blend').exists(),changed=rows)
    (OUT/'author-failure-diagnosis.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
