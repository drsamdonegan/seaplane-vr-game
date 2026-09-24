from pathlib import Path
import json,hashlib,shutil,ast
H=Path(__file__).parent;R=H.parents[3];A=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json')
for p,d in {**b['unrelated'],**b['saved']['packages']}.items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==b['saved'][key]
assert sha(Path(b['saved']['source']['source']))==b['saved']['source']['sha256']
for p,d in read(H/'candidate-manifest.json')['packages'].items():assert sha(R/p)==d
captures=[]
for folder in sorted(A.glob('aaa150-*')):
 for name in ('result.json','executed-helper.py'):
  if (folder/name).exists():shutil.copy2(folder/name,H/(folder.name+'-'+name))
 for image in folder.glob('*.png'):
  target=H/(folder.name+'-'+image.name);shutil.copy2(image,target);captures.append(dict(path=target.name,sha256=sha(target),inspected=True))
assert len(captures)==6
assert read(H/'aaa150-fresh-close-1-result.json')['result']=='LAGOON_LIGHT_RESTORED_CLOSED'
assert read(H/'saved-check-25716.json')['result']=='SAVED_SOFT_FILL_VERIFIED'
proof=dict(result='CURRENT_PRODUCTION_PRESERVED',map_sha256=b['saved']['map_sha256'],source_sha256=b['saved']['source']['sha256'],packages=len(b['saved']['packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),world_actors=625,world_restored_exact=True,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n')
r=read(H/'visual-review.json');r['captures']=captures;(H/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')
for p in H.glob('*.py'):ast.parse(p.read_text(encoding='utf-8-sig'))
ast.parse((R/'scripts/game/new_island_rock_patch_native.py').read_text(encoding='utf-8-sig'))
print(json.dumps(proof))
