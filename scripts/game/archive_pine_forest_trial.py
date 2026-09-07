"""Archive the saved64-tree native forest trial after its fresh editor exits."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'gates/pine-forest-trial'
OUT = ROOT/'docs/audits/2026-09-08-pine-forest-trial'
CONTENT = ROOT/'unreal/SeaplaneVR/Content'
HELPERS = ['pine_forest_trial.py','pine_forest_trial.json','archive_pine_forest_trial.py']
COPIES = {
    'rim-before.png':'baseline-rim/rim-flight-close.png',
    'rim-after.png':'cycle-2-rim/rim-flight-close.png',
    'overhead-before.png':'baseline-rim/rim-overhead.png',
    'overhead-after.png':'cycle-2-rim/rim-overhead.png',
    'overhead-cycle1.png':'cycle-1/rim-overhead.png',
    'pier.png':'cycle-2-wide/pier.png',
    'aerial.png':'cycle-2-wide/aerial.png',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path,value):
    path.write_text(json.dumps(value,indent=2),encoding='utf-8')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


assert not (OUT/'evidence.zip').exists(), 'Preserve completed evidence'
p = read(ROOT/'scripts/game/pine_forest_trial.json')
assert p['phase']=='SAVED_PARTIAL' and p['visual_verdict']=='PARTIAL_IMPROVEMENT'
assert p['visual_cycles_used']==2 and p['maximum_visual_cycles']==3 and p['maximum_trees']==64
saved = read(ROOT/p['saved_receipt'])
fresh = read(ROOT/'gates/mcp/pine-forest-fresh-audit-2/result.json')
assert saved['result']=='PINE_FOREST_SAVE_PASS' and fresh['result']=='PINE_FOREST_AUDIT_PASS'
assert saved['pid']!=fresh['pid'] and saved['actors']==fresh['actors']==334
assert saved['dirty_after']==fresh['dirty_before']==fresh['dirty_after']==[]
assert saved['candidate']['poses']==fresh['candidate']['poses']
assert saved['candidate']['foliage_material']==fresh['candidate']['foliage_material']
assert not any(saved['clearance']['overlaps'].values()) and not any(fresh['clearance']['overlaps'].values())
assert read(ROOT/'gates/mcp/pine-forest-fresh-audit-1/result.json')['result']=='FAIL'
assert all(row['all_nonidentity_fields_equal'] for row in fresh['editor_decoration_identity'])
for session in ['native-1','fresh-1']:
    exit_record = read(WORK/session/'editor-exit.json')
    assert exit_record['normal_exit'] and exit_record['process_absent']
before,saved_bytes = read(WORK/'content-before.json'),read(WORK/'content-after-save.json')
after = {file.relative_to(CONTENT).as_posix():sha(file) for file in CONTENT.rglob('*')
    if file.is_file() and file.suffix in ['.uasset','.umap']}
assert len(before)==1214 and len(after)==1215 and after==saved_bytes
changed = {name:value for name,value in after.items() if name in before and value!=before[name]}
added = {name:value for name,value in after.items() if name not in before}
assert list(changed)==['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
assert list(added)==['SeaplaneVR/Environment/PineForestTrial_V1/M_PineForest_Leaves.uasset']
assert changed['SeaplaneVR/Maps/L_IslandJourney_V1.umap']==p['saved_map_sha256']
assert next(iter(added.values()))==p['saved_tint_sha256']
unrelated = read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/name)==value for name,value in unrelated.items())
builder_rel = 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
builder = ROOT/builder_rel
assert builder.read_bytes().startswith(subprocess.check_output(['git','show','df533a2d:'+builder_rel],cwd=ROOT))
for name in HELPERS:
    if name.endswith('.py'): compile((ROOT/'scripts/game'/name).read_text(encoding='utf-8-sig'),name,'exec')
compile(builder.read_text(encoding='utf-8-sig'),builder_rel,'exec')
camera_bindings = {}
for view in read(WORK/'views.json')['views']:
    name = view['name']
    rim = name.startswith('rim-')
    baseline = WORK/('baseline-rim' if rim else 'baseline')/name
    final = WORK/('cycle-2-rim' if rim else 'cycle-2-wide')/name
    old,new = read(baseline.with_suffix('.json')),read(final.with_suffix('.json'))
    for key in ['cameraLocation','cameraRotation','cameraFOV','grid','labeledActors']:
        assert old[key]==new[key], (name,key)
    assert old['warmup_capture_before_retained_image'] and new['warmup_capture_before_retained_image']
    camera_bindings[name] = {'before_sha256':sha(baseline.with_suffix('.png')),'after_sha256':sha(final.with_suffix('.png')),
        'camera_metadata_equal':True,'scope':'Static native comparison; no moving or headset acceptance'}
write(WORK/'camera-bindings.json',camera_bindings)
write(WORK/'content-after-fresh.json',after)
write(WORK/'preservation.json',{'result':'CORRECTED_PINE_FOREST_FRESH_AND_PRESERVATION_PASS',
    'packages':1215,'prior_packages_unchanged':1213,'changed_packages':changed,'added_packages':added,
    'all_saved_package_bytes_persist':True,'unrelated_preserved':unrelated,'actors':334,
    'replacement_instances':64,'original_forest_instances_remaining':18303,'forest_instances_total':18367,
    'original_pose_position_error_cm':saved['candidate']['pose_errors']['position_cm'],
    'pose_errors':saved['candidate']['pose_errors'],'clearance':fresh['clearance'],
    'fresh_editor_identity_normalization':fresh['editor_decoration_identity'],
    'broad_rollout':False,'AAA_accepted':False})
paths = [file for directory in [WORK,*sorted((ROOT/'gates/mcp').glob('pine-forest-*'))]
    for file in directory.rglob('*') if file.is_file()]
paths += [ROOT/'scripts/game'/name for name in HELPERS]
paths += [builder,ROOT/p['baseline_world']]
paths = sorted(set(paths))
OUT.mkdir(parents=True,exist_ok=True)
index = []
with zipfile.ZipFile(OUT/'evidence.zip','x',zipfile.ZIP_DEFLATED,compresslevel=6) as stream:
    for file in paths:
        relative = file.relative_to(ROOT).as_posix()
        stream.write(file,relative)
        index.append({'path':relative,'bytes':file.stat().st_size,'sha256':sha(file)})
with zipfile.ZipFile(OUT/'evidence.zip') as stream:
    assert stream.testzip() is None
    assert all(hashlib.sha256(stream.read(row['path'])).hexdigest()==row['sha256'] for row in index)
for name,source in COPIES.items(): shutil.copy2(WORK/source,OUT/name)
for name in ['preservation.json','camera-bindings.json']: shutil.copy2(WORK/name,OUT/name)
shutil.copy2(ROOT/p['plan_file'],OUT/'native-plan.json')
write(OUT/'index.json',{'result':'CORRECTED_PINE_FOREST_ARCHIVED','files':index,'zip_sha256':sha(OUT/'evidence.zip'),
    'broad_rollout':False,'AAA_accepted':False})
print(json.dumps({'result':'PINE_FOREST_ARCHIVE_PASS','files':len(index),'zip_bytes':(OUT/'evidence.zip').stat().st_size,'packages':len(after)}))
