"""Archive source/native evidence for the compact V8 lagoon shore checkpoint."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=Path('D:/SeaplaneVR-Authoring/new-island')
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    out=ROOT/'docs/audits/new-island/2026-09-14-compact-shore/evidence.zip';assert not out.exists()
    files={}
    for path in EVIDENCE.glob('aaa04-shore-v8-*.json'):files['protocol/'+path.name]=path
    for category in ('native','art-native'):
        for directory in (EVIDENCE/category).glob('aaa04-shore-v8-*'):
            for path in directory.rglob('*'):
                if path.is_file():files[path.relative_to(EVIDENCE).as_posix()]=path
    for name in ('materials.json','actors.json','result.json'):
        files['prior-material-inspection/'+name]=EVIDENCE/'art-native/aaa04-lagoon-inspect-1'/name
    for version in ('massing-v008','canopy-v003'):
        for path in (ROOT/'artifacts/islands/island_02'/version).iterdir():
            if path.suffix in ('.json','.png') and path.name!='native-expectations.json':files['source/'+version+'/'+path.name]=path
    for name in ('new_island_massing_geometry_v8.py','new_island_massing_v8.json','audit_new_island_shore.py',
                 'reproject_new_island_canopy.py','new_island_canopy_v3.json','preview_new_island_canopy_v3.py',
                 'new_island_canopy_placement.py','new_island_native.py','new_island_art_native.py',
                 'new_island_lagoon_native.py','new_island_lagoon.json','new_island_art_pipeline.json',
                 'new_island_art_views.json','archive_new_island_shore.py'):
        files['scripts/'+name]=ROOT/'scripts/game'/name
    for launch in ('aaa04-shore-v8-editor-1','aaa04-shore-v8-editor-2'):
        for name in ('editor-process.json','editor.log'):files['launch/'+launch+'/'+name]=ROOT/'gates/new-island'/launch/name
    manifest={}
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as archive:
        for name,path in sorted(files.items()):
            data=path.read_bytes();manifest[name]=dict(bytes=len(data),sha256=sha(data));archive.writestr(name,data)
        archive.writestr('file-manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None
        for name,row in manifest.items():assert sha(archive.read(name))==row['sha256']
    print(json.dumps(dict(result='SHORE_EVIDENCE_ARCHIVE_PASS',files=len(files),bytes=out.stat().st_size,sha256=sha(out.read_bytes()))))

if __name__=='__main__':main()
