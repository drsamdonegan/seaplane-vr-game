"""Preserve both source trials, exported candidate and final CPU review evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-pine-cluster-source'
WORK=ROOT/'gates/pine-cluster-source-v2'
HELPERS=['pine_cluster_source.py','pine_cluster_source.json','compare_pine_clusters.py',
         'export_pine_clusters.py','verify_pine_cluster_exports.py','archive_pine_clusters.py']

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf-8')

OUT.mkdir(parents=True,exist_ok=True)
assert not (OUT/'evidence.zip').exists()
p=read(ROOT/'scripts/game/pine_cluster_source.json')
source=ROOT/p['candidate_directory'];m=read(source/'manifest.json')
assert p['phase']=='PROVISIONAL_NATIVE_REVIEW_CANDIDATE' and not p['native_scene_mutations_allowed']
assert m['result']=='SOURCE_CLUSTER_EXPORTED' and not m['accepted'] and not m['native_imported']
assert sha(ROOT/p['source_blend'])==p['source_sha256']
assert all(sha(source/name)==value for name,value in m['files'].items())
assert read(WORK/'fbx-readback.json')['result']=='PINE_CLUSTER_SOURCE_FBX_PASS'
assert read(WORK/'blender-exit.json')['process_absent'] and read(WORK/'blender-before-exit.json')['dirty'] is False
assert [row['triangles'] for row in m['lods']]==[36184,24234,2352,1262]
for name in HELPERS:
    if name.endswith('.py'):compile((ROOT/'scripts/game'/name).read_text(encoding='utf-8-sig'),name,'exec')

alpha=None;textures=[]
for channel,row in m['textures'].items():
    file=ROOT/row['file']
    with Image.open(file) as im:
        assert im.size==(4096,4096) and im.mode=='RGBA'
        a=np.array(im)[:,:,3]
        if alpha is None:alpha=a
        else:assert np.array_equal(a,alpha)
    textures.append(dict(channel=channel,size=[4096,4096],alpha_exact_across_channels=True,sha256=sha(file)))

reviews=[]
for work_name in ['pine-cluster-source','pine-cluster-source-v2']:
    for directory in (ROOT/'gates'/work_name).glob('review*'):
        if not directory.is_dir():continue
        for file in directory.glob('*.json'):
            r=read(file);image=file.with_suffix('.png')
            assert r['rendered'] and r['source_unchanged'] and not r['dirty_after'] and sha(image)==r['image_sha256']
            if directory.name=='review-exported':assert r['source_sha256']==m['blend_sha256']
            reviews.append(dict(path=image.relative_to(ROOT).as_posix(),source_sha256=r['source_sha256'],image_sha256=sha(image)))
assert len(reviews)==14
content=ROOT/'unreal/SeaplaneVR/Content'
expected=read(ROOT/'gates/pine-forest-trial/content-after-fresh.json')
actual={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.is_file() and f.suffix in ['.uasset','.umap']}
assert actual==expected and len(actual)==1215
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/n)==v for n,v in unrelated.items())
write(WORK/'source-checks.json',dict(result='SOURCE_CANDIDATE_CHECKS_PASS',textures=textures,reviews=reviews,
    original_source_preserved=True,content_packages_preserved=1215,unrelated_preserved=unrelated,
    map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],native_imported=False,AAA_accepted=False))

paths=[f for folder in ['gates/pine-cluster-source','gates/pine-cluster-source-v2'] for f in (ROOT/folder).rglob('*') if f.is_file()]
paths += [ROOT/'scripts/game'/n for n in HELPERS]
paths += [ROOT/'artifacts/environment'/v/'manifest.json' for v in ['pine-cluster-source-v1','pine-cluster-source-v2']]
index=[]
with zipfile.ZipFile(OUT/'evidence.zip','x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(set(paths)):
        name=f.relative_to(ROOT).as_posix();z.write(f,name)
        index.append(dict(path=name,bytes=f.stat().st_size,sha256=sha(f)))
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    assert z.testzip() is None
    assert all(hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256'] for r in index)
for filename,original in {
    'reference-front.png':'gates/pine-cluster-source/review/reference-front.png',
    'rejected-v1-aerial.png':'gates/pine-cluster-source/review/cluster2-aerial.png',
    'candidate-v2-aerial.png':'gates/pine-cluster-source-v2/review/cluster2-aerial.png',
    'candidate-v2-distant.png':'gates/pine-cluster-source-v2/review-exported/cluster2-distant.png',
    'candidate-v2-lod3-front.png':'gates/pine-cluster-source-v2/review-exported/cluster3-front.png',
}.items():shutil.copy2(ROOT/original,OUT/filename)
write(OUT/'index.json',dict(result='PINE_CLUSTER_SOURCE_ARCHIVED',native_imported=False,AAA_accepted=False,
    zip_sha256=sha(OUT/'evidence.zip'),files=index))
print(json.dumps(dict(result='PINE_CLUSTER_SOURCE_ARCHIVE_PASS',files=len(index),zip_bytes=(OUT/'evidence.zip').stat().st_size)))
