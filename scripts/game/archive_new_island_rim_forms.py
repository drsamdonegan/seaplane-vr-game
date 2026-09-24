"""Archive the bounded V9–V13 source/native study after exact baseline restoration."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('D:/SeaplaneVR-Authoring/new-island')
AUDIT = ROOT/'docs/audits/new-island/2026-09-15-rim-forms'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def pin(path):
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size, sha256=sha(path))


def files(directory):
    return sorted(p for p in directory.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc', '.blend1'))


def main():
    assert not (AUDIT/'raw.zip').exists(), 'Keep an existing evidence archive intact'
    control = BASE/'aaa03-rim-forms-native-1'
    closed = json.loads((control/'closed-readback.json').read_text(encoding='utf-8-sig'))
    assert not closed['owners'] and not closed['listeners']
    restored = json.loads((BASE/'art-native/aaa03-rim-v13-restore-1/result.json').read_text())
    assert restored['result'] == 'RIM_EXACT_WORLD_RESTORED'
    assert json.loads((BASE/'art-native/aaa03-rim-v13-slots-restore-1/result.json').read_text())['result'] == 'RIM_MATERIAL_PROBE_RESTORED'
    map_file = ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert sha(map_file) == restored['map_sha256'] == '46da8664a364b18ded624c821ab449f70a6bf6061ae6c53d601c2bbc0d77de30'
    source_files = []
    for revision in range(9, 14):
        source_files.extend(files(ROOT/f'artifacts/islands/island_02/rim-v{revision:03}'))
    native_files = files(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Rim_V13')
    assert len(native_files) == 6
    views = dict(inner='inner_wall', aerial='whole_island', detail='rock_detail', close='rim_close')
    evidence = []
    for side in ('before', 'after'):
        for view, name in views.items():
            source = BASE/f'art-native/aaa03-rim-v13-{side}-{view}-1/{name}.png'
            assert source.read_bytes().endswith(b'IEND\xaeB`\x82')
            target = AUDIT/f'native-{side}-{view}.png'
            assert not target.exists()
            shutil.copy2(source, target)
            evidence.append(pin(target))
    probe = BASE/'art-native/aaa03-rim-v13-cliff-role-close-1/rim_close.png'
    assert probe.read_bytes().endswith(b'IEND\xaeB`\x82')
    shutil.copy2(probe, AUDIT/'native-cliff-role-close.png')
    evidence.append(pin(AUDIT/'native-cliff-role-close.png'))
    raw = []
    for directory in [BASE/'aaa03-rim-forms-source-1', control, BASE/'native/aaa03-rim-v13-clean-close-1']:
        raw.extend(files(directory))
    for directory in sorted((BASE/'art-native').glob('aaa03-rim-v13-*-1')):
        raw.extend(files(directory))
    members = []
    with zipfile.ZipFile(AUDIT/'raw.zip', 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(set(raw)):
            name = path.relative_to(BASE).as_posix()
            archive.write(path, name)
            members.append(dict(path=name, bytes=path.stat().st_size, sha256=sha(path)))
    with zipfile.ZipFile(AUDIT/'raw.zip') as archive:
        assert archive.testzip() is None
        assert archive.namelist() == [x['path'] for x in members]
        for row in members:
            assert hashlib.sha256(archive.read(row['path'])).hexdigest() == row['sha256']
    result = dict(result='NATIVE_CORRECTNESS_PASS_ART_HELD_EXACT_BASELINE_RESTORED',
                  source_files=[pin(p) for p in source_files], native_trial_assets=[pin(p) for p in native_files],
                  retained_files=[pin(map_file), pin(ROOT/'artifacts/islands/island_02/massing-v028/DriftwoodCove_Massing.blend'), pin(ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend')],
                  comparison_images=evidence, raw_archive=pin(AUDIT/'raw.zip'), raw_members=members,
                  helper=pin(Path(__file__)), motion_cost_run=False, goal_active=True)
    (AUDIT/'manifest.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(result=result['result'], source_files=len(source_files), native_assets=len(native_files), raw_members=len(members), raw_bytes=sum(x['bytes'] for x in members), archive_sha256=result['raw_archive']['sha256']), indent=2))


if __name__ == '__main__':
    main()
