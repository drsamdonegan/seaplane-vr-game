"""Retain accepted geometry at measured folds while smoothing the wider lower wall."""
from pathlib import Path
import json,numpy as np,runpy
H=Path(__file__).parent
def run():
    diagnosis=json.loads((H/'cubic-crossing-diagnosis.json').read_text());rows=diagnosis['records'];polygons=[]
    for sector in ['04','05']:
        d=np.load(H/('cubic-SM_Island02_Sector_'+sector+'.npz'));polygons.append(d['reference_vertices'][d['triangles']])
    polygons=np.concatenate(polygons)
    boxes=[]
    for cluster in diagnosis['clusters']:
        lo,hi=np.array(cluster['bounds_yz']);chosen=[r for r in rows if np.all(np.array(r['center_yz'])>=lo-1e-8) and np.all(np.array(r['center_yz'])<=hi+1e-8)]
        faces=np.unique([f for r in chosen for f in r['faces']]);pts=polygons[faces].reshape(-1,3);yz=pts[:,1:]*[-1,1]
        boxes.append(dict(inner_min_yz=(yz.min(0)-.3).tolist(),inner_max_yz=(yz.max(0)+.3).tolist(),fade_m=.75,original_crossing_faces=faces.tolist()))
    config=H/'fold-collars.json';assert not config.exists();config.write_text(json.dumps(dict(folds=boxes,scope='Whole measured crossing triangles with0.3m margin;0.75m spatial fade to the continuous field. No individual vertex freezes or acceptance change.'),indent=2)+'\n')
    return runpy.run_path(str(H/'continuous-study.py'))['run']('cubic-collars',boxes)
