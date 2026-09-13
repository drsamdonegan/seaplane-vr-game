"""Archive the bounded compact-island source/native evidence and verify every member."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=Path('D:/SeaplaneVR-Authoring/new-island')

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    out=ROOT/'docs/audits/new-island/2026-09-13-compact-arch/evidence.zip';assert not out.exists()
    files={}
    for prefix in ('aaa02-compact','aaa02-arch-v7'):
        for path in EVIDENCE.glob(prefix+'*.json'):files['protocol/'+path.name]=path
        for category in ('native','art-native'):
            for directory in (EVIDENCE/category).glob(prefix+'*'):
                for path in directory.rglob('*'):
                    if path.is_file():files[path.relative_to(EVIDENCE).as_posix()]=path
    for version in ('massing-v006','massing-v007'):
        directory=ROOT/'artifacts/islands/island_02'/version
        for path in directory.iterdir():
            if path.name in ('manifest.json','authoring-config.json','compact-audit.json') or path.suffix=='.png':
                files['source/'+version+'/'+path.name]=path
    for name in ('author_new_island.py','new_island_massing_geometry_v6.py','new_island_massing_geometry_v7.py',
                 'new_island_massing_v6.json','new_island_massing_v7.json','prepare_new_island_compact.py',
                 'audit_new_island_compact.py','new_island_native.py','new_island_art_native.py',
                 'new_island_art_pipeline.json','new_island_art_views.json','new_island_lagoon_native.py',
                 'new_island_lagoon.json','new_island_surfaces.json','archive_new_island_compact.py'):
        files['scripts/'+name]=ROOT/'scripts/game'/name
    for launch in ('aaa02-compact-v7-editor-1','aaa02-compact-v7-editor-2'):
        for name in ('editor-process.json','editor.log'):
            files['launch/'+launch+'/'+name]=ROOT/'gates/new-island'/launch/name
    manifest={}
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as archive:
        for name,path in sorted(files.items()):
            data=path.read_bytes();manifest[name]=dict(bytes=len(data),sha256=sha(data));archive.writestr(name,data)
        archive.writestr('file-manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None
        for name,row in manifest.items():assert sha(archive.read(name))==row['sha256']
    print(json.dumps(dict(result='COMPACT_EVIDENCE_ARCHIVE_PASS',files=len(files),bytes=out.stat().st_size,sha256=sha(out.read_bytes()))))

if __name__=='__main__':main()
