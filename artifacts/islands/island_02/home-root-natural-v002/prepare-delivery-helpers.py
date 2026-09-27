from pathlib import Path
H=Path(__file__).parent;P=H.with_name('home-root-natural-v001')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','stage-scoped.py','restore-build-logs.ps1']:
 s=(P/name).read_text(encoding='utf-8-sig').replace('home-root-natural-1','home-root-natural-2').replace('aaa213','aaa214').replace('home-root-natural-v001','home-root-natural-v002')
 if name=='prepare-runtime.py':s=s.replace("['root_close','root_beach','home_glade_close','home_aerial','small_aerial','small_beach']","['root_slope','root_ledge_wide','root_rim','home_aerial','small_aerial','small_beach']")
 if name=='select-delivery.py':s=s.replace("'home-water-depth-1' in current['packaged_build']","'home-root-natural-1' in current['packaged_build']")
 if name=='audit-closure.py':s=s.replace("saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json')","saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');assert not saved['ledge_blender_source_pending'] and saved['source_data_verified_against_saved_world']")
 (H/name).write_text(s)
print('H214 delivery helpers prepared')
