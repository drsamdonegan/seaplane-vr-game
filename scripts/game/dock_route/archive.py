"""Retain exact dock-route evidence; archive integrity never grants product acceptance."""
from pathlib import Path
import hashlib,json,os,subprocess,zipfile

ROOT=Path(os.path.abspath(Path(__file__).parent/'../../..'))
SCOPE=ROOT/'gates/p3-dock-route'
AUDIT=ROOT/'docs/audits/2026-09-07-dock-route'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
    assert not (AUDIT/'payloads.json').exists(),'Retain prior archive'
    assert read(SCOPE/'focused-3/verification.json')['result']=='PASS'
    broad=read(ROOT/'gates/editor_tests/editor.json')
    assert broad['result']=='PASS' and broad['inputs_unchanged'] and broad['process']['exit_code']==0 and len(broad['tests'])==27
    for i in (1,2,3):assert read(SCOPE/f'editor-{i}/close.json')['closed']
    applied=ROOT/'gates/mcp/p3-dock-route-apply-1';fresh=ROOT/'gates/mcp/p3-dock-route-audit-1'
    assert read(applied/'result.json')['result']=='SAVED_VERIFIED' and read(fresh/'result.json')['result']=='VERIFIED'
    live=read(ROOT/'gates/mcp/p3-dock-route-live-1/result.json')
    assert live['result']=='VERIFIED' and len(live['native_queries'])==4 and not live['pose_writes']
    content=ROOT/'unreal/SeaplaneVR/Content'
    current={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.umap','.uasset','.uexp','.ubulk')}
    assert current==read(fresh/'baseline.json')['content_after']
    old=read(ROOT/'docs/audits/2026-09-07-aircraft-collision/baseline.json')['content_after']
    changed=sorted(k for k in current.keys()|old.keys() if current.get(k)!=old.get(k))
    assert changed==read(applied/'result.json')['changed'] and len(changed)==3 and len(current)==1081
    unrelated=read(SCOPE/'unrelated-before.json');assert all(sha(ROOT/k)==v for k,v in unrelated.items())
    roots=[SCOPE,*(ROOT/'gates/mcp').glob('p3-dock-route-*'),ROOT/'gates/editor_tests',
        ROOT/'unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor',ROOT/'scripts/game/logs/editor_tests']
    paths={p for folder in roots for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    active={}
    for folder in ('unreal/SeaplaneVR/Source','unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source','scripts/game/dock_route'):
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                active[p.relative_to(ROOT).as_posix()]=sha(p);paths.add(p)
    helpers=('unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py','scripts/game/audit_gangway_pose_fixture.py',
        'scripts/game/make_navigation_scene.py','scripts/game/assign_production_cockpit.py','scripts/game/navigation_scene_contract.py',
        'scripts/game/audit_navigation_scene.py','scripts/game/probe_journey_spawn.py')
    for name in helpers:active[name]=sha(ROOT/name);paths.add(ROOT/name)
    for name in ('gates/test_build_provenance.json','scripts/game/required_tests.json','scripts/game/run_editor_tests.ps1',
        'scripts/game/test_evidence_common.ps1','scripts/game/test_coverage.py','unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1',
        'unreal/SeaplaneVR/BuildScripts/Start-UnrealMcp.ps1','unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'):
        paths.add(ROOT/name)
    AUDIT.mkdir(parents=True,exist_ok=True)
    payloads=[]
    # Fixed ZIP member date/order; preserve member bytes, including all original failures.
    with zipfile.ZipFile(AUDIT/'raw.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for p in sorted(paths):
            name=Path(os.path.abspath(p)).relative_to(ROOT).as_posix();data=p.read_bytes()
            info=zipfile.ZipInfo(name);info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
            payloads.append(dict(path=name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)))
    with zipfile.ZipFile(AUDIT/'raw.zip') as archive:
        assert archive.testzip() is None
        for row in payloads:assert hashlib.sha256(archive.read(row['path'])).hexdigest()==row['sha256']
    write(AUDIT/'baseline.json',{'content_after':current})
    for path in read(ROOT/'scripts/game/dock_route/profile.json')['maps']:
        name=path.rsplit('/',1)[-1];value=read(fresh/(name+'.after.json'));value.pop('dock_access')
        write(AUDIT/(name+'.world.json'),value)
    write(AUDIT/'payloads.json',dict(schema='dock-route-retained-v1',archive='raw.zip',archive_sha256=sha(AUDIT/'raw.zip'),
        payloads=payloads,active_sources=active,entry_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        limits='Compiled DLLs and objects are rebuildable and omitted; native source, build product hashes, all three map backups and native reports are retained. Synthetic query heads are not HMD evidence.',acceptance_eligible=False))
    result=dict(result='PASS',scope='evidence integrity only',payloads=len(payloads),uncompressed_bytes=sum(x['bytes'] for x in payloads),
        archive_bytes=(AUDIT/'raw.zip').stat().st_size,active_sources=len(active),changed_content=changed,content_packages=1081,
        unrelated_preserved=len(unrelated),git_index_verified=False,acceptance_eligible=False)
    write(AUDIT/'verification.json',result);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
