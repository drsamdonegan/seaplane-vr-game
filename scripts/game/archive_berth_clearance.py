"""Freeze the completed berth/contact diagnosis without accepting a runtime gate."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess

ROOT=Path(os.path.abspath(Path(__file__).parent/'../..'))
SCOPE=ROOT/'gates/p3-berth-clearance'
AUDIT=ROOT/'docs/audits/2026-09-07-berth-clearance'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,r):p.write_bytes((json.dumps(r,indent=2)+'\n').encode('utf-8'))

def main():
    assert not (AUDIT/'payloads.json').exists()
    assert read(SCOPE/'focused-1/verification.json')['result']=='PASS'
    broad=read(SCOPE/'broad-1-evidence.json')
    assert broad['result']=='PASS' and broad['inputs_unchanged'] and broad['process']['exit_code']==0
    for name in ('p3-berth-clearance-contact-2','p3-berth-clearance-step-null-3'):
        r=read(ROOT/'gates/mcp'/name/'result.json')
        assert r['result']=='OBSERVED' and r['saved_content_unchanged'] and r['notification_flag_restored']
        assert not r['contact_overflow'] and r.get('step_collision_restored',True)
    assert not read(SCOPE/'blender-survey-1/close.json')['alive']
    paths={p for p in SCOPE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    for folder in (ROOT/'gates/mcp').glob('p3-berth-clearance-*'):
        paths.update(p for p in folder.rglob('*') if p.is_file())
    active={}
    for folder in ('unreal/SeaplaneVR/Source','unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source'):
        for p in (ROOT/folder).rglob('*'):
            if p.is_file():active[p.relative_to(ROOT).as_posix()]=sha(p);paths.add(p)
    for relative in ('scripts/game/probe_berth_clearance.py','scripts/game/analyze_berth_clearance.py',
        'scripts/game/survey_berth_hull.py','scripts/game/archive_berth_clearance.py',
        'scripts/game/probe_settled_berth.py','scripts/game/audit_gangway_pose_fixture.py',
        'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'):
        active[relative]=sha(ROOT/relative);paths.add(ROOT/relative)
    for relative in ('scripts/game/mass_properties/profile.json',
        'artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json',
        'unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1','unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1',
        'unreal/SeaplaneVR/BuildScripts/Start-UnrealMcp.ps1','scripts/mcp/blender_client.py',
        'scripts/mcp/Start-BlenderMcp.ps1','gates/test_build_provenance.json'):
        paths.add(ROOT/relative)
    content=ROOT/'unreal/SeaplaneVR/Content'
    current={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*')
        if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
    baseline='docs/audits/2026-09-07-keel-pressure/baseline.json'
    assert current==read(ROOT/baseline)['content_after']
    unrelated=read(SCOPE/'unrelated-before.json')
    assert all(sha(ROOT/p)==h for p,h in unrelated.items())
    AUDIT.mkdir(exist_ok=True)
    (AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\nraw/** -whitespace\n')
    rows=[]
    for source in sorted(paths):
        relative=Path(os.path.abspath(source)).relative_to(ROOT)
        target=AUDIT/'raw'/relative;target.parent.mkdir(parents=True,exist_ok=True)
        assert not target.exists();shutil.copy2(source,target);assert sha(source)==sha(target)
        rows.append(dict(path=target.relative_to(AUDIT).as_posix(),source=relative.as_posix(),sha256=sha(target),bytes=target.stat().st_size))
    write(AUDIT/'baseline.json',dict(content_after=current,canonical_unchanged_baseline=baseline,whole_game_acceptance=False))
    write(AUDIT/'payloads.json',dict(schema='berth-clearance-retained-v1',payloads=rows,active_sources=active,
        entry_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        omitted='Rebuildable binaries/object files; build commands, source and exact binary hashes are retained. Saved Blender source remains in its existing LFS-backed artifact.',
        whole_game_acceptance=False))
    verification=dict(result='PASS',scope='retained evidence integrity only',payloads=len(rows),
        bytes=sum(r['bytes'] for r in rows),active_sources=len(active),content_packages=len(current),
        content_unchanged=True,unrelated_preserved=len(unrelated),git_index_verified=False,whole_game_acceptance=False)
    write(AUDIT/'verification.json',verification);print(json.dumps(verification,indent=2))

if __name__=='__main__':main()
