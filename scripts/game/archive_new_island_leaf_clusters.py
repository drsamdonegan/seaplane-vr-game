"""Preserve the dense cluster source study and restored native V3 pilot."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EXTERNAL = Path('D:/SeaplaneVR-Authoring/new-island')
AUDIT = ROOT / 'docs/audits/new-island/2026-09-14-leaf-clusters'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    archive = AUDIT / 'raw.zip'
    sources = {'blender-control': EXTERNAL/'aaa05-leaf-clusters-v001',
               'source-renders-v003': EXTERNAL/'aaa05-leaf-clusters-v003',
               'editor': ROOT/'gates/new-island/aaa05-clusters-v3-editor-1',
               'editor-close': EXTERNAL/'native/aaa05-clusters-v3-close-1'}
    for p in sorted((EXTERNAL/'art-native').glob('aaa05-clusters-v3-*')):
        sources['native/'+p.name] = p
    rows = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for prefix, directory in sources.items():
            assert directory.is_dir(), directory
            for file in sorted(directory.rglob('*')):
                if not file.is_file():
                    continue
                name = prefix+'/'+file.relative_to(directory).as_posix()
                rows.append(dict(name=name, bytes=file.stat().st_size, sha256=sha(file)))
                bundle.write(file, name)
        bundle.writestr('manifest.json', json.dumps(rows, indent=2)+'\n')
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        for row in rows:
            data = bundle.read(row['name'])
            assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']
    isolated = EXTERNAL/'art-native/aaa05-clusters-v3-isolated-1'
    compare = EXTERNAL/'art-native/aaa05-clusters-v3-compare-1'
    for name, path in {
        'isolated-before.png': isolated/'00-baseline-tree_close/tree_close.png',
        'isolated-prototype.png': isolated/'01-candidate-tree_close/tree_close.png',
        'aerial-prototype.png': compare/'01-candidate-whole_island/whole_island.png',
        'source-lods.png': EXTERNAL/'aaa05-leaf-clusters-v003/renders/lods.png',
    }.items():
        shutil.copy2(path, AUDIT/name)
    packages = ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LeafClusters_V3'
    result = dict(result='LEAF_CLUSTER_TRIAL_ARCHIVED', archive_sha256=sha(archive),
        bytes=archive.stat().st_size, payload_files=len(rows), verified_hashes=True, verified_crc=True,
        source_blends={str(p.relative_to(ROOT)):sha(p) for directory in ('leaf-clusters-v001','leaf-clusters-v002','leaf-clusters-v003')
                       for p in sorted((ROOT/'artifacts/islands/island_02'/directory).glob('*.blend'))},
        prototype_packages={p.name:sha(p) for p in sorted(packages.glob('*.uasset'))},
        source_native_verifier_sha256=sha(ROOT/'scripts/game/verify_new_island_tree_prototypes.py'),
        scope='Promising detailed foliage direction; unassigned. Leaf scale and rounded clumps need refinement. No final AAA, cost, motion or gameplay approval.')
    (AUDIT/'archive.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
