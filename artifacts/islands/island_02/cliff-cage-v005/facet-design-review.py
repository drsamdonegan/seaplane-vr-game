"""Explain the visible broad triangular pattern from actual saved control geometry."""
from pathlib import Path
import numpy as np,json,hashlib,runpy
H=Path(__file__).parent
d=np.load(H/'face-cage.npz');v=d['control_vertices_m'];f=d['control_triangles'];tri=v[f]
n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
assert len(f)%2==0
angles=np.degrees(np.arccos(np.clip(np.sum(n[::2]*n[1::2],axis=1),-1,1)))
rows=[]
for j,(a,b,angle) in enumerate(zip(f[::2],f[1::2],angles)):
    shared=sorted(int(x) for x in set(a)&set(b));assert len(shared)==2
    rows.append(dict(grid_cell=j,control_faces=[2*j,2*j+1],shared_diagonal=shared,dihedral_degrees=float(angle)))
r=dict(result='DESIGNED_GRID_DIAGONALS_ARE_REAL_CREASES',source_sha256=json.loads((H/'manifest.json').read_text())['source_sha256'],cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),paired_grid_cells=len(rows),dihedral_percentiles_deg=np.percentile(angles,[0,25,50,75,95,100]).tolist(),diagonals_above_one_degree=int((angles>1).sum()),diagonals_above_five_degrees=int((angles>5).sum()),records=rows,interpretation='The visible triangular lattice is authored geometry, not a lost-normal import defect. Opposite halves of intended broad cells are not coplanar.',next='Replace independently jittered/depth-displaced grid vertices with connected polygonal geological panels. Triangulation within each intended panel must be coplanar; only planned mass/bed/fracture boundaries may create large creases. Keep corrected clipping, conditioning and normal import pipeline.')
active=set();q=json.loads((H/'config.json').read_text());diagnostic=runpy.run_path(str(H/'evaluator.py'))['diagnostic']
for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
    a=np.load(H/(name+'.npz'));c=diagnostic(q,a['before_vertices'],a['top_values'],a['stable_chart']);owner=c['owner'];faces=a['triangles'];xyz=a['blender_vertices_m']
    same=(owner[faces[:,0]]==owner[faces[:,1]])&(owner[faces[:,0]]==owner[faces[:,2]])&(owner[faces[:,0]]>=0)
    on=np.max(abs(xyz-c['target']),axis=1)<2e-5;ids=np.flatnonzero(same&np.all(on[faces],axis=1));active.update(int(x) for x in owner[faces[ids,0]])
selected=[row for row in rows if set(row['control_faces'])<=active];a=np.array([row['dihedral_degrees'] for row in selected])
r['actually_used_panel_pairs']=dict(count=len(selected),grid_cells=[x['grid_cell'] for x in selected],dihedral_percentiles_deg=np.percentile(a,[0,25,50,75,95,100]).tolist(),above_one_degree=int((a>1).sum()),above_five_degrees=int((a>5).sum()),scope='Only paired control faces each represented by saved triangles wholly on the cage outside blend zones. The all-grid statistics also include unused outer construction cells and are not rendered-face claims.')
(H/'facet-design-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='records'}))
