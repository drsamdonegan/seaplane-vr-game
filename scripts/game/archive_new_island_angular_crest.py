"""Preserve V14-V18 source attempts and the completed serial Unreal comparison."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
AUDIT=ROOT/'docs/audits/new-island/2026-09-15-angular-crest'
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def pin(path):return dict(path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=sha(path))
def files(directory):return sorted(p for p in directory.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.blend1'))
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def main():
    assert not (AUDIT/'raw.zip').exists()
    control=BASE/'aaa03-angular-crest-native-1'
    closed=read(control/'closed-readback.json');assert not closed['owners'] and not closed['listeners']
    restored=read(BASE/'art-native/aaa03-rim-v18-restore-1/result.json');assert restored['result']=='RIM_EXACT_WORLD_RESTORED'
    assert read(BASE/'native/aaa03-rim-v18-clean-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert 'LogExit: Exiting.' in (control/'session/editor.log').read_text(encoding='utf-8-sig')
    source=ROOT/'artifacts/islands/island_02/rim-v018'
    assert read(source/'qualification-decision.json')['result']=='LOCAL_VISUAL_MOTION_PASS_COST_MEASURED_OPTIMIZE_BEFORE_EXPANSION'
    map_file=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert sha(map_file)==restored['map_sha256']=='46da8664a364b18ded624c821ab449f70a6bf6061ae6c53d601c2bbc0d77de30'
    source_files=sum([files(ROOT/f'artifacts/islands/island_02/rim-v{revision:03}') for revision in range(14,19)],[])
    native_files=files(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Rim_V18');assert len(native_files)==5
    evidence=[]
    for side in ('before','after'):
        for view,name in dict(inner='inner_wall',aerial='whole_island',detail='rock_detail',close='rim_close').items():
            src=BASE/f'art-native/aaa03-rim-v18-{side}-{view}-1/{name}.png';dst=AUDIT/f'native-{side}-{view}.png'
            assert src.read_bytes().endswith(b'IEND\xaeB`\x82') and not dst.exists();shutil.copy2(src,dst);evidence.append(pin(dst))
    for i in (0,25,50):
        src=BASE/f'art-native/aaa03-rim-v18-motion-1/native-{i:03}.png';dst=AUDIT/f'motion-{i:03}.png'
        assert not dst.exists();shutil.copy2(src,dst);evidence.append(pin(dst))
    raw=[]
    for directory in [BASE/'aaa03-angular-crest-source-1',control,BASE/'native/aaa03-rim-v18-clean-close-1']:
        raw.extend(files(directory))
    for directory in sorted((BASE/'art-native').glob('aaa03-rim-v18-*-1')):raw.extend(files(directory))
    members=[]
    with zipfile.ZipFile(AUDIT/'raw.zip','x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for path in sorted(set(raw)):
            name=path.relative_to(BASE).as_posix();archive.write(path,name)
            members.append(dict(path=name,bytes=path.stat().st_size,sha256=sha(path)))
    with zipfile.ZipFile(AUDIT/'raw.zip') as archive:
        assert archive.testzip() is None and archive.namelist()==[x['path'] for x in members]
        for row in members:assert hashlib.sha256(archive.read(row['path'])).hexdigest()==row['sha256']
    result=dict(result='ANGULAR_CREST_VISUAL_MOTION_PASS_COST_MEASURED_BASELINE_RESTORED',source_files=[pin(p) for p in source_files],native_trial_assets=[pin(p) for p in native_files],retained_files=[pin(map_file),pin(ROOT/'artifacts/islands/island_02/massing-v028/DriftwoodCove_Massing.blend'),pin(ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend')],comparison_images=evidence,raw_archive=pin(AUDIT/'raw.zip'),raw_members=members,helper=pin(Path(__file__)),motion_cost_run=True,retained=False,goal_active=True)
    (AUDIT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(result=result['result'],source_files=len(source_files),native_assets=len(native_files),raw_members=len(members),raw_bytes=sum(x['bytes'] for x in members),archive_sha256=result['raw_archive']['sha256']),indent=2))
if __name__=='__main__':main()
