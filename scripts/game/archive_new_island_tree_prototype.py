"""Archive the unassigned fine-leaf trial and its exact restorative comparisons."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'docs/audits/new-island/2026-09-14-tree-prototype'
EXTERNAL = Path('D:/SeaplaneVR-Authoring/new-island')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    archive = AUDIT / 'raw.zip'
    assert not archive.exists(), 'Preserve previous evidence archives'
    sources = {
        'blender-control': EXTERNAL / 'aaa05-tree-prototype-v001',
        'source-v3-renders': EXTERNAL / 'aaa05-tree-prototype-v003/renders',
        'editor': ROOT / 'gates/new-island/aaa05-tree-v3-editor-1',
        'editor-close': EXTERNAL / 'native/aaa05-tree-v3-close-1',
    }
    for path in sorted((EXTERNAL / 'art-native').glob('aaa05-tree-v3-*')):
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
    compare = EXTERNAL / 'art-native/aaa05-tree-v3-compare-2'
    for name, path in {
        'native-before.png': compare / '04-baseline-tree_close/tree_close.png',
        'native-prototype.png': compare / '05-candidate-tree_close/tree_close.png',
        'aerial-before.png': compare / '00-baseline-whole_island/whole_island.png',
        'aerial-prototype.png': compare / '01-candidate-whole_island/whole_island.png',
    }.items():
        shutil.copy2(path, AUDIT / name)
    packages = ROOT / 'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/TreePrototypes_V3'
    result = dict(result='TREE_TRIAL_ARCHIVED', archive_sha256=sha(archive), bytes=archive.stat().st_size,
                  payload_files=len(rows), verified_hashes=True, verified_crc=True,
                  prototype_packages={p.name: sha(p) for p in sorted(packages.glob('*.uasset'))},
                  source_blends={p.parent.name: sha(p) for p in sorted((ROOT / 'artifacts/islands/island_02').glob('tree-prototypes-v*/DriftwoodCove_TreePrototypes.blend'))})
    (AUDIT / 'archive.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
