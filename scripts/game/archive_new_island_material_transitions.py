"""Freeze actual cliff-transition and water-path evidence after native owners exit."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
AUDIT=ROOT/'docs/audits/new-island/2026-09-14-material-transitions'
PATTERNS=('aaa03-transition-*','aaa03-surface-transition-*','aaa03-shore-*','aaa04-water-path-*')

def sha(data):return hashlib.sha256(data).hexdigest()

def main():
    AUDIT.mkdir(parents=True,exist_ok=True);archive=AUDIT/'raw.zip'
    if archive.exists():raise RuntimeError('Retain previous evidence archive')
    paths={}
    for section in ('art-native','native'):
        for pattern in PATTERNS:
            for folder in sorted((BASE/section).glob(pattern)):
                for path in sorted(folder.rglob('*')):
                    if path.is_file():paths[section+'/'+path.relative_to(BASE/section).as_posix()]=path
    for pattern in PATTERNS:
        for folder in sorted((ROOT/'gates/new-island').glob(pattern)):
            for path in sorted(folder.rglob('*')):
                if path.is_file():paths['editor/'+path.relative_to(ROOT/'gates/new-island').as_posix()]=path
    for path in sorted((BASE/'aaa03-04-material-transition-control').rglob('*')):
        if path.is_file():paths['control/'+path.relative_to(BASE/'aaa03-04-material-transition-control').as_posix()]=path
    for name in ['new_island_surface_transition.py','new_island_water_path_native.py','new_island_water_path.json',
                 'new_island_art_native.py','new_island_art_views.json','new_island_surfaces.json','new_island_surfaces_v2.json',
                 'new_island_water_native.py','new_island_water.json','new_island_water_depth_native.py','new_island_water_depth.json',
                 'new_island_water_optics_native.py','new_island_water_optics.json','prepare_new_island_water_depth.py',
                 'new_island_water_review.py','new_island_water_review.json','capture_new_island_water_motion.ps1',
                 'shore_cost_motion.py','archive_new_island_material_transitions.py']:
        paths['source/'+name]=ROOT/'scripts/game'/name
    rows=[]
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for name,path in sorted(paths.items()):
            data=path.read_bytes();z.writestr(name,data);rows.append(dict(path=name,bytes=len(data),sha256=sha(data)))
        z.writestr('manifest.json',json.dumps(rows,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise RuntimeError('Archive CRC mismatch')
        for row in rows:
            if sha(z.read(row['path']))!=row['sha256']:raise RuntimeError('Archive payload hash mismatch')
    assets=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',
            ROOT/'artifacts/islands/island_02/massing-v011/DriftwoodCove_Massing.blend',
            ROOT/'artifacts/islands/island_02/canopy-v007/DriftwoodCove_Canopy.blend']
    for folder in ('Surface_V3','Water_V4','WaterDiagnostic_V1'):
        assets+=list((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/folder).glob('*.uasset'))
    result=dict(result='EXACT_ARCHIVE_VERIFIED',payloads=rows,archive_sha256=sha(archive.read_bytes()),archive_bytes=archive.stat().st_size,
                tracked_asset_sha256={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in assets},
                scope='Evidence integrity and material checkpoint only; no final AAA, played arrival, package or stereo acceptance.')
    (AUDIT/'payloads.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    for src,name in [
        ('aaa03-transition-baseline-1/cliff_crown_transition.png','cliff-before.png'),
        ('aaa03-transition-candidate-1/cliff_crown_transition.png','cliff-after.png'),
        ('aaa04-water-path-fresh-close-1/cliff_crown_transition.png','arch-water-after.png'),
        ('aaa04-water-path-fresh-whole-1/whole_island.png','compact-island.png'),
        ('aaa04-water-path-fresh-inner-1/inner_wall.png','lagoon-water.png')]:
        shutil.copy2(BASE/'art-native'/src,AUDIT/name)
    print(json.dumps({k:v for k,v in result.items() if k not in ('payloads','tracked_asset_sha256')}|dict(payload_count=len(rows)),indent=2))

if __name__=='__main__':main()
