"""Retain this completed buoyancy change and verify every archived byte and active input."""
from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path(__file__).absolute().parents[3]
AUDIT=ROOT/'docs/audits/2026-09-07-hull-hydrostatics'
SCOPE=ROOT/'gates/p3-hull-hydrostatics'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_bytes((json.dumps(d,indent=2)+'\n').encode('utf-8'))
def main():
 AUDIT.mkdir(exist_ok=False)
 (AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\n')
 rows=[]
 def retain(p):
  rel=p.relative_to(ROOT);dest=AUDIT/'raw'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(p,dest);assert sha(p)==sha(dest)
  rows.append(dict(path=dest.relative_to(AUDIT).as_posix(),source=rel.as_posix(),sha256=sha(p),bytes=p.stat().st_size))
 suffixes={'.json','.py','.ps1','.cpp','.h','.cmd','.log','.csv','.png','.blend','.toml'}
 for p in sorted(SCOPE.rglob('*')):
  if p.is_file() and p.suffix in suffixes and '__pycache__' not in p.parts:retain(p)
 for directory in sorted((ROOT/'gates/mcp').glob('p3-buoyancy-*')):
  for p in sorted(directory.rglob('*')):
   if p.is_file() and p.suffix in suffixes|{'.uasset'}:retain(p)
 for path in ('gates/editor_tests/editor.json','gates/test_build_provenance.json','scripts/game/logs/editor_tests/editor.stdout.log','scripts/game/logs/editor_tests/editor.stderr.log','unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json'):
  retain(ROOT/path)
 sources=[
  'scripts/game/audit_gangway_pose_fixture.py','scripts/game/mass_properties/unreal_mass.py',
  'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py','docs/vr/hydrodynamics-v3.json',
  'artifacts/aircraft/hydrostatics-v1/geometry.json','artifacts/aircraft/hydrostatics-v1/result.json',
  'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneBuoyancyGeometry.cpp',
  'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp',
  'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightModelComponent.cpp',
  'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightSnapshots.cpp',
  'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneFlightKernel.h',
  'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h',
  'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneBuoyancyGeometryTest.h',
  'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneFlightRuntimeTest.cpp']
 sources += [p.relative_to(ROOT).as_posix() for p in sorted(Path(__file__).parent.iterdir()) if p.suffix in {'.py','.cpp','.json'}]
 for rel in dict.fromkeys(sources):retain(ROOT/rel)
 # The powered static probe preceded the runtime edit. Recover its exact committed
 # compiler inputs instead of silently binding it to the changed implementation.
 old_receipt=read(SCOPE/'powered-probe-1/receipt.json')
 for rel,expected in old_receipt['inputs'].items():
  if not rel.startswith('unreal/SeaplaneVR/Source/'):continue
  content=subprocess.check_output(['git','show','2bcf6512:'+rel],cwd=ROOT)
  assert hashlib.sha256(content).hexdigest()==expected
  dest=AUDIT/'raw/executed-powered-source'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)
  rows.append(dict(path=dest.relative_to(AUDIT).as_posix(),source='git:2bcf6512:'+rel,sha256=expected,bytes=len(content)))
 after=read(ROOT/'gates/mcp/p3-buoyancy-audit-1/content-after.json')
 content_root=ROOT/'unreal/SeaplaneVR/Content'
 actual={p.relative_to(content_root).as_posix():sha(p) for p in content_root.rglob('*') if p.is_file() and p.suffix in {'.uasset','.umap','.uexp','.ubulk'}}
 assert actual==after
 write(AUDIT/'baseline.json',dict(schema='hull-buoyancy-content-v3',content_after=after,world_baselines='2026-09-07-tachometer unchanged',whole_game_acceptance=False))
 active={rel:sha(ROOT/rel) for rel in dict.fromkeys(sources)}
 write(AUDIT/'payloads.json',dict(schema='retained-buoyancy-evidence-v1',payloads=rows,active_sources=active,omitted='Rebuildable object/linker/DLL outputs and duplicated report web UI; hashes and source/compile recipes retained.',whole_game_acceptance=False))
 unrelated=read(SCOPE/'unrelated-before.json');assert all(sha(ROOT/p)==h for p,h in unrelated.items())
 write(AUDIT/'verification.json',dict(result='PASS',payloads=len(rows),bytes=sum(r['bytes'] for r in rows),active_sources=len(active),content_packages=len(actual),unrelated_preserved=len(unrelated),git_index_verified=False))
 print(json.dumps(read(AUDIT/'verification.json'),indent=2))
if __name__=='__main__':main()
