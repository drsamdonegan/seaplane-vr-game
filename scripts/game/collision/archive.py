"""Freeze the compound-body checkpoint; integrity is separate from product acceptance."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess
ROOT=Path(os.path.abspath(Path(__file__).parent/'../../..'))
SCOPE=ROOT/'gates/p3-aircraft-collision'
AUDIT=ROOT/'docs/audits/2026-09-07-aircraft-collision'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
    assert not (AUDIT/'payloads.json').exists()
    assert read(SCOPE/'focused-1/verification.json')['result']=='PASS'
    for cycle in (1,2):
        r=read(SCOPE/f'broad-{cycle}-evidence.json')
        assert r['result']=='PASS' and r['inputs_unchanged'] and r['process']['exit_code']==0 and len(r['tests'])==27
    r=read(ROOT/'gates/mcp/p3-aircraft-collision-berth-1/result.json')
    assert r['result']=='OBSERVED' and not r['native_hit_notifications'] and r['saved_content_unchanged'] and r['notification_flag_restored'] and r['step_collision_restored']
    assert read(ROOT/'gates/mcp/p3-aircraft-collision-audit-1/result.json')['result']=='VERIFIED'
    for i in (1,2,3):assert read(SCOPE/f'editor-{i}/closed.json')['exit']=='normal editor close'
    assert read(SCOPE/'blender-closed.json')['source_preserved']
    content=ROOT/'unreal/SeaplaneVR/Content'
    current={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
    assert current==read(AUDIT/'baseline.json')['content_after'] and len(current)==1081
    before=read(ROOT/'docs/audits/2026-09-07-keel-pressure/baseline.json')['content_after']
    changed={p for p in current.keys()|before.keys() if current.get(p)!=before.get(p)}
    assert changed=={'SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset'}
    unrelated=read(SCOPE/'unrelated-before.json');assert all(sha(ROOT/p)==h for p,h in unrelated.items())
    paths={p for p in SCOPE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not any(x.startswith('prior-') for x in p.relative_to(SCOPE).parts)}
    for folder in (ROOT/'gates/mcp').glob('p3-aircraft-collision-*'):
        paths.update(p for p in folder.rglob('*') if p.is_file())
    active={}
    for folder in ('unreal/SeaplaneVR/Source','unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source','scripts/game/collision'):
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:active[p.relative_to(ROOT).as_posix()]=sha(p);paths.add(p)
    for name in ('scripts/game/probe_berth_clearance.py','scripts/game/probe_settled_berth.py','scripts/game/analyze_berth_clearance.py',
        'scripts/game/mass_properties/unreal_mass.py','scripts/game/audit_gangway_pose_fixture.py','scripts/game/import_journey_traversal.py',
        'scripts/game/journey_boarding_profile.py','scripts/game/import_s21.py','unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'):
        active[name]=sha(ROOT/name);paths.add(ROOT/name)
    for name in ('gates/test_build_provenance.json','scripts/game/aircraft_profiles/s21_boarding_traversal_v1.json',
        'scripts/mcp/blender_client.py','scripts/mcp/Start-BlenderMcp.ps1','unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1',
        'unreal/SeaplaneVR/BuildScripts/Start-UnrealMcp.ps1','unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1',
        'artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json',
        'gates/mcp/p3-berth-clearance-contact-2/result.json','gates/mcp/p3-berth-clearance-step-null-3/result.json'):
        paths.add(ROOT/name)
    (AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\nraw/** -whitespace\n')
    payloads=[]
    for source in sorted(paths):
        relative=Path(os.path.abspath(source)).relative_to(ROOT);target=AUDIT/'raw'/relative
        assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        assert sha(source)==sha(target)
        payloads.append(dict(path=target.relative_to(AUDIT).as_posix(),source=relative.as_posix(),sha256=sha(target),bytes=target.stat().st_size))
    shutil.copyfile(SCOPE/'comparison.png',AUDIT/'comparison.png')
    write(AUDIT/'payloads.json',dict(schema='aircraft-collision-retained-v1',payloads=payloads,active_sources=active,
        entry_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        omitted='Rebuildable DLL/object files; commands, native source and binary hashes retained. Blender source and existing26convex asset remain in their existing LFS paths. Earlier broad evidence already archived in the berth-clearance checkpoint.',acceptance_eligible=False))
    v=dict(result='PASS',scope='evidence integrity only',payloads=len(payloads),bytes=sum(p['bytes'] for p in payloads),
        active_sources=len(active),content_packages=1081,changed_content=sorted(changed),unrelated_preserved=len(unrelated),git_index_verified=False,acceptance_eligible=False)
    write(AUDIT/'verification.json',v);print(json.dumps(v,indent=2))
if __name__=='__main__':main()
