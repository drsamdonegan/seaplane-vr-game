from pathlib import Path
import numpy as np,json,runpy
H=Path(__file__).parent;q=json.loads((H/'config.json').read_text());report=json.loads((H/'geometry-review.json').read_text());rows=[]
for r in report['records']:
    d=np.load(H/(r['name']+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];b=d['before_vertices'];c=runpy.run_path(str(H/'evaluator.py'))['diagnostic'](q,b,d['top_values'],d['stable_chart'])
    for pair in r['proper_intersections']:
        rows.append(dict(mesh=r['name'],faces=pair,vertices=f[pair].tolist(),before=b[f[pair]].tolist(),after=v[f[pair]].tolist(),blend_weight=c['weight'][f[pair]].tolist(),parents=d['parent_faces'][pair].tolist(),cage_faces=c['owner'][f[pair]].tolist()))
r=dict(result='CAGE_CROSSING_LOCATED',records=rows);(H/'crossing-diagnostic.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
