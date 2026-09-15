"""Archive a rejected source study after clean closure; preserve all native state."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/shore-rock-v001';CONTROL=DATA/'aaa04-shore-rock-source-1'
OUT=ROOT/'docs/audits/new-island/2026-09-16-shore-rock-study'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    closed=read(CONTROL/'closed-readback.json');assert closed['result']=='AUTHORING_OWNERS_EXIT_VERIFIED' and not closed['owners'] and not closed['listeners']
    review=read(HERE/'visual-review.json');assert review['decision']=='DO_NOT_IMPORT_OR_RETAIN_FAILED_GEOMETRY'
    assert not any(HERE.glob('*.fbx')) and not (HERE/'export-manifest.json').exists()
    pins={
      'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':'a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e',
      'artifacts/islands/island_02/massing-v031/DriftwoodCove_Massing.blend':'269aa6f35621cfac27445d14ff4181bfa9393f853c1afaf20432eb57e6460348',
      'artifacts/islands/island_02/canopy-v022/DriftwoodCove_Canopy.blend':'f6f221bcfd4129b13932e0033562b17cf575c080bfe13351157c3915c3330468'}
    for relative,digest in pins.items():assert sha(ROOT/relative)==digest
    selectors=['scripts/game/new_island_art_pipeline.json','scripts/game/new_island_canopy_placement.py','scripts/game/new_island_lagoon.json','scripts/game/new_island_native.py','scripts/game/new_island_rock_patch_native.py']
    for name in selectors:assert subprocess.check_output(['git','show','HEAD:'+name],cwd=ROOT)==(ROOT/name).read_bytes()
    for name in review['reviewed']:shutil.copy2(HERE/name,OUT/name)
    raw={p.name:p for p in CONTROL.iterdir() if p.is_file() and not p.name.startswith('checkpoint-')}
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    for p in HERE.iterdir():
        if not p.is_file():continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    report=dict(result='REJECTED_SOURCE_STUDY_CHECKPOINT',retained_pins=pins,files=files,selectors={p:sha(ROOT/p) for p in selectors},raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip'),bytes=(OUT/'raw.zip').stat().st_size),full_AAA_complete=False,tree_replacement_complete=True,native_mutations=False,owners_closed=True)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file());paths=sorted(paths)
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip(),'Do not mix another staged change'
    (CONTROL/'checkpoint-paths.json').write_text(json.dumps(paths,indent=2)+'\n');spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=set(paths)
    (CONTROL/'checkpoint-staged.json').write_text(json.dumps(dict(files=len(staged),paths=staged,pins=pins),indent=2)+'\n')
    print(json.dumps(dict(result='SOURCE_STUDY_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw))))
if __name__=='__main__':main()
