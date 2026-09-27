from pathlib import Path
H=Path(__file__).parent;old=H.with_name('home-seabed-v001')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','stage-scoped.py','restore-build-logs.ps1']:
 s=(old/name).read_text(encoding='utf-8-sig').replace('home-seabed-beauty-1','home-water-depth-1').replace('aaa211','aaa212').replace('HomeSeabed_V1','HomeDepth_V1').replace('home-seabed-v001','home-water-depth-v001').replace('HomeEntranceSeabed_01','HomeEntranceSeabed_02')
 s=s.replace('continuous home entrance seabed repair','continuous home offshore seabed side joins')
 if name=='select-delivery.py':s=s.replace("'water-naturalness-1' in current['packaged_build']","'home-seabed-beauty-1' in current['packaged_build']")
 (H/name).write_text(s)
print('H212 geometry delivery helpers prepared')
