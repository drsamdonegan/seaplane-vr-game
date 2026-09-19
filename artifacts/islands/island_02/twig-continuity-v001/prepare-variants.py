from pathlib import Path
import json,numpy as np,hashlib
from scipy.spatial import cKDTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');F=H.parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
near=dict(np.load(H/'SM_Island02_CrownLOD01.npz'));removed=np.load(H/'remove-joined-near-triangles.npy');assert np.all(near['material_indices'][removed]==2)
near_branch=np.flatnonzero(near['material_indices']==2);near_remove_ord=np.flatnonzero(np.isin(near_branch,removed));pruned=near['vertices_cm'][near['faces'][removed]].reshape(-1,3);tree=cKDTree(pruned)
masks=[]
for lod in range(4):
 d=near if not lod else dict(np.load(H/f'SM_Island02_CrownLOD01_LOD{lod}.npz'));branch=np.flatnonzero(d['material_indices']==2)
 if not lod:ids=removed
 else:
  distances=tree.query(d['vertices_cm'][d['faces'][branch]].reshape(-1,3))[0].reshape(-1,3);ids=branch[np.all(distances<1e-5,axis=1)]
 ords=np.flatnonzero(np.isin(branch,ids));masks.append(ords.tolist());print('LOD',lod,'removed',len(ids),'of',len(d['faces']))
sources=[('crown-lod-v001','DriftwoodCove_CrownLOD01.blend','crown-lod-v001'),('bough-atlas-v003','DriftwoodCove_ColourMatchedBough.blend','bough-crown-v001'),('bough-family-v001','DriftwoodCove_BoughFamily.blend','bough-family-v001'),('bough-broad-v002','DriftwoodCove_BroadBoughs.blend','bough-broad-v002'),('bough-rim-v001','DriftwoodCove_RimBoughs.blend','bough-rim-v001')]
groups=json.loads((H/'groups.json').read_text());entries=[]
for folder,blend,exportfolder in sources:
 source=F/folder/blend;exp=json.loads((F/exportfolder/'export-1/manifest.json').read_text());names=sorted(set(r['name'] for r in exp['rows']))
 for name in names:
  group=next(g for g in groups if g['mesh'].split('.')[-1]==name);rows=[]
  for lod in range(4):
   row=next(r for r in exp['rows'] if r['name']==name and r['lod']==lod);d=dict(np.load(R/row['arrays']));canonical=near if not lod else dict(np.load(H/f'SM_Island02_CrownLOD01_LOD{lod}.npz'));a=d['corner_uvs'][d['material_indices']==2];b=canonical['corner_uvs'][canonical['material_indices']==2];assert np.array_equal(a,b),(name,lod,'Branch UV topology correspondence');rows.append(row)
  entries.append(dict(name=name,source=str(source),source_sha256=sha(source),component=group['component'],actor=group['actor'],old_mesh=group['mesh'],instances=group['count'],remove_branch_ordinals=masks,exports=rows,new_name=name.replace('SM_Island02_','SM_Island02_Twig01_')))
assert len(entries)==18 and sum(x['instances'] for x in entries)==573
(H/'variants.json').write_text(json.dumps(dict(result='TWIG_VARIANT_PLAN',canonical_source_sha256=sha(F/'crown-lod-v001/DriftwoodCove_CrownLOD01.blend'),removed_near=249,variants=entries),indent=2)+'\n');print('Variants',len(entries),'plants',sum(x['instances'] for x in entries))
