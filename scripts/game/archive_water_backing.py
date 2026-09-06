"""Preserve the two completed Pass3 water controls, sources and exact payload bytes."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/audits/2026-09-06-water-backing'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def main():
    assert not DEST.exists(), 'Retain earlier archive'
    # Recover the exact preflight2/import source from the final source and its
    # single later view-restoration addition; receipt hash must prove exact bytes.
    source=(ROOT/'scripts/game/water_backing_grid.py').read_bytes()
    later=b"""                base=receipt(BEGIN)
                if mode=='FINISH' and base['pid']!=os.getpid():
                    base=receipt('p3-water-grid-audit-1')
                    A.require(base['result']=='AUDIT_VERIFIED','Successful current fresh audit required')
                else: A.require(base['result']=='BEGIN_VERIFIED','Successful scene baseline required')
                A.require(base['pid']==os.getpid(),'Same active scene-control editor required')"""
    earlier=b"                base=receipt(BEGIN);A.require(base['result']=='BEGIN_VERIFIED' and base['pid']==os.getpid(),'Same active scene-control editor required')"
    if b'\r\n' in source: later=later.replace(b'\n',b'\r\n')
    assert source.count(later)==1
    original=source.replace(later,earlier)
    expected=read(ROOT/'gates/mcp/p3-water-grid-import-1/result.json')['sources']['scripts/game/water_backing_grid.py']
    assert hashlib.sha256(original).hexdigest()==expected, 'Reconstructed source does not match native receipt'
    restored=ROOT/'gates/p3-water-grid/water_backing_grid-preflight2-import1.py'
    assert not restored.exists();restored.write_bytes(original)
    files=[]
    for relative,folder in [('gates/p3-water-backing','control2'),('gates/p3-water-grid','control3')]:
        files.extend((p,Path(folder)/p.relative_to(ROOT/relative)) for p in (ROOT/relative).rglob('*') if p.is_file())
    for directory in sorted((ROOT/'gates/mcp').glob('p3-water-backing-*'))+sorted((ROOT/'gates/mcp').glob('p3-water-grid-*')):
        files.extend((p,Path('native')/directory.name/p.relative_to(directory)) for p in directory.rglob('*') if p.is_file())
    source_files=set(read(ROOT/'gates/mcp/p3-water-grid-finish-1/result.json')['sources'])
    source_files.update(['scripts/game/water_backing_probe.py','scripts/game/archive_water_backing.py'])
    files.extend((ROOT/p,Path('source')/p) for p in source_files)
    files.append((ROOT/'artifacts/environment/water-backing-v1/manifest.json',Path('candidate-manifest.json')))
    rows=[]
    for source_file,relative in sorted(files,key=lambda row:row[1].as_posix()):
        target=DEST/relative;assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source_file,target);assert sha(source_file)==sha(target)
        rows.append({'path':relative.as_posix(),'source':source_file.relative_to(ROOT).as_posix(),'bytes':target.stat().st_size,'sha256':sha(target)})
    (DEST/'.gitattributes').write_text('**/* -text\n',encoding='utf-8')
    assets=read(ROOT/'artifacts/environment/water-backing-v1/manifest.json')['files']
    asset=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Environment/WaterBacking_V1/SM_DeepOcean_Grid200.uasset'
    assets[asset.relative_to(ROOT).as_posix()]=sha(asset)
    report={'schema':'water-backing-controls-archive-v1','result':'EXACT_ARCHIVE_VERIFIED','payloads':rows,
            'count':len(rows),'bytes':sum(r['bytes'] for r in rows),'candidate_files':assets,
            'production_map_sha256':sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),
            'decision':'Both scene controls restored. Candidate grid saved only as unused diagnostic asset. Water visual campaign PARKED3/3.',
            'whole_game_acceptance':False}
    (DEST/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('payloads','candidate_files')},indent=2))


if __name__=='__main__': main()
