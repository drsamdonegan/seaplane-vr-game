"""Read-only diagnosis of near-sprig native/source corner matching."""
from pathlib import Path
import gzip,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa05-small-plants-import-1')
def main():
 cfg=json.loads((ROOT/'scripts/game/new_island_small_plants_v1.json').read_text());export=json.loads((ROOT/cfg['source_directory']/'export-1/manifest.json').read_text());rows=[]
 for row in export['rows']:
  if row['lod']>1:continue
  source=np.load(ROOT/row['arrays']);native=json.loads(gzip.decompress((OUT/f'{row["name"]}-lod{row["lod"]}.json.gz').read_bytes()))
  for section in native['sections']:
   role=row['materials'].index(section['material_slot']);mask=source['material_indices']==role;xyz=source['vertices_cm'][source['faces'][mask]].reshape(-1,3)*[1,-1,1]
   uv=source['corner_uvs'][mask].reshape(-1,2)*[1,-1]+[0,1];norm=source['corner_normals'][mask].reshape(-1,3)*[1,-1,1]
   expected=np.c_[xyz,uv,norm];ids=np.asarray(section['triangles']);actual=np.c_[np.asarray(section['vertices'])[ids],np.asarray(section['uvs'])[ids],np.asarray(section['normals'])[ids]]
   def ordered(a):return a[np.lexsort(np.c_[np.round(a[:,:3],3),a[:,3:5]].T[::-1])]
   a,b=ordered(expected),ordered(actual);aa=a[:,5:]/np.linalg.norm(a[:,5:],axis=1)[:,None];bb=b[:,5:]/np.linalg.norm(b[:,5:],axis=1)[:,None]
   angles=np.degrees(np.arccos(np.clip(np.sum(aa*bb,axis=1),-1,1)));bad=np.flatnonzero(angles>=1);examples=[]
   # Inspect alternative native corners at the same position/UV without altering any gate.
   for i in bad[:8]:
    near=np.flatnonzero((np.max(abs(actual[:,:3]-a[i,:3]),axis=1)<.002)&(np.max(abs(actual[:,3:5]-a[i,3:5]),axis=1)<.0001))
    ns=actual[near,5:];ns/=np.linalg.norm(ns,axis=1)[:,None];alternatives=np.degrees(np.arccos(np.clip(ns@aa[i],-1,1)))
    examples.append(dict(index=int(i),sorted_angle=float(angles[i]),expected=a[i].tolist(),sorted_native=b[i].tolist(),nearby_native_count=len(near),best_alternative_angle=float(alternatives.min()),nearby_angles=alternatives.tolist()))
   rows.append(dict(name=row['name'],lod=row['lod'],role=section['material_slot'],corners=len(a),bad_sorted_normals=len(bad),max_angle=float(angles.max()),examples=examples))
 result=dict(result='SMALL_NATIVE_NORMAL_DIAGNOSIS',rows=rows,scope='Read-only matching diagnosis; does not establish correspondence or permit rollout.')
 (OUT/'normal-diagnosis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([{k:v for k,v in r.items() if k!='examples'} for r in rows],indent=2))
if __name__=='__main__':main()
