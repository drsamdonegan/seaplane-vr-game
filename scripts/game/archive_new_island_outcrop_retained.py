"""Archive the qualified combined outcrop, complete source and fresh native retention."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-outcrop-retained'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
def main():
    retained=json.loads((BASE/'aaa03-outcrop-integration-1/RETENTION.json').read_text())
    fresh=json.loads((BASE/'art-native/aaa03-v30-fresh-audit-1/result.json').read_text())
    closed=json.loads((BASE/'aaa03-outcrop-integration-fresh-1/closed-readback.json').read_text(encoding='utf-8-sig'))
    map_file=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert fresh['result']=='V30_CANOPY21_FRESH_AUDIT_PASS' and fresh['map_sha256']==retained['map_sha256']==sha(map_file)
    assert not closed['owners'] and not closed['listeners']
    for folder in (BASE/'art-native').glob('aaa03-rim-v25-cost-*'):
        receipt=folder/'result.json'
        if not receipt.exists():continue
        for stage in json.loads(receipt.read_text()).get('stages',[]):
            source=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];target=folder/source.name
            if source.exists():
                if target.exists():assert sha(source)==sha(target)
                else:shutil.copyfile(source,target)
    for view,file in [('aerial','whole_island'),('arch','arch_passage'),('inner','inner_wall')]:
        shutil.copyfile(BASE/f'art-native/aaa03-v30-fresh-{view}-1/{file}.png',OUT/f'native-{view}.png')
    shutil.copyfile(BASE/'art-native/aaa03-rim-v25-motion-caps-1/native-020.png',OUT/'qualified-cap-motion.png')
    directories=[(name,BASE/name) for name in ['aaa03-outcrop-qualification-1','aaa03-outcrop-integration-source-1','aaa03-outcrop-integration-1','aaa03-outcrop-integration-fresh-1']]
    for pattern in ['aaa03-rim-v25-*','aaa03-v30-*']:
        directories += [(f'native/{p.name}',p) for p in sorted((BASE/'art-native').glob(pattern)) if p.is_dir()]
    directories += [(f'close/{p.name}',p) for p in sorted((BASE/'native').glob('aaa03-v30-*')) if p.is_dir()]
    directories.append(('close/aaa03-rim-v25-close-1',BASE/'native/aaa03-rim-v25-close-1'))
    raw=OUT/'raw.zip';inventory=[]
    with zipfile.ZipFile(raw,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for prefix,folder in directories:
            for p in sorted(folder.rglob('*')):
                if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
                key=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,key);inventory.append(dict(path=key,sha256=sha(p),bytes=p.stat().st_size))
    with zipfile.ZipFile(raw) as z:
        assert len(z.namelist())==len(inventory) and len(set(z.namelist()))==len(inventory)
        for r in inventory:
            with z.open(r['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['sha256']
    sources=[];assets=[]
    for name in ['rim-v025','massing-v030','canopy-v021']:
        for p in sorted((ROOT/'artifacts/islands/island_02'/name).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.blend1'):sources.append(row(p))
    for name in ['Massing_V30','Surface_V8']:
        for p in sorted((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/name).rglob('*.uasset')):assets.append(row(p))
    selectors=[row(ROOT/'scripts/game'/n) for n in ['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_surfaces.json','new_island_surfaces_v8.json']]
    result=dict(result='V30_CANOPY21_OUTCROP_RETAINED_AND_FRESH_VERIFIED',canonical_native_retained=True,AAA_complete=False,
        map=row(map_file),selectors=selectors,source_files=sources,native_assets=assets,replacement_plants=822,
        archive_sha256=sha(raw),archive_members=len(inventory),archive_inventory=inventory,
        images=[row(p) for p in OUT.glob('*.png')])
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['result','archive_sha256','archive_members','replacement_plants']},indent=2))
if __name__=='__main__':main()
