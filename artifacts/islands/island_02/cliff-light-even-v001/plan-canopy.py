"""Deterministic home canopy; select existing grounded roots, retain yaw and collision."""
from pathlib import Path
import json, random, math
H=Path(__file__).parent
detail=json.loads((H/'home-tree-detail.json').read_text())
templates={r['label'].replace('Island02_Canopy_',''):r for r in detail['templates']}
rng=random.Random(240924); pool=[]; groups=[]
for i,row in enumerate(detail['home']):
    src=templates[row['label'].replace('NAV_Veg_','')]
    groups.append(dict(label=row['label'],component=row['component'],old_mesh=row['mesh'],old_count=len(row['instances']),mesh=src['mesh'],materials=src['materials'],collision=row['collision'],instances=[]))
    for pose in row['instances']:pool.append((rng.random(),i,pose))
grid={}; cell=520
for _,i,pose in sorted(pool):
    small='small_tree' in groups[i]['label']; radius=270 if small else 510
    x,y,_=pose['location_cm']; ix,iy=math.floor(x/cell),math.floor(y/cell)
    if any((x-a)**2+(y-b)**2<min(radius,c)**2 for dx in (-1,0,1) for dy in (-1,0,1) for a,b,c in grid.get((ix+dx,iy+dy),[])):continue
    grid.setdefault((ix,iy),[]).append((x,y,radius))
    factor=(.48+.18*rng.random()) if small else (.98+.24*rng.random())
    p=dict(pose);p['scale']=[s*factor*(1.08 if j<2 and not small else 1) for j,s in enumerate(pose['scale'])]
    groups[i]['instances'].append(p)
plan=dict(seed=240924,method='Existing grounded roots and yaw; 5.1m tree / 2.7m small-plant minimum separation; accepted second-island detailed meshes and materials.',old_instances=sum(g['old_count'] for g in groups),new_instances=sum(len(g['instances']) for g in groups),groups=groups)
(H/'home-canopy-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(plan['new_instances'])
