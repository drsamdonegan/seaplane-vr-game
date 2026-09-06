"""Retain the completed measured station correction before the next pressure-model change."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).absolute().parents[3];SCOPE=ROOT/'gates/p3-panel-datum';AUDIT=ROOT/'docs/audits/2026-09-07-panel-datum'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_bytes((json.dumps(d,indent=2)+'\n').encode('utf-8'))
def main():
 AUDIT.mkdir(exist_ok=False);(AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\nraw/** -whitespace\n')
 paths=set();suffixes={'.json','.py','.ps1','.cpp','.h','.cmd','.log','.csv','.png','.uasset'}
 for directory in [SCOPE,*sorted((ROOT/'gates/mcp').glob('p3-panel-datum-*'))]:
  paths.update(p for p in directory.rglob('*') if p.is_file() and p.suffix in suffixes and '__pycache__' not in p.parts)
 for p in ('gates/editor_tests/editor.json','gates/test_build_provenance.json','scripts/game/logs/editor_tests/editor.stdout.log','scripts/game/logs/editor_tests/editor.stderr.log','unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json'):paths.add(ROOT/p)
 active=['scripts/game/audit_gangway_pose_fixture.py','scripts/game/mass_properties/unreal_mass.py','unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py','unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneBuoyancyGeometryTest.h','docs/vr/hydrodynamics-v4.json']
 active += ['scripts/game/hydrostatics/'+name for name in ('panel_datum_profile.py','unreal_panel_datum.py','planing_probe.cpp','build_planing_probe.py','planing_balance.py','survey_panel_normals.py','plot_panel_datum.py','archive_panel_datum.py')]
 paths.update(ROOT/p for p in active)
 for p in read(SCOPE/'planing-probe-1/receipt.json')['inputs']:paths.add(ROOT/p)
 rows=[]
 for p in sorted(paths):
  rel=p.relative_to(ROOT);dest=AUDIT/'raw'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
  assert sha(p)==sha(dest);rows.append(dict(path=dest.relative_to(AUDIT).as_posix(),source=rel.as_posix(),sha256=sha(p),bytes=p.stat().st_size))
 content=ROOT/'unreal/SeaplaneVR/Content';actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in {'.uasset','.umap','.uexp','.ubulk'}}
 assert actual==read(ROOT/'gates/mcp/p3-panel-datum-audit-1/content-after.json')
 write(AUDIT/'baseline.json',dict(schema='panel-datum-content-v4',content_after=actual,world_baselines='2026-09-07-tachometer unchanged',whole_game_acceptance=False))
 write(AUDIT/'payloads.json',dict(schema='retained-panel-datum-evidence-v1',payloads=rows,active_sources={p:sha(ROOT/p) for p in active},omitted='Rebuildable object/linker/DLL outputs and duplicated report web UI; compiler commands, source and binary hashes retained.',whole_game_acceptance=False))
 unrelated=read(SCOPE/'unrelated-before.json');assert all(sha(ROOT/p)==h for p,h in unrelated.items())
 write(AUDIT/'verification.json',dict(result='PASS',payloads=len(rows),bytes=sum(r['bytes'] for r in rows),active_sources=len(active),content_packages=len(actual),unrelated_preserved=len(unrelated),git_index_verified=False))
 print(json.dumps(read(AUDIT/'verification.json'),indent=2))
if __name__=='__main__':main()
