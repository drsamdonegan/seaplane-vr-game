"""Identify buried closures from their authoring lineage, not shared coordinates.

Read-only diagnostic. Refined neighbouring panels have different cap interiors;
coordinate membership therefore cannot identify their complete closing surface.
"""
from pathlib import Path
import numpy as np,json,runpy,bpy,time
H=Path(__file__).parent
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty
    started=time.monotonic();d=np.load(H/'exterior-union.npz');v=d['reference_vertices'];f=d['all_triangles'];owner=d['all_source_mesh'];sf=d['all_source_face'];names=json.loads((H/'exterior-diagnosis.json').read_text())['names'];remove=np.zeros(len(f),bool);remove[d['removed_union_faces'].ravel()]=True;rows=[]
    masks=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))['masks']
    for i,name in enumerate(names):
        ids=np.flatnonzero(owner==i);n=int(name[-2:]);m=np.zeros(len(ids),bool)
        if n in [4,5]:
            a=np.load(H.with_name('cliff-cage-v063')/(name+'.npz'));mask=masks(name,a['before_triangles'])[0 if n==4 else 1];m=mask[a['parent_faces']]
            assert len(m)==len(ids)
        elif n in [6,9]:
            # lagoon-wall-v001/rebuild-caps.py retains every exterior face,
            # then appends two CDT disks of459 faces (461 boundary vertices).
            assert len(ids)>918
            if n==6:m[-918:-459]=True
            else:m[-459:]=True
        elif n not in [7,8]:
            assert len(ids)==67856
            # Original145x232 chart with232-face side disks.
            left=np.r_[67392,np.arange(67394,67625)];right=np.r_[67393,np.arange(67625,67856)]
            if n!=3:m[left]=True
            if n!=13:m[right]=True
        remove[ids[m]]=True;rows.append(dict(name=name,removed_faces=int(m.sum()),source_face_ids=sf[ids[m]].tolist()))
    ext=f[~remove];top=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](ext)
    e=np.concatenate([ext[:,[0,1]],ext[:,[1,2]],ext[:,[2,0]]]);u,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True);boundary=u[c==1]
    np.savez_compressed(H/'lineage-exterior2.npz',reference_vertices=v,scan_vertices=d['scan_vertices'],triangles=ext,source_mesh=owner[~remove],source_face=sf[~remove],boundary_edges=boundary,removed_mesh=owner[remove],removed_face=sf[remove])
    result=dict(result='LINEAGE_EXTERIOR64_DIAGNOSIS',removed_faces=int(remove.sum()),triangles=len(ext),topology=top,boundary_edges=len(boundary),records=rows,source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started)
    write('lineage-exterior2-review.json',result)
    return {k:x for k,x in result.items() if k!='records'}|dict(records=[dict(name=r['name'],removed=r['removed_faces']) for r in rows])
