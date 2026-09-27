"""Adapt existing bounded geometry delivery helpers without changing game code."""
from pathlib import Path
H=Path(__file__).parent;old=H.with_name('home-crest-v001')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','stage-scoped.py','restore-build-logs.ps1']:
 s=(old/name).read_text(encoding='utf-8-sig').replace('home-crest-beauty-1','home-seabed-beauty-1').replace('aaa209','aaa211').replace('HomeCrest_V1','HomeSeabed_V1').replace('home-crest-v001','home-seabed-v001')
 if name=='prepare-runtime.py':
  s=s.replace("for name in ['M_HomeWater07','MI_HomeWater07','T_HomeLagoon07']:","for name in ['HomeEntranceSeabed_01','COLQ_HomeEntranceSeabed_01','COLV_HomeEntranceSeabed_01']:")
  s=s.replace("['home_water','home_crest','home_tuft_wide','home_aerial','small_aerial','small_beach']","['home_water','home_arcs','home_aerial','small_aerial','small_west','small_beach']")
  s=s.replace('natural home crest and adjoining wooded terrain pass','continuous home entrance seabed repair')
 if name=='select-delivery.py':s=s.replace("'home-rim-beauty-1' in current['packaged_build']","'water-naturalness-1' in current['packaged_build']")
 (H/name).write_text(s)
print('Geometry delivery helpers prepared')
