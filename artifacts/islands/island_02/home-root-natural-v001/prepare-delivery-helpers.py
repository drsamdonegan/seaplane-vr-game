from pathlib import Path
H=Path(__file__).parent;old=H.with_name('home-water-depth-v001')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','stage-scoped.py','restore-build-logs.ps1']:
 s=(old/name).read_text(encoding='utf-8-sig').replace('home-water-depth-1','home-root-natural-1').replace('aaa212','aaa213').replace('home-water-depth-v001','home-root-natural-v001')
 s=s.replace('continuous home offshore seabed side joins','terrain-fitted home tree roots')
 if name=='prepare-runtime.py':
  s=s.replace("for name in ['HomeEntranceSeabed_02','COLQ_HomeEntranceSeabed_02','COLV_HomeEntranceSeabed_02']:\n assets.add('/Game/SeaplaneVR/Islands/HomeDepth_V1/'+name)\n",'')
  s=s.replace("['home_water','home_arcs','home_aerial','small_aerial','small_west','small_beach']","['root_close','root_beach','home_glade_close','home_aerial','small_aerial','small_beach']")
 if name=='select-delivery.py':s=s.replace("'home-seabed-beauty-1' in current['packaged_build']","'home-water-depth-1' in current['packaged_build']")
 (H/name).write_text(s)
print('H213 root contact delivery helpers prepared')
