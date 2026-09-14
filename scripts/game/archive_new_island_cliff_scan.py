"""Preserve rejected scan fits and local donor suitability; canonical scene is unchanged."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
RAW=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-scan-source-1')
OUT=ROOT/'docs/audits/new-island/2026-09-15-cliff-scan'


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    assert OUT.is_dir() and OUT.resolve().drive.upper()=='D:' and not (OUT/'raw.zip').exists()
    restored=json.loads((RAW/'canonical-restored.json').read_text())
    assert restored['result']=='CANONICAL_SOURCE_RESTORED_CLEAN' and not restored['dirty']
    assert json.loads((RAW/'owner-closed.json').read_text(encoding='utf-8-sig'))['result']=='NO_SCENE_OWNER'
    assert sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==restored['map_sha256']
    assert sha(ROOT/'artifacts/islands/island_02/canopy-v018/DriftwoodCove_Canopy.blend')==restored['source_sha256']
    payloads={f'raw/{f.relative_to(RAW).as_posix()}':f for f in RAW.rglob('*') if f.is_file()}
    helpers=['preview_new_island_cliff_scan.py','author_new_island_scan_wall.py','new_island_scan_wall_v1.json',
             'new_island_scan_wall_v2.json','new_island_scan_wall_review_v1.json','archive_new_island_cliff_scan.py']
    for name in helpers:payloads['helpers/'+name]=ROOT/'scripts/game'/name
    donors=['coastal-cliff-04-source','coastal-cliff-02-source','namaqualand-cliff02-source','rock-face-source/rock_face_02']
    provenance=[]
    for folder in donors:
        source=ROOT/'artifacts/environment'/folder;proof=json.loads((source/'provenance.json').read_text())
        assert proof['license']=='CC0'
        payloads['provenance/'+folder+'/provenance.json']=source/'provenance.json'
        for name,pin in proof['files'].items():
            f=source/name;assert sha(f)==pin['sha256'],str(f)
            provenance.append(dict(path=f.relative_to(ROOT).as_posix(),sha256=pin['sha256'],bytes=f.stat().st_size))
    records=[]
    with zipfile.ZipFile(OUT/'raw.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,f in sorted(payloads.items()):
            z.write(f,name);records.append(dict(path=name,bytes=f.stat().st_size,sha256=sha(f)))
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and z.namelist()==[r['path'] for r in records]
        for row in records:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    pins=[]
    for revision in ['scan-wall-v001','scan-wall-v002']:
        folder=ROOT/'artifacts/islands/island_02'/revision
        manifest=json.loads((folder/'manifest.json').read_text());assert manifest['retention_ready'] is False
        assert sha(folder/'DriftwoodCove_ScanWall_Study.blend')==manifest['source_sha256']
        assert sha(folder/'author-executed.py')==manifest['author_sha256']
        for f in sorted(folder.rglob('*')):
            if f.is_file() and f.suffix!='.blend1':pins.append(dict(path=f.relative_to(ROOT).as_posix(),bytes=f.stat().st_size,sha256=sha(f)))
    for source,name in [(ROOT/'artifacts/islands/island_02/scan-wall-v002/inner_wall-source.png','scan-wall-v002-clay.png'),
        (RAW/'scan-wall-v002-material-inner-wall.png','scan-wall-v002-material.png'),(RAW/'rockface02-clay.png','rock-face-02.png')]:
        assert not (OUT/name).exists();shutil.copy2(source,OUT/name)
    report=dict(result='REJECTED_SCAN_STUDIES_ARCHIVED',files=records,asset_pins=pins,donor_pins=provenance,
        archive_sha256=sha(OUT/'raw.zip'),archive_bytes=(OUT/'raw.zip').stat().st_size,retained_map_sha256=restored['map_sha256'],
        scope='No native operations or retained art change. Original donor files/textures verified. V25/canopy-v018 remains authoritative.')
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(result=report['result'],payloads=len(records),asset_pins=len(pins),donor_pins=len(provenance),archive_bytes=report['archive_bytes'],sha256=report['archive_sha256'])))


if __name__=='__main__':main()
