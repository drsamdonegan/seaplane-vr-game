"""Archive completed Pass3.F culling evidence without altering native payload bytes."""
from pathlib import Path
import hashlib,json,shutil

ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/audits/2026-09-06-canopy-distance'
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def main():
    assert not DEST.exists(),'Retain earlier archive'
    files=[]
    for relative,label in [('gates/p3-canopy-distance','control'),('gates/p3-canopy-composition','host')]:
        directory=ROOT/relative
        files.extend((f,Path(label)/f.relative_to(directory)) for f in directory.rglob('*') if f.is_file())
    for directory in sorted((ROOT/'gates/mcp').glob('p3-canopy-distance-*')):
        files.extend((f,Path('native')/directory.name/f.relative_to(directory)) for f in directory.rglob('*') if f.is_file())
    sources=set(read(ROOT/'gates/mcp/p3-canopy-distance-audit-finish-1/result.json')['sources'])
    sources.update(['scripts/game/audit_canopy_composition.py','scripts/game/archive_canopy_distance.py','scripts/game/game_tunables.json'])
    files.extend((ROOT/p,Path('source')/p) for p in sources)
    rows=[]
    for source,relative in sorted(files,key=lambda pair:pair[1].as_posix()):
        target=DEST/relative;assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target);assert sha(target)==sha(source)
        rows.append({'path':relative.as_posix(),'source':source.relative_to(ROOT).as_posix(),'bytes':target.stat().st_size,'sha256':sha(target)})
    saved=read(ROOT/'gates/mcp/p3-canopy-distance-save-1/result.json')
    fresh=read(ROOT/'gates/mcp/p3-canopy-distance-audit-1/result.json')
    assert saved['result']=='SAVE_VERIFIED' and fresh['result']=='AUDIT_VERIFIED' and saved['content_after']==fresh['content_after']
    changed=[f for f,h in saved['content_before'].items() if saved['content_after'].get(f)!=h]
    assert changed==['SeaplaneVR\\Maps\\L_IslandJourney_V1.umap']
    report={'schema':'canopy-distance-archive-v1','result':'EXACT_ARCHIVE_VERIFIED','payloads':rows,'count':len(rows),
            'bytes':sum(r['bytes'] for r in rows),'changed_content':changed,'map_sha256':saved['content_after'][changed[0]],
            'content_count':len(fresh['content_after']),'active_distances_cm':[0,220000],
            'decision':'Scoped culling fix saved and fresh verified. Full canopy/AAA/stereo/runtime/performance acceptance remains open.'}
    (DEST/'.gitattributes').write_bytes(b'**/* -text whitespace=cr-at-eol\n')
    (DEST/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='payloads'},indent=2))


if __name__=='__main__':main()
