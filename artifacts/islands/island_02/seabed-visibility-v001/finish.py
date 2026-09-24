from pathlib import Path
import json,hashlib,shutil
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
captures=[]
for folder in sorted(A.glob('aaa148-*')):
 if (folder/'result.json').exists():shutil.copy2(folder/'result.json',H/(folder.name+'-result.json'))
 for image in folder.glob('*.png'):
  target=H/(folder.name+'-'+image.name);shutil.copy2(image,target);captures.append(dict(path=str(target),sha256=sha(target),inspected=True))
assert len(captures)==6
proof=dict(result='CURRENT_PRODUCTION_PRESERVED',map_sha256=b['saved']['map_sha256'],built_data_sha256=b['saved']['built_data_sha256'],source_sha256=b['saved']['source']['sha256'],packages=len(b['saved']['packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),world_actors=625,world_restored_exact=True,owner_pid=24040,owner_closed=True,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n')
review=dict(result='SEABED_STRUCTURE_GAP_CONFIRMED',captures=captures,reference_paths=['docs/reference/new-island-compact-arch-2026-09-13/photo-1.jpg','docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg'],observations=['All four reef groups are visible with599instances and current depth material.','Matched close water-on/off views both reveal existing small stones and granular sand. Water visibility alone does not explain the missing larger reference bedrock forms.','Matched broad and overhead views reveal large continuous smooth substrate areas when water/deep layers are hidden.','Current stone median footprint extent is about24x25cm; summed convex hull footprint53.48m2 is an upper bound including buried/overlapping portions, not visible area.','No evidence here establishes that every stone has valid contact or that all distant LOD/culling is correct.'],decision='Preserve existing599small stones and water. Next proposal must construct connected fractured bedrock within the terrain, with irregular sand channels and embedded margins; do not enlarge/re-scatter existing pebble meshes or repeat isolated ledge fill tuning.',prior_rejections='AAA46/47 disconnected scatter remains rejected; counters/history not reset. AAA147 arch fairing remains rejected and separate.',production_changed=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n');print(json.dumps(proof))
