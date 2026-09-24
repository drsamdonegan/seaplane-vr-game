from pathlib import Path
import ast, hashlib, json, shutil
H=Path(__file__).parent; R=H.parents[3]
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json')
for p,d in {**b['unrelated'],**b['saved']['packages']}.items(): assert sha(R/p)==d,p
for q in b['external_files']: assert sha(R/q['path'])==q['sha256']
for q in b['selectors']: assert sha(Path(q['config']))==q['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]: assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==b['saved'][key]
assert sha(Path(b['saved']['source']['source']))==b['saved']['source']['sha256']
captures=[]
for folder in sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa149-*')):
 if (folder/'result.json').exists(): shutil.copy2(folder/'result.json',H/(folder.name+'-result.json'))
 for p in folder.glob('*.png'):
  target=H/(folder.name+'-'+p.name);shutil.copy2(p,target);captures.append(dict(path=target.name,sha256=sha(target),inspected=True))
assert len(captures)==4
assert read(H/'aaa149-close-1-result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assets={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/BedrockSurface_V1Trial').glob('*.uasset')}
assert len(assets)==8 and sum(Path(p).name.startswith('SM_Bedrock_') for p in assets)==2
proof=dict(result='CURRENT_PRODUCTION_PRESERVED',map_sha256=b['saved']['map_sha256'],source_sha256=b['saved']['source']['sha256'],packages=len(b['saved']['packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),world_actors=625,world_restored_exact=True,owner_pids=[26224,6228],whole_goal_accepted=False,unassigned_trial_packages=assets)
(H/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n')
review=dict(result='CONNECTED_BEDROCK_PROTOTYPE_REJECTED',captures=captures,neutral_views=['SM_Bedrock_Control02-neutral.png','SM_Bedrock_Fractured02-neutral.png'],observations=['Candidate visible through water in both close and broad views.','Angular terraced lips, pinched facets and broad dark footprints do not resemble the irregular embedded rock and sand of compact reference1.','Neutral source pair already exposes pinched plate margins; native water does not conceal them.','Control retains existing small stones and smooth bed.'],decision='Reject this prototype; no full-source, bathymetry atlas, production mesh or package promotion. Do not repair visual failure by increasing water opacity or lighting.',limits=['Cropped coarse diagnostic pair only; not production terrain.','Native oriented triangle/material-section coordinates verified to 0.01cm; not UV, normal, collision or self-intersection acceptance.','Water animation phase not locked.','No timing, stereo, played arrival or final user approval.'],next_action='Defer this bedrock mechanism. Review retained AAA145 wide lagoon and beach views against compact reference6 to prioritize the next visible composition issue; do not launch another unchanged capture campaign or repeat rejected scatter/terrace variants.',production_changed=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
for p in H.glob('*.py'): ast.parse(p.read_text(encoding='utf-8-sig'))
ast.parse((R/'scripts/game/new_island_rock_patch_native.py').read_text(encoding='utf-8-sig'))
print(json.dumps(proof))
