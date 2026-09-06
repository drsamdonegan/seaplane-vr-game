"""Retain the explicit Pass3 B/D checkpoint without altering native evidence."""
from pathlib import Path
import hashlib
import json
import shutil

root = Path(__file__).resolve().parents[2]
destination = root / 'docs/audits/2026-09-06-dock-wood'
destination.mkdir(exist_ok=True)
(destination / '.gitattributes').write_text('**/* -text\n', encoding='utf-8')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
base = read(root / 'gates/p3-world-preflight/content-before.json')
map_path = root / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
scene = read(root / 'gates/mcp/p3-dock-scene-audit-1/result.json')
assert scene['result'] == 'FRESH_VERIFIED'
assert sha(map_path) == scene['map_sha256_after']
changed = [row for row in base if sha(Path(row['path'])) != row['sha256']]
assert len(base) == 1050 and len(changed) == 1 and Path(changed[0]['path']) == map_path
asset_dir = root / 'unreal/SeaplaneVR/Content/SeaplaneVR/Materials/DockWood_V1'
asset_proof = read(root / 'gates/mcp/p3-dock-wood-audit-1/builder.json')
assert asset_proof['ok'] and asset_proof['result'] == 'AUDIT_NOOP_GRAPH_VERIFIED'
for name, digest in asset_proof['final_files'].items():
    assert sha(asset_dir / name) == digest
assets = [map_path] + sorted(asset_dir.glob('*.uasset'))
asset_rows = [{'path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size,
               'sha256': sha(p)} for p in assets]
content = root / 'unreal/SeaplaneVR/Content'
current = {p.resolve() for p in content.rglob('*') if p.suffix in ('.uasset', '.umap')}
assert len(current) == 1055 and current - {Path(r['path']).resolve() for r in base} == set(assets[1:])
folders = [root / 'gates/p3-world-preflight', root / 'gates/p3-dock-views']
names = '''p3-world-before-1 p3-production-world-audit-1 p3-world-after-1
p3-dock-wood-preflight-1 p3-dock-wood-preflight-2 p3-dock-wood-import-1
p3-dock-import-failed-state-1 p3-dock-import2-before p3-dock-wood-import-2
p3-wood-reopen-before-1 p3-dock-wood-audit-1 p3-dock-scene-before-1
p3-dock-scene-preflight-1 p3-dock-scene-preflight-2 p3-dock-scene-apply-1
p3-dock-view-restore-1 p3-dock-final-before-1 p3-dock-scene-audit-1
p3-dock-view-restore-2 p3-dock-final-after-1'''.split()
folders += [root / 'gates/mcp' / name for name in names]
files = set()
for folder in folders:
    assert folder.is_dir(), folder
    files.update(p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
for name in ('import_dock_wood.py', 'dock_wood_scene.py', 'capture_dock_wood_views.ps1',
             'dock_wood_profile.py', 'dock_wood_profile.json', 'dock_wood_selftest.py',
             'dock_wood_registration_selftest.py', 'assign_production_cockpit.py',
             'make_navigation_scene.py', 'navigation_scene_contract.py', 'instruments/unreal_assets.py'):
    p = root / 'scripts/game' / name
    if p.exists():
        files.add(p)
files.add(root / 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py')
files.add(root / 'gates/test_coverage.json')
rows = []
for source in sorted(files):
    relative = source.relative_to(root).as_posix()
    target = destination / 'raw' / relative
    assert not target.exists(), 'Never overwrite retained evidence: ' + str(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    assert target.read_bytes() == source.read_bytes()
    rows.append({'source': relative, 'archive': 'raw/' + relative,
                 'bytes': source.stat().st_size, 'sha256': sha(source)})
manifest = {'schema_version': 1, 'scope': 'Pass3 B production observation and D saved dock wood',
            'whole_game_acceptance': False, 'payloads': rows,
            'total_bytes': sum(r['bytes'] for r in rows), 'content_packages': 1055,
            'original_packages_unchanged_except_production_map': 1049, 'saved_content': asset_rows,
            'limits': ['Content binaries are tracked at their original paths with Git LFS, not duplicated here.',
                       'The first failed native base-override control has raw output and source hash, but its exact intermediate source text was not separately retained.',
                       'All views are static native editor views; no moving, stereo, package or performance acceptance.']}
(destination / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
print(json.dumps({'archive': str(destination), 'files': len(rows), 'bytes': manifest['total_bytes'],
                  'saved_content': len(assets), 'other_original_packages_preserved': 1049}))
