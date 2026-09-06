"""Retain exact palette MCP evidence and source versions after owned editors exit."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/audits/2026-09-06-canopy-palette'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not DEST.exists(),'Retain earlier archive'
    files=[];control=ROOT/'gates/p3-canopy-palette'
    files.extend((p,Path('control')/p.relative_to(control)) for p in control.rglob('*') if p.is_file())
    for d in sorted((ROOT/'gates/mcp').glob('p3-canopy-palette-*')):
        files.extend((p,Path('native')/d.name/p.relative_to(d)) for p in d.rglob('*') if p.is_file())
    fresh=read(ROOT/'gates/mcp/p3-canopy-palette-audit-1/result.json')
    sources=set(fresh['sources'])|{'scripts/game/archive_canopy_palette.py','scripts/game/game_tunables.json'}
    files.extend((ROOT/p,Path('source')/p) for p in sources)
    rows=[]
    for source,relative in sorted(files,key=lambda x:x[1].as_posix()):
        target=DEST/relative;assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target);assert sha(target)==sha(source)
        rows.append({'path':relative.as_posix(),'source':source.relative_to(ROOT).as_posix(),'bytes':target.stat().st_size,'sha256':sha(target)})
    saved=read(ROOT/'gates/mcp/p3-canopy-palette-save-1/result.json')
    original=read(ROOT/'gates/mcp/p3-canopy-palette-begin-2/result.json')
    assert fresh['result']=='AUDIT_VERIFIED' and saved['result']=='SAVE_VERIFIED' and fresh['pid']!=saved['pid']
    assert fresh['content_after']==saved['content_after']
    changed={str(Path('unreal/SeaplaneVR/Content')/f).replace('\\','/'):h for f,h in saved['content_after'].items() if original['content_before'].get(f)!=h}
    assert len(changed)==3
    manifest={'schema':'canopy-palette-archive-v1','result':'EXACT_ARCHIVE_VERIFIED','payloads':rows,'count':len(rows),'bytes':sum(r['bytes'] for r in rows),
              'saved_files':changed,'content_count':len(fresh['content_after']),'visual_controls':1,'asset_creation_attempts':2,
              'decision':'Scoped warmer olive/deep leaf-role variation saved/fresh verified. Coarse tree geometry and whole-game acceptance remain open.'}
    (DEST/'.gitattributes').write_bytes(b'**/* -text whitespace=cr-at-eol\n')
    (DEST/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k!='payloads'},indent=2))
if __name__=='__main__':main()
