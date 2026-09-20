"""Retain this turn's raw MCP, motion and timing evidence on the D-backed audit path."""
from pathlib import Path
import json,zipfile,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-canopy-fill';D=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files={}
for root,prefix in [(R/'gates/mcp','gates'),(D,'native')]:
    for folder in root.glob('aaa64-*'):
        if folder.is_dir():
            for p in folder.rglob('*'):
                if p.is_file():files[p]=prefix+'/'+folder.name+'/'+p.relative_to(folder).as_posix()
for p in (R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa64-*.csv'):files[p]='csv/'+p.name
archive=A/'raw-evidence.zip';rows=[]
assert not archive.exists(),'Do not overwrite retained evidence'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p,name in sorted(files.items(),key=lambda x:x[1]):
        digest=sha(p);z.write(p,name);rows.append(dict(name=name,source=str(p),sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for row in rows:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
views={
 'before-back.png':('aaa64-canopy-before-back-1','back_aerial.png'),
 'before-shoulder.png':('aaa64-canopy-before-shoulder-1','upper_shoulder.png'),
 'after-back.png':('aaa64-rooted-back-3','back_aerial.png'),
 'after-shoulder.png':('aaa64-rooted-shoulder-3','upper_shoulder.png'),
 'after-aerial.png':('aaa64-rooted-aerial-3','whole_island.png'),
 'root-before.png':('aaa64-canopy-after-root2-1','root_contact2.png'),
 'root-after.png':('aaa64-rooted-root2-warm-3','root_contact2.png'),
 'fresh-root.png':('aaa64-rooted-fresh-root2-4','root_contact2.png'),
}
for n in ('010','032','052'):views['motion-'+n+'.png']=('aaa64-rooted-orbit-motion-3','native-'+n+'.png')
for name,(folder,file) in views.items():shutil.copy2(D/folder/file,A/name)
manifest=dict(result='CANOPY_FILL_EVIDENCE_RETAINED',archive_sha256=sha(archive),raw_files=len(rows),files=rows,displayed_images={name:sha(A/name) for name in views},scope='All raw frames retained; only explicitly listed sampled frames visually reviewed, not all motion frames.')
(A/'retention.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(dict(files=len(rows),archive_bytes=archive.stat().st_size,displayed_images=len(views)))
