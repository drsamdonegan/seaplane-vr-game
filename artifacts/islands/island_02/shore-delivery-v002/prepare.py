from pathlib import Path
import json,subprocess,shutil
H=Path(__file__).parent;P=H.with_name('shore-edge-analysis-v001');R=H.parents[3];T=H.with_name('terrain-distance-v001')
names=['source-manifest.json','export-manifest.json','atlas-manifest.json','native-fidelity-review.json','color-fidelity.json','stone-adjustments.json','stone-before.json','stone-mapping.json','group.json','water-native.py','water-inspection.json','water-manifest.json','depth-balance-manifest.json','depth-packages.json','views.json']
for name in names:shutil.copyfile(P/name,H/name)
packages=json.loads((P/'candidate-packages.json').read_text());packages['packages'].update(json.loads((P/'depth-packages.json').read_text())['packages']);(H/'candidate-packages.json').write_text(json.dumps(packages,indent=2)+'\n',encoding='utf-8')
b=json.loads((P/'baseline.json').read_text());b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();b['previous_turn']='PROGRESS: AAA143 diagnosed bank silhouette and saved reviewed depth450 materials';(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n',encoding='utf-8')
t=(P/'launch-owned.ps1').read_text().replace('aaa143-shore-edge-native','aaa144-shore-integration-native').replace('aaa142-shore-grade-native-1','aaa143-shore-edge-native-1');(H/'launch-owned.ps1').write_text(t,encoding='utf-8')
for name in ['berth-native.py']:shutil.copyfile(H.with_name('shore-grade-native-v001')/name,H/name)
shutil.copyfile(H.with_name('terrain-distance-delivery-v001')/'routes.py',H/'routes.py')
shutil.copyfile(T/'lod-config.json',H/'lod-config.json')
t=(T/'mesh-tools.py').read_text();t=t[:t.index('def generate(')];(H/'mesh-tools.py').write_text(t,encoding='utf-8')
t=(P/'candidate-native.py').read_text().replace("DEST='/Game/SeaplaneVR/Islands/Island02/ShoreGrade_V1Trial'","DEST='/Game/SeaplaneVR/Islands/Island02/ShoreDistance_V1Trial'")
marker=" changed=0;roundoff=0.;height_error=0."
replacement=""" m=json.loads((H/'depth-balance-manifest.json').read_text())
 for slot,record in [(1,m['records'][0]),(3,m['records'][0]),(4,m['records'][1])]:
  for k in ('materials','override_materials'):expected['actors'][g['actor']]['components'][g['component']][k][slot]=record['candidate']
 changed=0;roundoff=0.;height_error=0."""
assert t.count(marker)==1;t=t.replace(marker,replacement)
marker="  actual=observe();expected,r=scope(N,s,H,actual);"
replacement="""  m=json.loads((H/'depth-balance-manifest.json').read_text())
  for slot,record in [(1,m['records'][0]),(3,m['records'][0]),(4,m['records'][1])]:
   mi=U.load_asset(record['candidate']);assert water['parameters'](U,R,mi)==record['after'];c.set_material(slot,mi)
  actual=observe();expected,r=scope(N,s,H,actual);"""
assert t.count(marker)==1;t=t.replace(marker,replacement);(H/'candidate-native.py').write_text(t,encoding='utf-8')
for name in ['motion.py','capture-motion.py']:(H/name).write_text((P/name).read_text().replace('SHORE_EDGE1','SHORE_DELIVERY2'),encoding='utf-8')
m=json.loads((P/'motion-config.json').read_text());m['entrance']=json.loads((T/'motion-config.json').read_text())['distance'];(H/'motion-config.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';t=p.read_bytes();old=b"    if mode.startswith('SHORE_EDGE1_'):";new=b"    if mode.startswith('SHORE_DELIVERY2_'):\r\n        sub='shore-delivery-v002';mode=mode.removeprefix('SHORE_DELIVERY2_')\r\n    elif mode.startswith('SHORE_EDGE1_'):";assert t.count(old)==1;p.write_bytes(t.replace(old,new))
block='''**AAA144 - integrated shoreline delivery candidate IN PROGRESS; NI-AAA ACTIVE.**
H144=artifacts/islands/island_02/shore-delivery-v002; parent63144763.
Previous turn PROGRESS: saved depth450 material candidates after native comparison.
Combine H141/H142 source/geometry/atlas/392stone shifts and H143 materials. Derive
versioned terrain distance LODs matching current thresholds, retain exact LOD0 and
collision. Fresh loaded assets, full scope, near/far moving views and affected berth/
route checks precede production delivery. Owned launch aaa144-shore-integration-native-1.
Serial MCP only; restore world/close owner if this stage ends before promotion.
Current playable canopy-distance-1 and full goal scope preserved.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA143');p.write_bytes((t[:a]+block+t[a:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block).encode())
