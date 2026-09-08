"""Archive the saved plant trial after fresh editor persistence and normal shutdown."""
from pathlib import Path
import hashlib, json, shutil, zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audits/2026-09-08-understory'


def sha(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def main():
    p = read(ROOT / 'scripts/game/understory.json')
    assert p['stage'] == 'SAVED' and p['source_cycles_used'] == p['native_visual_cycles_used'] == 1
    final = read(ROOT / 'gates/mcp/understory-fresh-close-1/result.json')
    saved = read(ROOT / p['saved_receipt'])
    assert final['result'] == 'UNDERSTORY_CLOSE_SCENE_PASS' and not final['dirty_after'] and final['packages'] == saved['packages']
    content = ROOT / 'unreal/SeaplaneVR/Content'
    native = {f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']}
    assert native == final['packages'] and len(native) == 1290
    baseline = read(ROOT / p['baseline_receipt'])['packages']
    changed = [k for k,v in baseline.items() if native[k] != v]
    assert changed == ['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    added = sorted(set(native) - set(baseline))
    assert len(added) == 19 and all(k.startswith('SeaplaneVR/Environment/Understory_V1/') for k in added)
    protected = read(ROOT / 'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
    assert all(sha(ROOT / k) == v for k,v in protected.items())
    preserved = {
        'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend':'ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a',
        'artifacts/environment/coastal-crown-v1/CoastalCrown.blend':'8bf55648b16716196eeed66fb7b0212b9443eb93523a464064ddeffc61da0e97',
        'unreal/SeaplaneVR/Config/DefaultEngine.ini':'6edc2cba849373e82f5c195aee5755ffccfd054e3a2672cf5846d29c74e4b69f'}
    assert all(sha(ROOT / k) == v for k,v in preserved.items())
    for asset in p['plants']:
        folder = ROOT / 'artifacts/environment/understory-source' / asset
        assert all(sha(folder / k) == v['sha256'] for k,v in read(folder / 'provenance.json')['files'].items())
    for folder in [ROOT / p['source_directory'], ROOT / p['export_directory']]:
        assert all(sha(folder / k) == v for k,v in read(folder / 'manifest.json')['files'].items())
    files = []
    for folder in ['gates/understory-source', 'gates/understory-native', 'artifacts/environment/understory-source', p['source_directory']]:
        files += list((ROOT / folder).rglob('*'))
    for folder in (ROOT / 'gates/mcp').glob('understory-*'):
        files += list(folder.rglob('*'))
    for receipt in p['cost_receipts']:
        r = read(ROOT / receipt)
        assert r['result'] == 'UNDERSTORY_COST_PASS' and not r['restore_errors']
        files += [ROOT / 'unreal/SeaplaneVR/Saved/Profiling/CSV' / row['file'] for row in r['stages']]
    files += list((ROOT / 'scripts/game').glob('*understory*'))
    files += [ROOT / 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py', ROOT / p['baseline_receipt'], ROOT / p['baseline_world'],
              ROOT / 'gates/mcp/crown-policy-save-1/result.json', ROOT / 'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json']
    files = sorted({f for f in files if f.is_file()})
    items = {f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size, sha256=sha(f)) for f in files}
    zip_path = OUT / 'evidence.zip'
    assert not zip_path.exists()
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file in files:
            archive.write(file, file.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(zip_path) as archive:
        for name,row in items.items():
            with archive.open(name) as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest() == row['sha256']
            assert archive.getinfo(name).file_size == row['bytes']
    for source,name in [('before/grove-close.png','before-grove.png'),('fresh/grove-close.png','saved-grove.png'),('fresh/shore-close.png','saved-shore.png')]:
        shutil.copyfile(ROOT / 'gates/understory-native' / source, OUT / name)
    result = dict(result='SAVED_UNDERSTORY_FRESH_VERIFIED', source_cycles=1, native_visual_cycles=1, actors=344, packages=1290,
                  shrubs=24, ferns=56, map_sha256=native['SeaplaneVR/Maps/L_IslandJourney_V1.umap'], files=items,
                  payloads=len(items), bytes=sum(v['bytes'] for v in items.values()), evidence_zip_sha256=sha(zip_path),
                  changed_previous=changed, added_native=added, unrelated_preserved=protected, source_and_config_preserved=preserved)
    (OUT / 'index.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['files','unrelated_preserved','source_and_config_preserved']},indent=2))


if __name__ == '__main__':
    main()
