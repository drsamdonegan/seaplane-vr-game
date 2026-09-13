"""Freeze the completed Water_V1 checkpoint; integrity is not product acceptance."""
from pathlib import Path
import hashlib,json,shutil,zipfile

ROOT=Path(__file__).resolve().parents[2]
AUDIT=ROOT/'docs/audits/new-island/2026-09-14-water-reflections'
BASE=Path('D:/SeaplaneVR-Authoring/new-island')

def sha(data):return hashlib.sha256(data).hexdigest()

def main():
    archive=AUDIT/'raw.zip';assert not archive.exists()
    paths={}
    for section in ('art-native','native'):
        for folder in sorted((BASE/section).glob('aaa04-water-v1-*')):
            for path in sorted(folder.rglob('*')):
                if path.is_file():paths[section+'/'+path.relative_to(BASE/section).as_posix()]=path
    for folder in sorted((ROOT/'gates/new-island').glob('aaa04-water-v1-*')):
        for path in sorted(folder.rglob('*')):
            if path.is_file():paths['editor/'+path.relative_to(ROOT/'gates/new-island').as_posix()]=path
    for path in sorted((ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa04-water-v1-cost-1-*.csv')):
        paths['csv/'+path.name]=path
    sources=['new_island_water_native.py','new_island_water.json','new_island_native.py',
             'new_island_art_native.py','new_island_art_views.json','beach_detail_cost.py',
             'analyze_new_island_water_cost.py','archive_new_island_water.py']
    for name in sources:paths['source/'+name]=ROOT/'scripts/game'/name
    rows=[]
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for name,path in sorted(paths.items()):
            data=path.read_bytes();z.writestr(name,data)
            rows.append(dict(path=name,bytes=len(data),sha256=sha(data)))
        z.writestr('manifest.json',json.dumps(rows,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for row in rows:assert sha(z.read(row['path']))==row['sha256']
    result=dict(result='EXACT_ARCHIVE_VERIFIED',payloads=rows,archive_sha256=sha(archive.read_bytes()),
                archive_bytes=archive.stat().st_size,scope='Evidence integrity only; no final AAA/play/stereo acceptance')
    (AUDIT/'payloads.json').write_text(json.dumps(result,indent=2)+'\n')
    for src,name in [('aaa04-water-v1-overhead-built-1/lagoon_overhead.png','lagoon-overhead.png'),
                     ('aaa04-water-v1-reopen-inner-1/inner_wall.png','lagoon-water.png'),
                     ('aaa04-water-v1-reopen-entrance-1/entrance_taxi.png','rock-arch.png')]:
        shutil.copy2(BASE/'art-native'/src,AUDIT/name)
    print(json.dumps({k:v for k,v in result.items() if k!='payloads'}|dict(payload_count=len(rows)),indent=2))

if __name__=='__main__':main()
