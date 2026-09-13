"""Archive the island-only canopy source and native verification checkpoint."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=Path('D:/SeaplaneVR-Authoring/new-island')
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    out=ROOT/'docs/audits/new-island/2026-09-14-wooded-rim/evidence.zip';assert not out.exists()
    files={}
    for path in EVIDENCE.glob('aaa05-canopy-v2-*.json'):files['protocol/'+path.name]=path
    for category in ('native','art-native'):
        for directory in (EVIDENCE/category).glob('aaa05-canopy-v2-*'):
            for path in directory.rglob('*'):
                if path.is_file():files[path.relative_to(EVIDENCE).as_posix()]=path
    inspected=EVIDENCE/'art-native/aaa05-canopy-inspect-1'
    for path in inspected.iterdir():
        if path.is_file():files['inspection/'+path.name]=path
    for version in ('canopy-v001','canopy-v002'):
        directory=ROOT/'artifacts/islands/island_02'/version
        for path in directory.iterdir():
            if path.suffix in ('.json','.png'):files['source/'+version+'/'+path.name]=path
    for name in ('author_new_island_canopy.py','author_new_island_canopy_v2.py','new_island_canopy.json',
                 'new_island_canopy_v2.json','prepare_new_island_canopy.py','preview_new_island_canopy.py',
                 'preview_new_island_canopy_v2.py','new_island_canopy_placement.py','new_island_canopy_native.py',
                 'new_island_art_native.py','new_island_native.py','new_island_art_views.json','archive_new_island_canopy.py'):
        files['scripts/'+name]=ROOT/'scripts/game'/name
    for launch in ('aaa05-canopy-v2-editor-1','aaa05-canopy-v2-editor-2'):
        for name in ('editor-process.json','editor.log'):files['launch/'+launch+'/'+name]=ROOT/'gates/new-island'/launch/name
    manifest={}
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as archive:
        for name,path in sorted(files.items()):
            data=path.read_bytes();manifest[name]=dict(bytes=len(data),sha256=sha(data));archive.writestr(name,data)
        archive.writestr('file-manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None
        for name,row in manifest.items():assert sha(archive.read(name))==row['sha256']
    print(json.dumps(dict(result='CANOPY_EVIDENCE_ARCHIVE_PASS',files=len(files),bytes=out.stat().st_size,sha256=sha(out.read_bytes()))))

if __name__=='__main__':main()
