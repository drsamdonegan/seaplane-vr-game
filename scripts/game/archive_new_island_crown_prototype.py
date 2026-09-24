"""Archive the fuller-crown source/native trial, including rejected comparisons."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'docs/audits/new-island/2026-09-14-dense-crown'
EXTERNAL = Path('D:/SeaplaneVR-Authoring/new-island')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    archive = AUDIT / 'raw.zip'
    assert not archive.exists()
    sources = {
        'blender-control': EXTERNAL / 'aaa05-crown-source-v001',
        'editor': ROOT / 'gates/new-island/aaa05-crown-v1-editor-1',
        'editor-close': EXTERNAL / 'native/aaa05-crown-v1-close-1',
    }
    for path in sorted((EXTERNAL / 'art-native').glob('aaa05-crown-v1-*')):
        sources['native/' + path.name] = path
    rows = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for prefix, directory in sources.items():
            assert directory.is_dir(), directory
            for file in sorted(directory.rglob('*')):
                if not file.is_file():
                    continue
                name = prefix + '/' + file.relative_to(directory).as_posix()
                rows.append(dict(name=name, bytes=file.stat().st_size, sha256=sha(file)))
                bundle.write(file, name)
        bundle.writestr('manifest.json', json.dumps(rows, indent=2) + '\n')
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        for row in rows:
            data = bundle.read(row['name'])
            assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']
    compare = EXTERNAL / 'art-native/aaa05-crown-v1-compare-1'
    isolated = EXTERNAL / 'art-native/aaa05-crown-v1-isolated-1'
    for name, path in {
        'isolated-before.png': isolated / '00-baseline-tree_close/tree_close.png',
        'isolated-prototype.png': isolated / '01-candidate-tree_close/tree_close.png',
        'aerial-before.png': compare / '00-baseline-whole_island/whole_island.png',
        'aerial-prototype.png': compare / '01-candidate-whole_island/whole_island.png',
    }.items():
        shutil.copy2(path, AUDIT / name)
    packages = ROOT / 'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CrownPrototype_V1'
    blend = ROOT / 'artifacts/islands/island_02/crown-prototype-v001/DriftwoodCove_DenseCrown.blend'
    result = dict(result='CROWN_TRIAL_ARCHIVED', archive_sha256=sha(archive), bytes=archive.stat().st_size,
                  payload_files=len(rows), verified_hashes=True, verified_crc=True,
                  prototype_packages={p.name: sha(p) for p in sorted(packages.glob('*.uasset'))},
                  source_blend_sha256=sha(blend),
                  source_native_verifier_sha256=sha(ROOT / 'scripts/game/verify_new_island_tree_prototypes.py'))
    (AUDIT / 'archive.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
