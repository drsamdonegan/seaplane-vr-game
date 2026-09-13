"""Archive the atlas-only V3/V4 leaf-scale experiment and its clean restoration."""
from pathlib import Path
import json
import shutil
import zipfile
from archive_new_island_leaf_clusters import ROOT, EXTERNAL, sha

AUDIT = ROOT/'docs/audits/new-island/2026-09-14-leaf-scale'


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    archive = AUDIT/'raw.zip'
    sources = {'blender': EXTERNAL/'aaa05-leaf-clusters-v004',
               'editor': ROOT/'gates/new-island/aaa05-clusters-v4-editor-1',
               'close': EXTERNAL/'native/aaa05-clusters-v4-close-1'}
    for path in sorted((EXTERNAL/'art-native').glob('aaa05-clusters-v4-*')):
        sources['native/'+path.name] = path
    rows = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for prefix, directory in sources.items():
            assert directory.is_dir(), directory
            for path in sorted(directory.rglob('*')):
                if path.is_file():
                    name = prefix+'/'+path.relative_to(directory).as_posix()
                    rows.append(dict(name=name, bytes=path.stat().st_size, sha256=sha(path)))
                    bundle.write(path, name)
        bundle.writestr('manifest.json', json.dumps(rows, indent=2)+'\n')
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        for row in rows:
            import hashlib
            data = bundle.read(row['name'])
            assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    compare = EXTERNAL/'art-native/aaa05-clusters-v4-isolated-1'
    shutil.copy2(compare/'00-baseline-tree_close/tree_close.png', AUDIT/'v3-leaves.png')
    shutil.copy2(compare/'01-candidate-tree_close/tree_close.png', AUDIT/'v4-smaller-atlas-leaves.png')
    packages = ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LeafClusters_V4'
    atlas = ROOT/'artifacts/islands/island_02/leaf-clusters-v004'
    result = dict(result='LEAF_SCALE_TRIAL_ARCHIVED', archive_sha256=sha(archive), bytes=archive.stat().st_size,
        payload_files=len(rows), verified_hashes=True, verified_crc=True,
        atlas_source_sha256=sha(atlas/'LeafClusterAtlasSource.blend'),
        prototype_packages={p.name:sha(p) for p in sorted(packages.glob('*.uasset'))},
        rollout=False, AAA_accepted=False)
    (AUDIT/'archive.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
