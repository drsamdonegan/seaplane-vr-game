"""Archive a closed retained revision, verify its artifacts and stage only this change."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/massing-v032';CANOPY=HERE.parent/'canopy-v023'
CONTROL=DATA/'aaa04-shore-retention-native-1';OUT=ROOT/'docs/audits/new-island/2026-09-16-shore-retained'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    closed=read(CONTROL/'closed-readback.json');assert closed['result']=='EDITOR_OWNER_EXIT_VERIFIED' and not closed['owners'] and not closed['listeners']
    retained=read(HERE/'retention.json');review=read(HERE/'integration-review.json')
    assert retained['result']=='V32_C23_SAVED_REOPENED' and review['decision']=='RETAIN_QUALIFIED_SHORE_TRANSITION'
    assert read(DATA/'art-native/aaa04-retention-audit-1/result.json')['result']=='V32_C23_RETENTION_AUDIT_PASS'
    pins={'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':retained['map_sha256'],'artifacts/islands/island_02/massing-v032/DriftwoodCove_Massing.blend':retained['source_sha256'],'artifacts/islands/island_02/canopy-v023/DriftwoodCove_Canopy.blend':retained['canopy_source_sha256']}
    for relative,digest in pins.items():assert sha(ROOT/relative)==digest
    raw={}
    def include(folder,label):
        for p in folder.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('checkpoint-'):raw[label+'/'+p.relative_to(folder).as_posix()]=p
    for folder in (CONTROL,DATA/'aaa04-shore-retention-source-1'):include(folder,folder.name)
    for request in CONTROL.glob('*-request.json'):
        run=read(request).get('arguments',{}).get('arguments',{}).get('run_id')
        if run:
            for kind in ('art-native','native'):
                if (DATA/kind/run).is_dir():include(DATA/kind/run,kind+'/'+run)
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    for folder in (HERE,CANOPY,ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Massing_V32'):
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    scripts=['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_surfaces.json','new_island_water.json','new_island_water_shore.json','new_island_shore_transition.json','new_island_art_native.py','new_island_lagoon_native.py','new_island_water_native.py','new_island_water_shore_native.py','new_island_shore_transition_native.py','new_island_rock_patch_native.py']
    scripts=['scripts/game/'+x for x in scripts]
    for path in scripts:
        if path.endswith('.py'):ast.parse((ROOT/path).read_text(encoding='utf-8-sig'))
    report=dict(result='V32_C23_RETAINED_CHECKPOINT',retained_pins=pins,files=files,selectors_and_helpers={p:sha(ROOT/p) for p in scripts},raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip'),bytes=(OUT/'raw.zip').stat().st_size),full_AAA_complete=False,owners_closed=True)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    paths=set(files)|set(pins)|set(scripts)|{'.gitattributes','docs/goals/GAME-STATE.md'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file());paths=sorted(paths)
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    (CONTROL/'checkpoint-paths.json').write_text(json.dumps(paths,indent=2)+'\n');spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','-f','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)==set(paths)
    (CONTROL/'checkpoint-staged.json').write_text(json.dumps(dict(files=len(staged),paths=staged,pins=pins),indent=2)+'\n')
    print(json.dumps(dict(result='SCOPED_RETAINED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw))))
if __name__=='__main__':main()
