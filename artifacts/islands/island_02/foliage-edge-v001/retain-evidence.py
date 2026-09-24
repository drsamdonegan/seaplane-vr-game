"""Retain this turn's raw MCP, motion and timing evidence on the D-backed audit path."""
from pathlib import Path
import json,zipfile,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-foliage-edge';D=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files={}
for root,prefix in [(R/'gates/mcp','gates'),(D,'native')]:
    for folder in root.glob('aaa65-*'):
        if folder.is_dir():
            for p in folder.rglob('*'):
                if p.is_file():files[p]=prefix+'/'+folder.name+'/'+p.relative_to(folder).as_posix()
for p in (R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa65-*.csv'):files[p]='csv/'+p.name
archive=A/'raw-evidence.zip';rows=[]
assert not archive.exists(),'Do not overwrite retained evidence'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p,name in sorted(files.items(),key=lambda x:x[1]):
        digest=sha(p);z.write(p,name);rows.append(dict(name=name,source=str(p),sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for row in rows:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
review=json.loads((H/'visual-review.json').read_text());views={}
for folder,names in review['inspected_frames'].items():
    for n in names:views[folder+'-'+n+'.png']=(folder,'native-'+n+'.png')
for folder,file in review['inspected_stills'].items():views[folder+'.png']=(folder,file)
views['original-moving-052.png']=('aaa64-rooted-orbit-motion-3','native-052.png')
for name,(folder,file) in views.items():shutil.copy2(D/folder/file,A/name)
manifest=dict(result='FOLIAGE_EDGE_EVIDENCE_RETAINED',archive_sha256=sha(archive),raw_files=len(rows),files=rows,displayed_images={name:sha(A/name) for name in views},scope='All raw frames retained; only explicitly listed sampled frames visually reviewed, not all motion frames.')
(A/'retention.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(dict(files=len(rows),archive_bytes=archive.stat().st_size,displayed_images=len(views)))
