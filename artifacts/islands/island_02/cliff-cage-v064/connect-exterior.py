"""Remove internal closures using complete shared vertex sets, retaining exterior faces.

Some canonical adjacent caps use different triangle diagonals. Exact duplicate removal
alone leaves96 edges with the wrong incidence. This study requires a closed, wound
combined exterior and independent finite crossing screens before any candidate save.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os
H=Path(__file__).parent
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty
    started=time.monotonic();d=np.load(H/'exterior-union.npz');ref=d['reference_vertices'];new=d['scan_vertices'];f=d['all_triangles'];owner=d['all_source_mesh'];sourceface=d['all_source_face'];names=json.loads((H/'exterior-diagnosis.json').read_text())['names'];remove=np.zeros(len(f),bool);pairs=[]
    for i in range(len(names)-1):
        if names[i:i+2]==['SM_Island02_Sector_04','SM_Island02_Sector_05']:continue
        ia=np.flatnonzero(owner==i);ib=np.flatnonzero(owner==i+1);common=np.intersect1d(np.unique(f[ia]),np.unique(f[ib]));marked=np.zeros(len(ref),bool);marked[common]=True
        a=ia[np.all(marked[f[ia]],axis=1)];b=ib[np.all(marked[f[ib]],axis=1)];assert len(a)>0 and len(b)>0;remove[a]=True;remove[b]=True
        pairs.append(dict(first=names[i],second=names[i+1],shared_vertices=len(common),removed_faces=[len(a),len(b)],source_faces_first=sourceface[a].tolist(),source_faces_second=sourceface[b].tolist()))
    ext=f[~remove];topology=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](ext)
    result=dict(result='CONNECTED_EXTERIOR64_DIAGNOSIS',pid=os.getpid(),names=names,interfaces=pairs,removed_faces=int(remove.sum()),exterior_triangles=len(ext),topology=topology,source_saved=False,native_accepted=False,source63_clean=not bpy.data.is_dirty)
    np.savez_compressed(H/'connected-exterior.npz',reference_vertices=ref,scan_vertices=new,triangles=ext,source_mesh=owner[~remove],source_face=sourceface[~remove],removed_mesh=owner[remove],removed_face=sourceface[remove])
    write('connected-progress.json',dict(result,stage='topology'))
    if not topology['not_two'] and not topology['bad_winding']:
        screen=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen']
        for label,v in [('baseline63',ref),('scan-beds',new)]:
            hits,tested=screen(v,ext);result[label]=dict(proper_intersections=hits,count=len(hits),nonadjacent_pairs_tested=tested);write('connected-progress.json',dict(result,stage=label,elapsed=time.monotonic()-started))
    result['elapsed']=time.monotonic()-started;write('connected-diagnosis.json',result)
    return {k:v for k,v in result.items() if k not in ['baseline63','scan-beds','interfaces']}|{label:dict(count=result[label]['count'],tested=result[label]['nonadjacent_pairs_tested']) for label in ['baseline63','scan-beds'] if label in result}|dict(interfaces=[dict(first=p['first'],second=p['second'],shared_vertices=p['shared_vertices'],removed_faces=p['removed_faces']) for p in pairs])
