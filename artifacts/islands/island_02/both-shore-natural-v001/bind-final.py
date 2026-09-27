from pathlib import Path
import json,gzip,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=read(H/'source-final.json');assert sha(Path(source['source']))==source['sha256'];assert sha(H/'stone-actual.json')==source['stone_recipe_sha256'];world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));rows=read(H/'stone-actual.json')['rows'];assert len(rows)==source['stones']
for row in rows:assert world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms'][row['instance']]==row['actual_transform']
saved=read(H/'saved-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];saved.update(stone_source_pending=False,stone_source_recipe_verified=True);saved['source_blends'][Path(source['source']).name]=source['sha256'];(H/'saved-manifest.json').write_text(json.dumps(saved,indent=2));print('Final terrain and31stone source recipe agrees with saved native world')
