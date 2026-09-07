"""Archive completed Blender source preparation and the read-only native inspection."""
from pathlib import Path
import ast
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'gates/pine-material-parity'
OUT = ROOT / 'docs/audits/2026-09-07-pine-material-source'
CONTENT = ROOT / 'unreal/SeaplaneVR/Content'
HELPERS = [
    'inspect_pine_material_inputs.py', 'probe_pine_blend_transfer.py',
    'prepare_pine_material_source.py', 'verify_pine_material_exports.py',
    'compare_pine_materials.py', 'pine_material_native.py',
    'build_pine_parity_materials.py', 'archive_pine_material_source.py',
]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, value):
    path.write_text(json.dumps(value, indent=2), encoding='utf-8')


assert not (OUT / 'evidence.zip').exists(), 'Preserve the previous evidence archive'
profile = read(ROOT / 'scripts/game/pine_material_parity.json')
assert profile['native_material_builder_enabled'] is False
source = ROOT / profile['source_directory']
manifest = read(source / 'manifest.json')
assert not manifest['native_imported'] and not manifest['AAA_accepted']
assert all(sha(source / name) == value for name, value in manifest['files'].items())
assert all(sha(Path(name)) == value for name, value in manifest['source_pins'].items())
provenance_dir = ROOT / 'artifacts/environment/polyhaven-source/pine_tree_01'
provenance = read(provenance_dir / 'provenance.json')
assert all(sha(provenance_dir / name) == value['sha256'] for name, value in provenance['files'].items())
atlas_dir = ROOT / profile['existing_atlas_directory']
assert all(sha(atlas_dir / name) == value for name, value in read(atlas_dir / 'atlas-manifest.json')['files'].items())
assert read(WORK / 'fbx-readback.json')['result'] == 'PINE_MATERIAL_SOURCE_FBX_PASS'
native = ROOT / 'gates/mcp/pine-material-parity-inspect-1'
assert read(native / 'result.json')['result'] == 'PINE_NATIVE_MATERIALS_INSPECTED'
assert read(WORK / 'native-1/editor-exit.json')['process_absent']
assert read(WORK / 'blender-exit.json')['exited']

# Compile syntax without importing bpy/unreal or performing editor work.
for name in HELPERS:
    path = ROOT / 'scripts/game' / name
    compile(path.read_text(encoding='utf-8-sig'), str(path), 'exec')
builder_path = ROOT / 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
compile(builder_path.read_text(encoding='utf-8-sig'), str(builder_path), 'exec')

# Check that the draft's source socket references resolve to the inspected source graphs.
# This does not execute native material construction or prove HLSL compilation.
draft = ast.parse((ROOT / 'scripts/game/build_pine_parity_materials.py').read_text(encoding='utf-8'))
functions = ast.Module(body=[n for n in draft.body if isinstance(n, ast.FunctionDef)
                            and n.name in ['source_nodes', 'default', 'specular']], type_ignores=[])
scope = {'ROOT': ROOT, 'json': json}
exec(compile(functions, '<source material readers only>', 'exec'), scope)
material_inputs = {}
for role in ['bark', 'dead_branches', 'twig', 'trunk_b']:
    nodes = scope['source_nodes']('pine_tree_01_' + role)
    row = {'unreal_specular_from_source': scope['specular'](nodes, 'Principled BSDF')}
    if role == 'bark':
        row['uv_scale'] = scope['default'](nodes, 'Mapping', 'Scale')
    elif role == 'twig':
        row['transmission_weight'] = nodes['Math']['inputs'][1]['default'] * scope['default'](nodes, 'Mix Shader', 'Factor')
    elif role == 'trunk_b':
        row['box_scale'] = scope['default'](nodes, 'Mapping.001', 'Scale')
        row['box_specular_from_source'] = scope['specular'](nodes, 'Principled BSDF.001')
    material_inputs[role] = row
write(WORK / 'host-source-checks.json', {
    'result': 'SOURCE_HASH_SYNTAX_AND_SOCKET_REFERENCES_PASS',
    'licensed_source_files': len(provenance['files']), 'source_bundle_files': len(manifest['files']),
    'material_inputs': material_inputs, 'native_material_builder_executed': False,
    'native_materials_compiled': False, 'native_imported': False,
})

before = read(WORK / 'native-1/content-before.json')
after = {p.relative_to(CONTENT).as_posix(): sha(p) for p in CONTENT.rglob('*')
         if p.is_file() and p.suffix in ['.uasset', '.umap']}
assert before == after and len(after) == 1205
unrelated = read(ROOT / 'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT / name) == value for name, value in unrelated.items())
write(WORK / 'preservation.json', {
    'result': 'SOURCE_PREPARATION_CONTENT_AND_UNRELATED_PRESERVED',
    'content_packages': len(after), 'all_saved_package_bytes_unchanged': True,
    'map_sha256': after['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],
    'unrelated_preserved': unrelated, 'native_material_builder_executed': False,
})

OUT.mkdir(parents=True, exist_ok=True)
paths = [p for directory in [WORK, native] for p in directory.rglob('*') if p.is_file()]
paths.extend(ROOT / 'scripts/game' / name for name in HELPERS + ['pine_material_parity.json'])
paths.extend([builder_path, source / 'manifest.json',
              ROOT / 'gates/canopy-parity/source-audit-2.json',
              ROOT / 'gates/mcp/ef3-transition-fresh-restored-1/world-after.json.gz'])
paths = sorted(set(paths))
archive = OUT / 'evidence.zip'
index = []
with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as stream:
    for path in paths:
        name = path.relative_to(ROOT).as_posix()
        stream.write(path, name)
        index.append({'path': name, 'bytes': path.stat().st_size, 'sha256': sha(path)})
with zipfile.ZipFile(archive) as stream:
    assert stream.testzip() is None
    assert all(hashlib.sha256(stream.read(row['path'])).hexdigest() == row['sha256'] for row in index)
for name in ['before', 'after', 'before-close', 'after-close']:
    receipt = read(WORK / (name + '.json'))
    assert receipt['source_unchanged'] and receipt['image_sha256'] == sha(WORK / (name + '.png'))
    shutil.copy2(WORK / (name + '.png'), OUT / (name + '.png'))
write(OUT / 'index.json', {
    'result': 'PINE_MATERIAL_SOURCE_CHECKPOINT_ARCHIVED', 'native_imported': False,
    'AAA_accepted': False, 'zip_sha256': sha(archive), 'files': index,
})
print(json.dumps({'result': 'PINE_MATERIAL_SOURCE_ARCHIVE_PASS', 'files': len(index),
                  'zip_bytes': archive.stat().st_size, 'packages_preserved': len(after)}))
