"""Diagnose near-source branch ties with a strict full-triangle bijection."""
from pathlib import Path
import gzip,json
import numpy as np
from tree_triangle_correspondence import match_triangles
ROOT=Path(__file__).resolve().parents[2];OUT=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa05-small-plants-import-1')
def main():
 cfg=json.loads((ROOT/'scripts/game/new_island_small_plants_v1.json').read_text());export=json.loads((ROOT/cfg['source_directory']/'export-1/manifest.json').read_text());rows=[]
 for row in export['rows']:
  source=np.load(ROOT/row['arrays']);native=json.loads(gzip.decompress((OUT/f'{row["name"]}-lod{row["lod"]}.json.gz').read_bytes()))
  for section in native['sections']:
   role=row['materials'].index(section['material_slot']);mask=source['material_indices']==role
   a=np.c_[source['vertices_cm'][source['faces'][mask]].reshape(-1,3)*[1,-1,1],source['corner_uvs'][mask].reshape(-1,2)*[1,-1]+[0,1],source['corner_normals'][mask].reshape(-1,3)*[1,-1,1]]
   ids=np.asarray(section['triangles']);b=np.c_[np.asarray(section['vertices'])[ids],np.asarray(section['uvs'])[ids],np.asarray(section['normals'])[ids]]
   proof=match_triangles(a,b);rows.append(dict(name=row['name'],lod=row['lod'],role=section['material_slot'],**proof))
   print(json.dumps(rows[-1]),flush=True)
 result=dict(result='SMALL_ORIENTED_CORRESPONDENCE_PASS' if all(r['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS' for r in rows) else 'FAIL',rows=rows)
 (OUT/'oriented-triangle-verification.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
