"""Archive V5 near-leaf and V6 source-normal experiments without losing failures."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile
from archive_new_island_leaf_clusters import ROOT, EXTERNAL, sha

AUDIT = ROOT/'docs/audits/new-island/2026-09-14-crown-shading'


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    sources = {'blender-v5':EXTERNAL/'aaa05-leaf-clusters-v005',
               'blender-v6':EXTERNAL/'aaa05-leaf-clusters-v006',
               'editor-v5':ROOT/'gates/new-island/aaa05-clusters-v5-editor-1',
               'close-v5':EXTERNAL/'native/aaa05-clusters-v5-close-1'}
    for path in sorted((EXTERNAL/'art-native').glob('aaa05-clusters-v5-*')):
        sources['native/'+path.name] = path
    files = [(prefix+'/'+p.relative_to(directory).as_posix(),p) for prefix,directory in sources.items()
             for p in sorted(directory.rglob('*')) if p.is_file()]
    for name in ('author_new_island_cluster_tree.py','preview_new_island_tree_prototypes.py',
                 'new_island_leaf_clusters_native.py','new_island_tree_native.py','new_island_tree_review.py',
                 'export_new_island_crown_prototype.py','verify_new_island_tree_prototypes.py'):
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
            data=bundle.read(row['name'])
            assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    compare=EXTERNAL/'art-native/aaa05-clusters-v5-isolated-1'
    shutil.copy2(compare/'00-baseline-tree_close/tree_close.png',AUDIT/'v4-before.png')
    shutil.copy2(compare/'01-candidate-tree_close/tree_close.png',AUDIT/'v5-near-leaves.png')
    shutil.copy2(EXTERNAL/'aaa05-leaf-clusters-v006/renders/broadleaf.png',AUDIT/'v6-source-normals.png')
    folder=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LeafClusters_V5'
    result=dict(result='CROWN_SHADING_TRIALS_ARCHIVED',archive_sha256=sha(archive),bytes=archive.stat().st_size,
        payload_files=len(rows),verified_hashes=True,verified_crc=True,
        source_blends={f'v{i}':sha(ROOT/f'artifacts/islands/island_02/leaf-clusters-v{i:03d}/DriftwoodCove_LeafClusters.blend') for i in (5,6)},
        prototype_packages={p.name:sha(p) for p in sorted(folder.glob('*.uasset'))},
        v5_rollout=False,v6_native_import=False,AAA_accepted=False)
    (AUDIT/'archive.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':
    main()
