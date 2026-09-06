from pathlib import Path
import hashlib, json, shutil, subprocess

ROOT=Path.cwd()
AUDIT=ROOT/'docs/audits/2026-09-07-mooring-component'
BASELINE='docs/audits/2026-09-07-keel-pressure/baseline.json'
SCOPE=ROOT/'gates/p3-mooring-component'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v): Path(p).write_bytes((json.dumps(v,indent=2)+'\n').encode())

broad=read(ROOT/'gates/editor_tests/editor.json')
assert broad['result']=='PASS' and broad['inputs_unchanged'] and broad['process']['exit_code']==0
index=read(ROOT/'unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json')
assert index['succeeded']==27 and index['succeededWithWarnings']==index['failed']==0
proof=sha(ROOT/'gates/test_build_provenance.json')
assert proof=='a3e6c283733959c5377894456514d89da9dc3d165ae62440302cb9dfbdf3f0d0'
candidate=read(SCOPE/'candidate-3.json')
restored={}
for row in candidate['candidate_files']:
    assert sha(ROOT/row['retained'])==row['sha256']
    path=ROOT/row['source']
    prior=subprocess.run(['git','cat-file','-e','HEAD:'+row['source']],capture_output=True)
    if prior.returncode==0:
        assert path.read_bytes()==subprocess.check_output(['git','show','HEAD:'+row['source']])
        restored[row['source']]=sha(path)
    else: assert not path.exists()
content=ROOT/'unreal/SeaplaneVR/Content'
actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
assert actual==read(ROOT/BASELINE)['content_after']
assert all(sha(ROOT/p)==h for p,h in read(SCOPE/'unrelated-before.json').items())
probe=read(ROOT/'gates/mcp/p3-settled-berth-probe-1/result.json')
assert probe['result']=='OBSERVED' and probe['saved_content_unchanged'] and len(probe['samples'])==200
saved=read(ROOT/'gates/mcp/p3-settled-berth-saved-audit-1/result.json')
assert saved['result']=='VERIFIED' and saved['content_count']==1081 and all(saved['worlds'].values())
close=read(ROOT/'gates/p3-settled-berth/editor-close-1.json')
assert close['clean'] and close['exited'] and close['pid']==probe['pid']
attempts=[]
for n in (1,2,3):
    report=read(SCOPE/f'focused-{n}/index.json')
    assert report['failed']==1 and report['succeeded']==0
    test=report['tests'][0]
    attempts.append(dict(attempt=n,native_exit=255,state=test['state'],seconds=test['duration'],warnings=test['warnings'],errors=test['errors']))

AUDIT.mkdir(exist_ok=False)
(AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\nraw/** -whitespace\n')
paths=set()
for folder in (SCOPE,ROOT/'gates/p3-settled-berth',*(ROOT/'gates/mcp'/name for name in (
    'p3-settled-berth-inspect-1','p3-settled-berth-balance-before-1','p3-settled-berth-probe-1',
    'p3-settled-berth-saved-audit-1','p3-settled-berth-final-clean-1'))):
    paths.update(p for p in folder.rglob('*') if p.is_file() and p.suffix in ('.h','.cpp','.py','.ps1','.json','.log') and '__pycache__' not in p.parts)
active=['scripts/game/probe_settled_berth.py','unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',*restored]
paths.update(ROOT/p for p in active)
paths.update(ROOT/p for p in ('gates/editor_tests/editor.json','gates/test_build_provenance.json',
    'scripts/game/logs/editor_tests/editor.stdout.log','scripts/game/logs/editor_tests/editor.stderr.log',
    'unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json'))
rows=[]
for p in sorted(paths):
    rel=p.relative_to(ROOT); assert '..' not in rel.parts
    dst=AUDIT/'raw'/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dst)
    assert sha(p)==sha(dst)
    rows.append(dict(path=dst.relative_to(AUDIT).as_posix(),source=rel.as_posix(),sha256=sha(p),bytes=p.stat().st_size))
write(AUDIT/'payloads.json',dict(schema='parked-component-and-berth-observation-v1',payloads=rows,
    active_sources={p:sha(ROOT/p) for p in active},restored_native_sources=restored,content_baseline=BASELINE,whole_game_acceptance=False))
write(AUDIT/'verification.json',dict(result='PASS',payloads=len(rows),bytes=sum(r['bytes'] for r in rows),active_sources=len(active),
    content_packages=len(actual),unrelated_preserved=6,git_index_verified=False))
summary=dict(component_candidate='PARKED_3_OF_3',candidate_production_applied=False,attempts=attempts,
    restored_source_commit='e07d37b9',restored_build_proof_sha256=proof,restored_broad_pid=broad['process']['id'],restored_broad_tests=27,
    berth_probe_attempt=1,berth_probe_pid=probe['pid'],berth_probe_seconds=probe['observed_simulation_seconds'],berth_samples=len(probe['samples']),
    initial=probe['initial'],final=probe['final'],tail_observation=probe['tail_observation'],editor_close=close,
    saved_content_unchanged=True,whole_game_acceptance=False)
write(AUDIT/'summary.json',summary)
print(json.dumps(read(AUDIT/'verification.json'),indent=2))
