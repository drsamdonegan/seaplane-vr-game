"""Archive rejected V26/V27 cliff studies and exact recovery, without changing the map."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
RAW=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-cliff-form'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    assert OUT.resolve().drive=='D:' and not (OUT/'raw.zip').exists()
    assert sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386'
    fixed=json.loads((RAW/'art-native/aaa03-cliff-form-rollback-fixed-1/result.json').read_text())
    recovery=json.loads((RAW/'art-native/aaa03-cliff-form-recovery-audit-1/result.json').read_text())
    assert fixed['result']=='CLIFF_FORM_RESTORED' and recovery['result']=='CLIFF_FORM_RECOVERY_AUDIT_PASS'
    payloads={}
    folders=[RAW/'aaa03-cliff-form-source-1',RAW/'native/aaa03-cliff-form-clean-close-1']
    folders+=sorted((RAW/'art-native').glob('aaa03-cliff-form-*'))
    folders+=sorted((ROOT/'gates/new-island').glob('aaa03-cliff-form-*'))
    for folder in folders:
        for f in folder.rglob('*'):
            if f.is_file():payloads[folder.name+'/'+f.relative_to(folder).as_posix()]=f
    helpers=['inspect_new_island_cliff_form.py','author_new_island.py','new_island_massing_geometry_v26.py',
        'new_island_massing_geometry_v27.py','new_island_massing_v26.json','new_island_massing_v27.json',
        'audit_new_island_cliff_form.py','prepare_new_island_cliff_form_contacts.py','new_island_cliff_form_native.py',
        'new_island_native.py','new_island_art_native.py','archive_new_island_cliff_form.py']
    for name in helpers:payloads['helpers/'+name]=ROOT/'scripts/game'/name
    records=[]
    with zipfile.ZipFile(OUT/'raw.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,f in sorted(payloads.items()):
            data=f.read_bytes();z.writestr(name,data);records.append(dict(path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and z.namelist()==[r['path'] for r in records]
        for row in records:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    pins=[]
    for folder in ('artifacts/islands/island_02/massing-v026','artifacts/islands/island_02/massing-v027','unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Massing_V27'):
        for f in sorted((ROOT/folder).rglob('*')):
            if f.is_file():pins.append(dict(path=f.relative_to(ROOT).as_posix(),bytes=f.stat().st_size,sha256=sha(f)))
    for label,run,view in [('before-wall','before-wall','inner_wall'),('candidate-wall','candidate-wall','inner_wall'),
                           ('before-aerial','before-aerial','whole_island'),('candidate-aerial','candidate-aerial','whole_island')]:
        shutil.copy2(RAW/f'art-native/aaa03-cliff-form-{run}-1/{view}.png',OUT/(label+'.png'))
    report=dict(result='REJECTED_CLIFF_STUDIES_ARCHIVED',files=records,asset_pins=pins,archive_sha256=sha(OUT/'raw.zip'),
        archive_bytes=(OUT/'raw.zip').stat().st_size,retained_map_sha256=fixed['map_sha256'],recovery='PASS',
        scope='V26/V27 are rejected candidates. V25 terrain, canopy-v18 and SurfaceV7 remain authoritative.')
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(result=report['result'],payloads=len(records),asset_pins=len(pins),archive_bytes=report['archive_bytes'],sha256=report['archive_sha256'])))

if __name__=='__main__':main()
