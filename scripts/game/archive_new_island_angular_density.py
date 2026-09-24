"""Archive the lighter rim study and complete V29/canopy20 retention evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
AUDIT=ROOT/'docs/audits/new-island/2026-09-15-angular-density-retained'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def files(p):return sorted(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts and x.suffix not in ('.pyc','.blend1'))
def pin(p):return dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p))
def main():
    assert not (AUDIT/'raw.zip').exists()
    control=BASE/'aaa03-angular-density-native-1';integration=BASE/'aaa03-angular-integration-1'
    for path in [control/'closed-readback.json',integration/'closed-readback.json']:
        c=read(path);assert not c['owners'] and not c['listeners']
    fresh=read(BASE/'art-native/aaa03-v29-fresh-audit-1/result.json')
    assert fresh['result']=='V29_CANOPY20_FRESH_AUDIT_PASS'
    source=ROOT/'artifacts/islands/island_02/rim-v020'
    assert read(source/'qualification-decision.json')['result']=='LIGHTER_RIM_VISUAL_MOTION_COST_QUALIFIED'
    mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert sha(mapfile)==fresh['map_sha256']==read(integration/'RETENTION.json')['map_sha256']
    sources=sum([files(ROOT/'artifacts/islands/island_02'/v) for v in ['rim-v019','rim-v020','massing-v029','canopy-v020']],[])
    native=sum([files(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/v) for v in ['Rim_V20','Massing_V29']],[])
    evidence=[]
    def copy(src,name):
        dst=AUDIT/name;assert not dst.exists() and src.read_bytes().endswith(b'IEND\xaeB`\x82');shutil.copy2(src,dst);evidence.append(pin(dst))
    for side in ['before','after']:
        for label,name in dict(aerial='whole_island',inner='inner_wall',detail='rock_detail',close='rim_close').items():
            copy(BASE/f'art-native/aaa03-rim-v20-{side}-{label}-1/{name}.png',f'native-{side}-{label}.png')
    frames=read(BASE/'art-native/aaa03-rim-v20-motion-1/capture-times.json')
    for i in [0,len(frames)//2,len(frames)-1]:copy(BASE/f'art-native/aaa03-rim-v20-motion-1/native-{i:03}.png',f'motion-{i:03}.png')
    for label,name in dict(aerial='whole_island',arch='arch_passage').items():copy(BASE/f'art-native/aaa03-v29-fresh-{label}-1/{name}.png',f'retained-{label}.png')
    raw=[]
    for directory in [BASE/'aaa03-angular-density-source-1',control,integration]:raw.extend(files(directory))
    for pattern in ['aaa03-rim-v20-*','aaa03-v29-*']:
        for parent in ['art-native','native']:
            for directory in sorted((BASE/parent).glob(pattern)):raw.extend(files(directory))
    members=[]
    with zipfile.ZipFile(AUDIT/'raw.zip','x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(set(raw)):
            name=p.relative_to(BASE).as_posix();z.write(p,name);members.append(dict(path=name,bytes=p.stat().st_size,sha256=sha(p)))
    with zipfile.ZipFile(AUDIT/'raw.zip') as z:
        assert z.testzip() is None and z.namelist()==[x['path'] for x in members]
        for row in members:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    selectors=[ROOT/'scripts/game'/n for n in ['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_rock_patch_native.py']]
    r=dict(result='LIGHTER_ANGULAR_RIM_RETAINED_V29_CANOPY20',source_files=[pin(p) for p in sources],native_assets=[pin(p) for p in native],map=pin(mapfile),selectors=[pin(p) for p in selectors],comparison_images=evidence,raw_archive=pin(AUDIT/'raw.zip'),raw_members=members,helper=pin(Path(__file__)),goal_active=True,current_package=False)
    (AUDIT/'manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(result=r['result'],source_files=len(sources),native_assets=len(native),raw_members=len(members),archive_sha256=r['raw_archive']['sha256']),indent=2))
if __name__=='__main__':main()
