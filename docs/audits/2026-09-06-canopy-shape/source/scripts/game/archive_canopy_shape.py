"""Retain the read-only Blender shape audit and restored native LOD diagnostic."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/audits/2026-09-06-canopy-shape'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not DEST.exists(),'Retain earlier archive'
    control=ROOT/'gates/p3-canopy-shape';files=[(p,Path('control')/p.relative_to(control)) for p in control.rglob('*') if p.is_file()]
    for d in sorted((ROOT/'gates/mcp').glob('p3-canopy-lod-*')):
        files.extend((p,Path('native')/d.name/p.relative_to(d)) for p in d.rglob('*') if p.is_file())
    finish=read(ROOT/'gates/mcp/p3-canopy-lod-finish-1/result.json')
    assert finish['result']=='FINISH_VERIFIED' and finish['cvar_after']==-1 and not finish['game_view_after'] and finish['all_content_unchanged']
    sources=set(finish['sources'])|{'scripts/game/archive_canopy_shape.py'}
    files.extend((ROOT/p,Path('source')/p) for p in sources)
    rows=[]
    for source,relative in sorted(files,key=lambda x:x[1].as_posix()):
        target=DEST/relative;assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target);assert sha(source)==sha(target)
        rows.append({'path':relative.as_posix(),'source':source.relative_to(ROOT).as_posix(),'bytes':target.stat().st_size,'sha256':sha(target)})
    report={'schema':'canopy-shape-archive-v1','result':'EXACT_ARCHIVE_VERIFIED','payloads':rows,'count':len(rows),'bytes':sum(r['bytes'] for r in rows),'saved_content_changed':False,'map_sha256':'f6daa6761ddc67e897869f8a08a45298db6a9fcddcd6839409c822c00218841e','content_count':1058,'visual_controls':1,'next':'Source normals/leaf-lobe detail derivative; retain palette, distances and route/ground contracts. No forced LOD policy accepted.'}
    (DEST/'.gitattributes').write_bytes(b'**/* -text whitespace=cr-at-eol\n');(DEST/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='payloads'}))
if __name__=='__main__':main()
