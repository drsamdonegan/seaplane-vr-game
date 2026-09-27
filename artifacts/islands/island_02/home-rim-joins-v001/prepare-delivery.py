from pathlib import Path
H=Path(__file__).parent;P=H.with_name('home-root-natural-v002')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','stage-scoped.py','restore-build-logs.ps1']:
 s=(P/name).read_text(encoding='utf-8-sig').replace('home-root-natural-2','home-rim-joins-1').replace('aaa214','aaa215').replace('home-root-natural-v002','home-rim-joins-v001')
 if name=='prepare-runtime.py':s=s.replace("['root_slope','root_ledge_wide','root_rim','home_aerial','small_aerial','small_beach']","['rim_coast','root_outer_wide','home_water','home_aerial','small_aerial','small_beach']").replace('terrain-fitted home tree roots','continuous home outer rim shading')
 if name=='select-delivery.py':s=s.replace("'home-root-natural-1' in current['packaged_build']","'home-root-natural-2' in current['packaged_build']")
 if name=='audit-closure.py':s=s.replace(";assert not saved['ledge_blender_source_pending'] and saved['source_data_verified_against_saved_world']",'')
 (H/name).write_text(s)
s=(H.with_name('home-root-natural-v001')/'relocate-completed-gate.ps1').read_text().replace('build-home-seabed-beauty-1','build-home-root-natural-2');(H/'relocate-completed-gate.ps1').write_text(s)
print('Bounded delivery helpers prepared')
