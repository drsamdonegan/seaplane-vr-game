from pathlib import Path
import hashlib,json,gzip
H=Path(__file__).parent;R=H.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'source-final.json');saved=read(H/'saved-manifest.json');assert sha(Path(s['source']))==s['sha256'] and sha(Path(s['parent_source']))==s['parent_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()))
assert sha(H/'root-actual.json')==s['root_recipe_sha256']
for row in read(H/'root-actual.json')['rows']:assert world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms'][row['instance']]==row['actual_transform']
for p,d in saved['packages'].items():assert sha(R/p)==d
saved.update(source_blends={Path(s['source']).name:s['sha256'],Path(s['parent_source']).name:s['parent_sha256']},root_source_pending=False,root_source_recipe_verified=True);(H/'saved-manifest.json').write_text(json.dumps(saved,indent=2));print('Saved native root poses agree with saved Blender source recipe')
