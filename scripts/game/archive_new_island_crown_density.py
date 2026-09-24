"""Archive the rejected V7 cards and promising natural crown V2 comparison."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EXTERNAL = Path('D:/SeaplaneVR-Authoring/new-island')
AUDIT = ROOT/'docs/audits/new-island/2026-09-14-natural-crown'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    AUDIT.mkdir(parents=True,exist_ok=True)
    sources = {'blender-v7':EXTERNAL/'aaa05-leaf-clusters-v007',
               'blender-crown-v2':EXTERNAL/'aaa05-crown-source-v002',
               'editor':ROOT/'gates/new-island/aaa05-crown-v2-editor-1',
               'close':EXTERNAL/'native/aaa05-crown-v2-close-1'}
    for p in sorted((EXTERNAL/'art-native').glob('aaa05-crown-v2-*')):
        sources['native/'+p.name] = p
    files = [(prefix+'/'+p.relative_to(folder).as_posix(),p) for prefix,folder in sources.items()
             for p in sorted(folder.rglob('*')) if p.is_file()]
    for name in ('author_new_island_crown_density.py','author_new_island_cluster_tree.py',
                 'author_new_island_leaf_clusters.py','preview_new_island_tree_prototypes.py',
                 'export_new_island_crown_prototype.py','verify_new_island_tree_prototypes.py',
                 'new_island_tree_native.py','new_island_tree_review.py','new_island_art_native.py'):
        files.append(('helpers/'+name,ROOT/'scripts/game'/name))
    rows = [dict(name=name,bytes=p.stat().st_size,sha256=sha(p)) for name,p in files]
    archive = AUDIT/'raw.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as bundle:
        for name,p in files:
            bundle.write(p,name)
        bundle.writestr('manifest.json',json.dumps(rows,indent=2)+'\n')
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        for row in rows:
            data = bundle.read(row['name'])
            assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    compare = EXTERNAL/'art-native/aaa05-crown-v2-isolated-1'
    copies = {'before.png':compare/'00-baseline-tree_close/tree_close.png',
              'crown-v2.png':compare/'01-candidate-tree_close/tree_close.png',
              'distance-before.png':compare/'02-baseline-tree_distance/tree_distance.png',
              'distance-v2.png':compare/'03-candidate-tree_distance/tree_distance.png',
              'v7-source.png':EXTERNAL/'aaa05-leaf-clusters-v007/renders/broadleaf.png',
              'whole-island.png':EXTERNAL/'art-native/aaa05-crown-v2-layout-whole-1/whole_island.png',
              'arch-entrance.png':EXTERNAL/'art-native/aaa05-crown-v2-layout-arch-1/entrance_taxi.png'}
    for name,p in copies.items():
        shutil.copy2(p,AUDIT/name)
    folder = ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CrownPrototype_V2'
    result = dict(result='NATURAL_CROWN_STUDY_ARCHIVED',archive_sha256=sha(archive),bytes=archive.stat().st_size,
        payload_files=len(rows),verified_hashes=True,verified_crc=True,
        source_blends={version:sha(ROOT/path) for version,path in {
            'clusters_v7':'artifacts/islands/island_02/leaf-clusters-v007/DriftwoodCove_LeafClusters.blend',
            'crown_v2':'artifacts/islands/island_02/crown-prototype-v002/DriftwoodCove_DenseCrown.blend'}.items()},
        prototype_packages={p.name:sha(p) for p in sorted(folder.glob('*.uasset'))},
        images={name:sha(p) for name,p in copies.items()},runtime_rollout=False,AAA_accepted=False)
    assert len(result['prototype_packages'])==4
    (AUDIT/'archive.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
