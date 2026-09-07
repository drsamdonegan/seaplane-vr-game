"""Preserve the isolated native pine review after owned editors exit."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'gates/pine-island-preview'
OUT = ROOT / 'docs/audits/2026-09-08-pine-island-review'
CONTENT = ROOT / 'unreal/SeaplaneVR/Content'
HELPERS = ['pine_island_preview.py','pine_island_preview.json',
           'pine_opacity_control.py','archive_pine_island_review.py']
COPIES = {
    'pine-improved-20m.png':'coverage-v2-water-auto/tree-20m.png',
    'forest-original-20m.png':'accepted-water-auto/tree-20m.png',
    'pine-improved-branch.png':'coverage-v2-near-lod0/branch-6m.png',
    'pine-rejected-branch.png':'rejected-upright-lod0/branch-6m.png',
    'pine-opacity-before-80m.png':'source-water-lod0/tree-80m.png',
    'pine-opacity-after-80m.png':'coverage-v2-water-lod0/tree-80m.png',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def write(path,value):
    path.write_text(json.dumps(value,indent=2),encoding='utf-8')


assert not (OUT/'evidence.zip').exists(), 'Completed evidence is immutable'
initial = read(ROOT/'gates/mcp/pine-island-saved-audit-1/result.json')
fresh = read(ROOT/'gates/mcp/pine-island-fresh-audit-1/result.json')
for row in [initial,fresh]:
    assert row['result']=='PINE_ISLAND_SAVED_AUDIT_PASS'
    assert row['protected_actors']==333 and row['dirty_before']==row['dirty_after']==[]
    assert row['preview']==[] and not row['production_rollout']
assert initial['saved_assets']==fresh['saved_assets']
finish = read(ROOT/'gates/mcp/pine-island-finish-1/result.json')
assert finish['result']=='PINE_ISLAND_FINISH_PASS' and finish['preview']==[]
assert finish['dirty_after']==[] and not finish['game_view_after']
assert read(WORK/'session.json')['finished']
for session in ['native-1','fresh-1']:
    assert read(WORK/session/'editor-exit.json')['process_absent']
    assert read(WORK/session/'editor-exit.json')['normal_exit']
before = read(WORK/'content-before.json')
after = {p.relative_to(CONTENT).as_posix():sha(p) for p in CONTENT.rglob('*')
         if p.is_file() and p.suffix in ['.uasset','.umap']}
assert len(before)==1211 and len(after)==1214
assert all(after.get(path)==value for path,value in before.items())
added = {path:value for path,value in after.items() if path not in before}
assert len(added)==3 and all(path.startswith('SeaplaneVR/Environment/PineDistance_V1/') for path in added)
unrelated = read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/path)==value for path,value in unrelated.items())
builder_rel = 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
builder = ROOT/builder_rel
old_builder = subprocess.check_output(['git','show','9a1bb4f9:'+builder_rel],cwd=ROOT)
assert builder.read_bytes().startswith(old_builder), 'Preserve mixed-line-ending builder prefix'
for name in HELPERS:
    if name.endswith('.py'):
        compile((ROOT/'scripts/game'/name).read_text(encoding='utf-8-sig'),name,'exec')
compile(builder.read_text(encoding='utf-8-sig'),str(builder),'exec')

# Bind the already-recorded numerical contrast result to untouched native images
# and identical camera metadata. The metric is not geometric coverage or a gate.
comparison = read(WORK/'coverage-image-comparison.json')
camera_keys = ['cameraLocation','cameraRotation','cameraFOV','grid','labeledActors']
base_capture = read(WORK/'background-water/tree-80m.json')
image_bindings = {}
for group in ['background-water',*comparison['comparisons']]:
    png,receipt = WORK/group/'tree-80m.png', WORK/group/'tree-80m.json'
    facts = read(receipt)
    assert all(facts[key]==base_capture[key] for key in camera_keys)
    assert facts['warmup_capture_before_retained_image'] and facts['held_camera_seconds']==3
    image_bindings[group] = {'image_sha256':sha(png),'capture_sha256':sha(receipt)}
comparison['image_bindings'] = image_bindings
comparison['camera_metadata_equal'] = True
write(WORK/'coverage-comparison-bound.json',comparison)
write(WORK/'content-after.json',after)
write(WORK/'preservation.json',{
    'result':'PINE_ISLAND_SAVED_FACTS_AND_PRESERVATION_PASS',
    'packages':len(after),'original_packages_unchanged':len(before),'new_packages':added,
    'unrelated_preserved':unrelated,'actors':333,'dirty_packages':[],
    'map_sha256':after['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],
    'fresh_saved_material_texture_referencer_facts_equal':True,
    'production_rollout':False,'AAA_accepted':False,
    'hash_scope':'Final package bytes against the pre-preview1211 baseline; new saved facts match after restart.'})
experiment = read(WORK/'opacity-experiment.json')
assert experiment['candidate_visual_cycles_used']==2 and experiment['maximum_candidate_visual_cycles']==3
assert experiment['coverage_threshold']==.75
assert experiment['cycle2_result']=='SAVED_PARTIAL_IMPROVEMENT_UNASSIGNED'
assert experiment['review_closed']

native_dirs = sorted((ROOT/'gates/mcp').glob('pine-island-*'))
paths = [p for directory in [WORK,*native_dirs] for p in directory.rglob('*') if p.is_file()]
paths += [ROOT/'scripts/game'/name for name in HELPERS]
paths += [builder,ROOT/'gates/mcp/ef3-transition-fresh-restored-1/world-after.json.gz']
paths = sorted(set(paths))
OUT.mkdir(parents=True,exist_ok=True)
index = []
with zipfile.ZipFile(OUT/'evidence.zip','x',zipfile.ZIP_DEFLATED,compresslevel=6) as stream:
    for path in paths:
        relative = path.relative_to(ROOT).as_posix()
        stream.write(path,relative)
        index.append({'path':relative,'bytes':path.stat().st_size,'sha256':sha(path)})
with zipfile.ZipFile(OUT/'evidence.zip') as stream:
    assert stream.testzip() is None
    assert all(hashlib.sha256(stream.read(row['path'])).hexdigest()==row['sha256'] for row in index)
for name,source in COPIES.items():
    shutil.copy2(WORK/source,OUT/name)
for name in ['preservation.json','coverage-comparison-bound.json','visual-review.json','opacity-experiment.json']:
    shutil.copy2(WORK/name,OUT/name)
write(OUT/'index.json',{'result':'PINE_ISLAND_REVIEW_ARCHIVED','files':index,
    'zip_sha256':sha(OUT/'evidence.zip'),'production_rollout':False,'AAA_accepted':False})
print(json.dumps({'result':'PINE_ISLAND_ARCHIVE_PASS','files':len(index),
    'zip_bytes':(OUT/'evidence.zip').stat().st_size,'packages':len(after)}))
