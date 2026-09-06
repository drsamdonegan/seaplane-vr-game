"""Retain exact normal-authoring, FBX and native receipts after owned engines exit."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/audits/2026-09-06-canopy-normals'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    assert not DEST.exists(),'Retain earlier archive'
    files={}
    def tree(folder,target):
        for p in folder.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:files[(target/p.relative_to(folder)).as_posix()]=p
    tree(ROOT/'gates/p3-canopy-normals',Path('control'))
    tree(ROOT/'artifacts/environment/canopy-normals-v1/cycle-2',Path('candidate'))
    for d in (ROOT/'gates/mcp').glob('p3-canopy-normals-*'):tree(d,Path('native')/d.name)
    for d in (ROOT/'unreal/SeaplaneVR/Saved/FoliagePilot').glob('p3-canopy-normals-*'):tree(d,Path('native-binary')/d.name)
    fresh=read(ROOT/'gates/mcp/p3-canopy-normals-scene-audit-1/result.json')
    saved=read(ROOT/'gates/mcp/p3-canopy-normals-save-1/result.json')
    first=read(ROOT/'gates/mcp/p3-canopy-normals-import-1/result.json')
    audit=read(ROOT/'gates/mcp/p3-canopy-normals-audit-1/result.json')
    assert fresh['result']=='AUDIT_VERIFIED' and saved['result']=='SAVE_VERIFIED' and fresh['pid']!=saved['pid']
    assert fresh['content_after']==saved['content_after'] and len(fresh['content_after'])==1079
    sources=set(audit['sources'])|set(fresh['sources'])|{
      'scripts/game/author_canopy_normals.py','scripts/game/export_canopy_normals.py','scripts/game/canopy_fbx.py',
      'scripts/game/verify_canopy_normals.py','scripts/game/archive_canopy_normals.py','scripts/game/canopy_normals.json','scripts/game/game_tunables.json'}
    for f in sources:
        # The compiled DLL is a build product; retain its verified digest in the native
        # receipt and the tested source, not a second deployed binary in documentation.
        if not f.endswith('.dll'):files[(Path('source')/f).as_posix()]=ROOT/f
    payloads=[]
    for relative,source in sorted(files.items()):
        target=DEST/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
        assert sha(target)==sha(source)
        payloads.append({'path':relative,'source':source.relative_to(ROOT).as_posix(),'sha256':sha(target),'bytes':target.stat().st_size})
    changed={f:h for f,h in fresh['content_after'].items() if first['content_before'].get(f)!=h}
    assert len(changed)==22 and all(f=='SeaplaneVR/Maps/L_IslandJourney_V1.umap' or f.startswith('SeaplaneVR/Island/CanopyNormals_V1/') for f in changed)
    for f,h in fresh['content_after'].items():assert sha(ROOT/'unreal/SeaplaneVR/Content'/f)==h
    result={'schema':'canopy-normals-archive-v1','result':'EXACT_ARCHIVE_VERIFIED','count':len(payloads),'bytes':sum(r['bytes'] for r in payloads),
      'payloads':payloads,'saved_files':changed,'content_count':1079,'visual_controls':1,'author_attempts':2,'export_attempts':1,
      'decision':'Scoped closed-lobe shading improvement saved/fresh verified; coarse cards/silhouettes/ground and AAA/device/journey acceptance remain open.'}
    (DEST/'.gitattributes').write_bytes(b'**/* -text whitespace=cr-at-eol\n')
    (DEST/'manifest.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('result','count','bytes','content_count')}))
if __name__=='__main__':main()
