from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-rim-geology-v001')
for name in ['native-batch.py','capture.py']:
 s=(P/name).read_text().replace('aaa216','aaa217').replace('RIM_GEO1_','BOTH_SHORE1_')
 (H/name).write_text(s)
views=json.loads((P/'views.json').read_text())
views['small_shore_above']=dict(position_cm=[248140,327520,2300],target_cm=[249240,329320,-40])
views['small_jetty_side']=dict(position_cm=[246400,328200,230],target_cm=[249200,329600,0])
(H/'views.json').write_text(json.dumps(views,indent=2))
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();needle='def main(N,mode,run_id):\n';assert s.count(needle)==1
s=s.replace(needle,needle+"    if mode.startswith('BOTH_SHORE1_'):\n        spec=i.spec_from_file_location('_shore_transition',N.ROOT/'artifacts/islands/island_02/both-shore-natural-v001/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('BOTH_SHORE1_'),run_id)\n")
p.write_text(s)
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');index=s.index('**AAA216 DELIVERED')
block='''**AAA217 IN PROGRESS — natural shoreline transitions on both islands.**
Previous goal turn PROGRESS: H216 delivered; commit f8780d5a2.
H217=artifacts/islands/island_02/both-shore-natural-v001 (D-backed).
H216 saved map and selected package remain the delivery baseline. No flight work.
Current task: diagnose the diagonal shallow-water edge beside the compact jetty,
then home shore edges; compare native geometry/material/depth before authoring.
Reference photo1 original and compact photo6 reinspected. No native changes yet.
Temporary SHORE_TRANS1 dispatcher installed; restore dispatcher-before.py exact
before delivery. Editor owner tracked in H217/editor-owner.json; do not overlap.
Next: fresh native survey and shoreline views. Goal ACTIVE/incomplete.

'''
p.write_text(s[:index]+block+s[index:],encoding='utf-8')
print('H217 inspection setup prepared')
