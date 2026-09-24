from pathlib import Path
import json,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-tufts-v001')
for n in ('baseline.json','protected-before.json','world-before.json.gz'):assert not (H/n).exists();(H/n).write_bytes((P/n).read_bytes())
for n in ('native-pilot.py','import.py','verify-native.py','source-client.py','motion.py','capture-motion.py','perf.py','summarize-perf.py'):
 t=(P/n).read_text(encoding='utf-8-sig').replace('BeachTuft01','BeachTuft02').replace('BeachTufts01','BeachTufts02').replace('BEACH_TUFTS1','BEACH_TUFTS2').replace('_beach_tufts1','_beach_tufts2').replace('BeachTufts_V1Trial','BeachTufts_V2Trial').replace('aaa43-beach-tufts-source-1','aaa43-beach-tufts-source-2')
 if n=='import.py':t=t.replace("==groups[variant]['triangles']","==[3*x for x in groups[variant]['triangles']]").replace("triangles=groups[variant]['triangles']","triangles=[mesh.get_num_triangles(i) for i in range(4)]")
 ast.parse(t);(H/n).write_text(t)
for stage in ('source','native'):
 old=R/'gates/mcp'/('aaa43-beach-tufts-'+stage+'-1');new=R/'gates/mcp'/('aaa43-beach-tufts-'+stage+'-2');(new/'launch.ps1').write_text((old/'launch.ps1').read_text().replace(old.name,new.name))
p=R/'scripts/game/new_island_rock_patch_native.py';t=p.read_text();needle="    if mode.startswith('BEACH_TUFTS1_'):";assert t.count(needle)==1;t=t.replace(needle,"    if mode.startswith('BEACH_TUFTS2_'):\n        sub='beach-tufts-v002';mode=mode.removeprefix('BEACH_TUFTS2_')\n    elif mode.startswith('BEACH_TUFTS1_'):");p.write_text(t)
(P/'visual-review.json').write_text(json.dumps(dict(decision='reject',native_fidelity_pass=True,reason='Affine widening increases splay more than cohesive basal fullness; not a convincing visual improvement. Original production map restored. Try layered shorter scanned blades with unchanged plant poses and original maximum height.',actually_viewed=['aaa43-before-close-1/contact_close.png','aaa43-tufts-close-1/contact_close.png','aaa43-tufts-mid-1/grass_mid.png'],whole_goal_accepted=False),indent=2)+'\n')
print('Second prototype prepared; no scene changed')
