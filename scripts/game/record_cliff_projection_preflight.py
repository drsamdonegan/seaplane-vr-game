"""Archive the completed read-only cliff preparation and verified GPU handoff."""
from pathlib import Path
import ast
import hashlib
import json
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audits/2026-09-08-cliff-projection'


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def main():
    assert not (OUT / 'raw.zip').exists(), 'Preserve the previous checkpoint'
    recent_path = 'gates/mcp/beach-detail-cliff-facts-1/result.json'
    graph_path = 'gates/mcp/ef3-transition-inspect-1/result.json'
    close_path = 'gates/mcp/cliff-projection-vr-release-1/result.json'
    recent, historical, close = map(read, (recent_path, graph_path, close_path))
    assert close['result'] == 'CLIFF_PROJECTION_CLOSE_PASS'
    assert close['pid'] == 47152 and close['actors'] == 344
    assert len(close['packages']) == 1295 and not close['dirty_after']
    assert read('gates/cliff-projection/launch-guard-probe.json')['result'] == 'PASS'
    content = ROOT / 'unreal/SeaplaneVR/Content'
    # Compare all files in the native receipt, not just the map under discussion.
    for path, digest in close['packages'].items():
        assert sha(content / path) == digest, path
    protected = read('docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
    for path, digest in protected.items():
        assert sha(ROOT / path) == digest, path
    builder = 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
    original = subprocess.check_output(['git', 'show', 'HEAD:' + builder], cwd=ROOT)
    assert (ROOT / builder).read_bytes().startswith(original), 'Existing builder prefix changed'
    for path in ['scripts/game/cliff_projection_native.py', builder, str(Path(__file__).relative_to(ROOT))]:
        ast.parse((ROOT / path).read_text(encoding='utf-8'))
    p = read('scripts/game/cliff_projection.json')
    assert p['stage'] == 'NEW' and p['source_cycles_used'] == p['native_visual_cycles_used'] == 0
    assert p['source_cycle_cap'] == p['native_visual_cycle_cap'] == 3
    mat = next(iter(recent['cliff_materials'].values()))
    graph = next(iter(historical['rock_graphs'].values()))
    material_file = 'SeaplaneVR/Environment/Materials/M_Rock_Island.uasset'
    assert close['packages'][material_file] == recent['packages'][material_file]
    report = {
        'result': 'CLIFF_PROJECTION_OFFLINE_PREPARATION_PASS',
        'new_native_graph_inspection_executed': False,
        'source_candidates_authored': 0, 'native_visual_cycles': 0,
        'AAA_accepted': False,
        'recent_native_facts': {'path': recent_path, 'sha256': sha(ROOT / recent_path)},
        'historical_graph': {'path': graph_path, 'sha256': sha(ROOT / graph_path),
                             'exact_all_graph_semantics_verified': graph['exact_all_graph_semantics_verified']},
        'material_sha256': close['packages'][material_file],
        'native_parameters': {'textures': mat['textures'], 'scalars': mat['scalars']},
        'inferred_tile_period_cm': 1 / mat['scalars']['RockWorldScale'],
        'physical_source_dimensions_measured': False,
        'historical_normal_path': {
            'tangent_space_normal': graph['settings']['tangent_space_normal'],
            'output': graph['outputs']['MP_NORMAL'],
            'nodes': [n for n in graph['nodes'] if n['node'].endswith((
                ':MaterialExpressionMultiply_7', ':MaterialExpressionLinearInterpolate_1',
                ':MaterialExpressionScalarParameter_10'))]},
        'current_packages_match_native_close': 1295,
        'protected_unrelated_files': protected,
        'builder_prefix_bytes_preserved': len(original),
        'python_syntax': 'PASS',
    }
    write(OUT / 'findings.json', report)
    payloads = [
        recent_path, graph_path, close_path,
        'gates/mcp/cliff-projection-vr-release-1/world-after.json.gz',
        'gates/mcp/cliff-projection-vr-release-1/executed-helper.py',
        'gates/cliff-projection/editor-1/editor-process.json',
        'gates/cliff-projection/editor-1/editor.log',
        'gates/cliff-projection/launch-guard-probe-initial.json',
        'gates/cliff-projection/launch-guard-probe.json',
        'tools/unreal_art/build_rock_ws.py',
        'scripts/game/cliff_projection.json',
        'scripts/game/cliff_projection_native.py',
        'scripts/game/probe_production_water.py',
        'scripts/game/record_cliff_projection_preflight.py',
        'scripts/mcp/Start-BlenderMcp.ps1',
        'unreal/SeaplaneVR/BuildScripts/Start-UnrealMcp.ps1', builder,
    ]
    index = {}
    archive = OUT / 'raw.zip'
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as bundle:
        for relative in payloads:
            path = ROOT / relative
            index[relative] = {'bytes': path.stat().st_size, 'sha256': sha(path)}
            bundle.write(path, relative)
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        for relative, record in index.items():
            assert hashlib.sha256(bundle.read(relative)).hexdigest() == record['sha256']
    write(OUT / 'index.json', {
        'archive': archive.name, 'sha256': sha(archive), 'payloads': index,
        'total_payload_bytes': sum(p['bytes'] for p in index.values()),
        'scope': 'Read-only preparation, shader diagnosis and authoring/test handoff; no cliff candidate',
    })
    print(json.dumps({'result': report['result'], 'payload_count': len(index),
                      'archive_sha256': sha(archive)}))


if __name__ == '__main__':
    main()
