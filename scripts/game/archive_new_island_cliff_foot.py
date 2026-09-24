"""Archive a technically checked but visually unretained wall comparison."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-cliff-foot-study'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
def main():
    closed=json.loads((BASE/'aaa03-cliff-foot-native-1/closed-readback.json').read_text(encoding='utf-8-sig'));assert not closed['owners'] and not closed['listeners']
    restore=json.loads((BASE/'art-native/aaa03-foot-restore-1/result.json').read_text());check=json.loads((BASE/'art-native/aaa03-foot-check-1/result.json').read_text())
    assert restore['result']=='CLIFF_FOOT_EXACT_WORLD_RESTORED' and check['result']=='CLIFF_FOOT_APPLIED_UNSAVED'
    old=json.loads((ROOT/'docs/audits/new-island/2026-09-15-inner-wall-study/manifest.json').read_text());pins=old['retained_pins']
    for p,digest in pins.items():assert sha(ROOT/p)==digest
    retained=json.loads((ROOT/'docs/audits/new-island/2026-09-15-outcrop-retained/manifest.json').read_text())
    for r in retained['native_assets']+retained['selectors']:assert sha(ROOT/r['path'])==r['sha256']
    folders=[(name,BASE/name) for name in ('aaa03-cliff-foot-source-1','aaa03-cliff-foot-native-1')]
    folders.extend(('native/'+p.name,p) for p in sorted((BASE/'art-native').glob('aaa03-foot-*')) if p.is_dir())
    folders.append(('close/aaa03-foot-close-1',BASE/'native/aaa03-foot-close-1'))
    raw=OUT/'raw.zip';inventory=[]
    with zipfile.ZipFile(raw,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for prefix,folder in folders:
            for p in sorted(folder.rglob('*')):
                if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
                key=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,key);inventory.append(dict(path=key,sha256=sha(p),bytes=p.stat().st_size))
    with zipfile.ZipFile(raw) as z:
        assert len(z.namelist())==len(inventory)
        for r in inventory:
            with z.open(r['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['sha256']
    sources=[row(p) for p in sorted((ROOT/'artifacts/islands/island_02/cliff-foot-v001').iterdir()) if p.is_file() and p.suffix not in ('.pyc','.blend1')]
    assets=[row(p) for p in sorted((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CliffFoot_V1').glob('*.uasset'))]
    result=dict(result='CLIFF_FOOT_NATIVE_REVIEW_RESTORED_NOT_RETAINED',source_files=sources,native_assets=assets,retained_pins=pins,
        archive_members=len(inventory),archive_sha256=sha(raw),archive_inventory=inventory,source_native_checked=True,native_assets_unbound=True,
        technical_check=check,restoration=restore,closed=closed,goal_status='active',AAA_complete=False,motion_cost_run=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('result','archive_members','archive_sha256','native_assets_unbound')},indent=2))
if __name__=='__main__':main()
