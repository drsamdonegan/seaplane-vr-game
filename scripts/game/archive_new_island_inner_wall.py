"""Archive two unretained source studies without implying native qualification."""
from pathlib import Path
import hashlib,json,zipfile,subprocess
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-inner-wall-study'
CONTROL=BASE/'aaa03-inner-strata-source-1'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
def main():
    closed=json.loads((CONTROL/'closed-final-readback.json').read_text(encoding='utf-8-sig'));assert not closed['owners'] and not closed['listeners']
    pins={
        'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':'dfe4a6b702d3f9427a402080290893cb8b2fd3233819c24729cdaf370082de6e',
        'artifacts/islands/island_02/massing-v030/DriftwoodCove_Massing.blend':'78ce37dfc7b5e2158f75ba3c04d8653a110fe342ec8f9a897ceeebb40972dbb8',
        'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend':'b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'}
    for name,pin in pins.items():assert sha(ROOT/name)==pin
    retained=json.loads((ROOT/'docs/audits/new-island/2026-09-15-outcrop-retained/manifest.json').read_text())
    for record in retained['native_assets']+retained['selectors']:assert sha(ROOT/record['path'])==record['sha256']
    raw=OUT/'raw.zip';inventory=[]
    with zipfile.ZipFile(raw,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in sorted(CONTROL.rglob('*')):
            if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
            key=p.relative_to(CONTROL).as_posix();z.write(p,key);inventory.append(dict(path=key,sha256=sha(p),bytes=p.stat().st_size))
    with zipfile.ZipFile(raw) as z:
        assert len(z.namelist())==len(inventory)
        for record in inventory:
            with z.open(record['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==record['sha256']
    sources=[]
    for name in ('lagoon-wall-v001','lagoon-wall-v002'):
        for p in sorted((ROOT/'artifacts/islands/island_02'/name).iterdir()):
            if p.is_file() and p.suffix not in ('.pyc','.blend1'):sources.append(row(p))
    result=dict(result='INNER_WALL_SOURCE_STUDIES_UNRETAINED',native_mutations=0,retained_pins=pins,retained_selectors_and_assets_exact=True,
        source_files=sources,archive_inventory=inventory,archive_sha256=sha(raw),archive_members=len(inventory),closed=closed,
        natural_plant_replacement_complete=822,goal_status='active',AAA_complete=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('result','native_mutations','archive_members','archive_sha256','natural_plant_replacement_complete')},indent=2))
if __name__=='__main__':main()
