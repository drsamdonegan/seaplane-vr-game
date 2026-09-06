from pathlib import Path
import hashlib, json, shutil, re, os
ROOT=Path(__file__).absolute().parents[2]
SCOPE=ROOT/'gates/p3-mooring-bridge'
AUDIT=ROOT/'docs/audits/2026-09-07-mooring-bridge'
BASELINE='docs/audits/2026-09-07-keel-pressure/baseline.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_bytes((json.dumps(v,indent=2)+'\n').encode())
broad=read(ROOT/'gates/editor_tests/editor.json')
assert broad['result']=='PASS' and broad['inputs_unchanged'] and broad['process']['exit_code']==0
proof='ba7551091437adacb5372b470cf792f8f3d25b948103fb495e757ad2e3e1ebfa'
assert sha(ROOT/'gates/test_build_provenance.json')==proof
report=read(ROOT/'unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json')
assert report['succeeded']==27 and not report['succeededWithWarnings'] and not report['failed']
adapter_test=next(t for t in report['tests'] if t['fullTestPath']=='SeaplaneVR.Physics.AdapterExecution')
adapter_message=next(e['event']['message'] for e in adapter_test['entries'] if 'SEAPLANE_ADAPTER_EVIDENCE path=' in e['event']['message'])
adapter_path=Path(os.path.abspath(re.search(r'path=(.+) status=',adapter_message).group(1)))
assert adapter_path.parent==ROOT/'unreal/SeaplaneVR/Saved/Automation'
assert re.fullmatch(r'ChaosAdapterSpike-[0-9A-Fa-f]{32}\.json',adapter_path.name)
adapter=read(adapter_path)
assert adapter['status']=='PASS' and adapter['semantic_transitions_completed']==100
assert adapter['semantic_transitions_cancelled']==adapter['semantic_transitions_producer_fault']==adapter['semantic_transitions_retired']==1
content=ROOT/'unreal/SeaplaneVR/Content'
actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
assert actual==read(ROOT/BASELINE)['content_after']
unrelated=read(SCOPE/'unrelated-before.json');assert all(sha(ROOT/p)==h for p,h in unrelated.items())
AUDIT.mkdir(exist_ok=False);(AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\nraw/** -whitespace\n')
paths={p for p in SCOPE.rglob('*') if p.is_file() and p.suffix in ('.py','.ps1','.json','.h','.cpp','.log') and '__pycache__' not in p.parts}
paths.add(adapter_path)
for p in ('gates/editor_tests/editor.json','gates/test_build_provenance.json','scripts/game/logs/editor_tests/editor.stdout.log','scripts/game/logs/editor_tests/editor.stderr.log','unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json'):paths.add(ROOT/p)
active=['unreal/SeaplaneVR/Source/'+p for p in ('SeaplaneVR/Public/Flight/SeaplanePhysicsCommandBridge.h','SeaplaneVR/Public/Flight/SeaplaneChaosAdapter.h','SeaplaneVR/Private/Flight/SeaplaneChaosAdapter.cpp','SeaplaneVRTests/Private/Physics/SeaplaneCommandBridgeTest.cpp','SeaplaneVRTests/Private/Physics/SeaplaneChaosAdapterSpikeTest.cpp')]
paths.update(ROOT/p for p in active)
rows=[]
for p in sorted(paths):
 relative=p.relative_to(ROOT);dest=AUDIT/'raw'/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
 assert sha(p)==sha(dest);rows.append(dict(path=dest.relative_to(AUDIT).as_posix(),source=relative.as_posix(),sha256=sha(p),bytes=p.stat().st_size))
write(AUDIT/'payloads.json',dict(schema='retained-mooring-bridge-v1',payloads=rows,active_sources={p:sha(ROOT/p) for p in active},content_baseline=BASELINE,whole_game_acceptance=False))
write(AUDIT/'verification.json',dict(result='PASS',payloads=len(rows),bytes=sum(r['bytes'] for r in rows),active_sources=len(active),content_packages=len(actual),unrelated_preserved=len(unrelated),git_index_verified=False))
write(AUDIT/'summary.json',dict(build_proof_sha256=proof,broad_pid=broad['process']['id'],broad_tests=27,broad_test_warnings=0,broad_test_errors=0,adapter_evidence=adapter_path.relative_to(ROOT).as_posix(),token_completions=100,observed_events=103,scene_application=False,production_integration=False))
print(json.dumps(read(AUDIT/'verification.json'),indent=2));print(json.dumps(read(AUDIT/'summary.json'),indent=2))
