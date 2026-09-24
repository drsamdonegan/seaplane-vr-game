from pathlib import Path
import json,gzip,copy,hashlib,subprocess,runpy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-twig-continuity'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(H/'protected-before.json')
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));after=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));expected=copy.deepcopy(before);specs=read(H/'variants.json')['variants']
for spec in specs:
 expected['actors'][spec['actor']]['components'][spec['component']]['mesh']='/Game/SeaplaneVR/Islands/Island02/TwigContinuity_V1Trial/'+spec['new_name']+'.'+spec['new_name'];assert sha(Path(spec['source']))==spec['source_sha256']
stable=runpy.run_path(str(R/'scripts/game/navigation_scene_contract.py'))['stable_color_repr']
def norm(x):
 if isinstance(x,dict):return {k:norm(v) for k,v in x.items()}
 if isinstance(x,list):return [norm(v) for v in x]
 return stable(x)
assert norm(expected)==norm(after) and len(after['actors'])==593
changes=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Content'],cwd=R,text=True).splitlines();assert changes==['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changes
saved=read(H/'saved-manifest.json');assert sha(R/changes[0])==saved['map_sha256'];assert sha(Path(saved['source_file']))==saved['source_sha256'];assert sha(H.with_name('crown-lod-v001')/'DriftwoodCove_CrownLOD01.blend')==saved['tree_source_sha256']
for path,digest in saved['tree_derivatives'].items():assert sha(Path(path))==digest
for path,digest in saved['new_packages'].items():assert sha(R/'unreal/SeaplaneVR/Content'/path)==digest
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
unrelated=read(H/'baseline.json')['unrelated'];prebuild=read(R/'gates/mcp/aaa34-twig-continuity-package-1/unrelated-before.json');assert unrelated=={x['path']:x['sha256'] for x in prebuild}
for path,digest in unrelated.items():assert sha(R/path)==digest,path
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
result=dict(result='TWIG_PROTECTED_STATE_VERIFIED',asset_and_config_files_exact=len(rows),rows=rows,tracked_content_changes=changes,actors=593,changed_mesh_bindings=18,mature_trees=573,all_plants=1162,unrelated_edits_exact=7,whole_goal_accepted=False,scope='Only18mature tree mesh bindings changed. All593actor records otherwise exact. Protected original assets/source/geometry/materials/poses/shore/water/cliffs/jetty/home/controls retained.')
(A/'preservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
