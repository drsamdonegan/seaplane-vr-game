"""Archive the completed, restored outer-shoulder study without changing game assets."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-outer-shoulder-study'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def run():
    native=BASE/'art-native';source_control=BASE/'aaa03-outer-shoulder-source-1'
    native_control=BASE/'aaa03-outer-shoulder-native-1'
    restored=json.loads((native/'aaa03-rim-v24-restore-1/result.json').read_text())
    closed=json.loads((native_control/'closed-readback.json').read_text(encoding='utf-8-sig'))
    assert restored['result']=='RIM_EXACT_WORLD_RESTORED' and not closed['owners'] and not closed['listeners']
    mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert sha(mapfile)==restored['map_sha256']=='cf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c'
    for state in ['before','after']:
        for view,name in [('close','rim_close'),('detail','rock_detail'),('aerial','whole_island')]:
            src=native/f'aaa03-rim-v24-{state}-{view}-1'/f'{name}.png'
            dst=OUT/f'native-{state}-{view}.png';assert not dst.exists();shutil.copyfile(src,dst)
    for src,name in [(ROOT/'artifacts/islands/island_02/rim-v021/before-close-context.png','source-before.png'),
                     (ROOT/'artifacts/islands/island_02/rim-v024/context-supported.png','source-supported.png')]:
        dst=OUT/name;assert not dst.exists();shutil.copyfile(src,dst)
    raw=OUT/'raw.zip';assert not raw.exists();inventory=[]
    directories=[('source-control',source_control),('native-control',native_control),('native-close',BASE/'native/aaa03-rim-v24-close-1')]
    directories += [(f'native/{p.name}',p) for p in sorted(native.glob('aaa03-rim-v24-*')) if p.is_dir()]
    directories += [(f'source/rim-v{i:03}',ROOT/f'artifacts/islands/island_02/rim-v{i:03}') for i in range(21,25)]
    with zipfile.ZipFile(raw,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for prefix,folder in directories:
            for p in sorted(folder.rglob('*')):
                if not p.is_file() or '__pycache__' in p.parts or p.suffix in ('.blend','.fbx','.npz','.pyc'):continue
                key=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,key)
                inventory.append(dict(path=key,sha256=sha(p),bytes=p.stat().st_size))
    with zipfile.ZipFile(raw) as z:
        assert z.testzip() is None and len(z.namelist())==len(inventory)
        for row in inventory:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    files=[]
    for folder in [ROOT/f'artifacts/islands/island_02/rim-v{i:03}' for i in range(21,25)]+[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Rim_V24']:
        for p in sorted(folder.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
                files.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
    report=dict(result='OUTER_SHOULDER_STUDY_ARCHIVED_RESTORED',retained_map_sha256=sha(mapfile),
                source_sha256='82fe070079750cfea65101dd283d05028263f41db493ac8ed915eb64858d92a7',
                candidate_retained=False,AAA_complete=False,archive_sha256=sha(raw),archive_members=len(inventory),
                archive_inventory=inventory,study_files=files,
                curated_images=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(OUT.glob('*.png'))])
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('archive_inventory','study_files','curated_images')},indent=2))

if __name__=='__main__':run()
