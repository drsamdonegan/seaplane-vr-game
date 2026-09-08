"""Archive the saved beach material and its source/native evidence after shutdown."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-beach-detail'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=read(ROOT/'scripts/game/beach_detail.json');assert p['stage']=='SAVED'
    final=read(ROOT/'gates/mcp/beach-detail-fresh-close-1/result.json')
    saved=read(ROOT/p['saved_receipt']);fresh=read(ROOT/p['fresh_receipt'])
    assert final['result']=='BEACH_DETAIL_CLOSE_PASS' and fresh['result']=='BEACH_DETAIL_FRESH_PASS'
    assert saved['packages']==fresh['packages']==final['packages'] and not final['dirty_after']
    for i in [1,2,3]:assert 'LogExit: Exiting.' in (ROOT/f'gates/beach-detail/editor-{i}/editor.log').read_text(encoding='utf-8-sig')
    content=ROOT/'unreal/SeaplaneVR/Content'
    actual={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']}
    assert actual==final['packages'] and len(actual)==1295
    base=read(ROOT/p['baseline_receipt'])['packages']
    changed=[k for k,v in base.items() if actual[k]!=v];assert changed==['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    added=sorted(set(actual)-set(base));assert len(added)==5 and all(k.startswith('SeaplaneVR/Environment/BeachDetail_V1/') for k in added)
    protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
    assert all(sha(ROOT/k)==v for k,v in protected.items())
    provenance=read(ROOT/'artifacts/environment/beach-detail-source/provenance.json')
    assert all(sha(ROOT/'artifacts/environment/beach-detail-source'/k)==v['sha256'] for k,v in provenance['files'].items())
    assert all(sha(ROOT/p['source_directory']/k)==v for k,v in read(ROOT/p['source_directory']/'manifest.json')['files'].items())
    files=[]
    for folder in ['gates/beach-detail','artifacts/environment/beach-detail-source',p['source_directory']]:files+=list((ROOT/folder).rglob('*'))
    for folder in (ROOT/'gates/mcp').glob('beach-detail-*'):files+=list(folder.rglob('*'))
    cost=read(ROOT/p['cost_receipt']);assert cost['result']=='BEACH_DETAIL_COST_PASS' and not cost['restore_errors']
    files+=[ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/v['file'] for v in cost['stages']]
    files+=list((ROOT/'scripts/game').glob('*beach_detail*'))
    files+=[ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',ROOT/p['baseline_receipt'],ROOT/p['baseline_world'],ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json']
    files=sorted({f for f in files if f.is_file()});items={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
    zip_path=OUT/'evidence.zip';assert not zip_path.exists()
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in files:z.write(f,f.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(zip_path) as z:
        for name,row in items.items():
            with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
            assert z.getinfo(name).file_size==row['bytes']
    for source,name in [('before/shore-close.png','before-shore.png'),('fresh/shore-close.png','saved-shore.png'),('fresh/beach.png','saved-beach.png')]:shutil.copyfile(ROOT/'gates/beach-detail'/source,OUT/name)
    result=dict(result='SAVED_BEACH_DETAIL_FRESH_VERIFIED',actors=344,packages=1295,source_cycles=1,native_visual_cycles=1,map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed_previous=changed,added_native=added,files=items,payloads=len(items),bytes=sum(v['bytes'] for v in items.values()),evidence_zip_sha256=sha(zip_path),unrelated_preserved=protected)
    (OUT/'index.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['files','unrelated_preserved']},indent=2))

if __name__=='__main__':main()
