"""Preserve the restored native boundary comparison and exact source payloads."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-outcrop-boundary'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    source=ROOT/'artifacts/islands/island_02/ground-feather-v002'
    control=BASE/'aaa03-outcrop-boundary-native-1'
    restored=json.loads((BASE/'art-native/aaa03-boundary2-restore-1/result.json').read_text())
    closed=json.loads((control/'closed-readback.json').read_text(encoding='utf-8-sig'))
    assert restored['result']=='RIM_EXACT_WORLD_RESTORED' and not closed['owners'] and not closed['listeners']
    map_file=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert sha(map_file)==restored['map_sha256']=='cf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c'
    for state in ('before','after'):
        for label,name in [('close','rim_close'),('detail','rock_detail'),('aerial','whole_island')]:
            dst=OUT/f'native-{state}-{label}.png';assert not dst.exists()
            shutil.copyfile(BASE/f'art-native/aaa03-boundary2-{state}-{label}-1/{name}.png',dst)
    shutil.copyfile(BASE/'art-native/aaa03-boundary2-retained-aerial-1/whole_island.png',OUT/'retained-canopy.png')
    raw=OUT/'raw.zip';assert not raw.exists();inventory=[]
    directories=[('source-control',BASE/'aaa03-outcrop-boundary-source-1'),('native-control',control),('native-close',BASE/'native/aaa03-boundary2-close-1')]
    directories += [(f'native/{p.name}',p) for p in sorted((BASE/'art-native').glob('aaa03-boundary2-*')) if p.is_dir()]
    with zipfile.ZipFile(raw,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for prefix,folder in directories:
            for p in sorted(folder.rglob('*')):
                if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
                key=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,key)
                inventory.append(dict(path=key,sha256=sha(p),bytes=p.stat().st_size))
    with zipfile.ZipFile(raw) as z:
        assert z.testzip() is None and len(z.namelist())==len(inventory)
        for row in inventory:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    files=[]
    for folder in [source,ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/GroundFeather_V2']:
        for p in sorted(folder.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
                files.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
    result=dict(result='OUTCROP_BOUNDARY_COMPARISON_ARCHIVED_RESTORED',candidate_retained=False,AAA_complete=False,
        retained_map_sha256=sha(map_file),replacement_plants_verified=822,
        archive_sha256=sha(raw),archive_members=len(inventory),archive_inventory=inventory,study_files=files,
        curated_images=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(OUT.glob('*.png'))])
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('archive_inventory','study_files','curated_images')},indent=2))

if __name__=='__main__':main()
