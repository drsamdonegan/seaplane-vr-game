from pathlib import Path
H=Path(__file__).absolute().parent;P=H.with_name('home-forest-edge-v001')
for name in ['prepare-package.py','prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','restore-build-logs.py','select-delivery.py','stage-scoped.py']:
 s=(P/name).read_text(encoding='utf-8-sig').replace('home-forest-edge-1','home-soil-rim-1').replace('aaa231','aaa232').replace('AAA231','AAA232').replace('H231','H232').replace('home-forest-edge-v001','home-soil-rim-v001').replace('source02-manifest.json','source-manifest.json').replace('SAVED_FOREST_EDGE_SESSION_CLOSED','SAVED_SOIL_RIM_SESSION_CLOSED').replace('FOREST_EDGE1_','SOIL_RIM1_').replace('irregular outer forest-edge planting','tree-base soil mask').replace('H232_FOREST_EDGE_BUILD_SELECTED','H232_ROOT_MASK_BUILD_SELECTED')
 if name=='select-delivery.py':s=s.replace("P=H.with_name('home-cliff-join-v001')","P=H.with_name('home-forest-edge-v001')")
 if name=='prepare-runtime.py':s=s.replace("['forest_edge_near','forest_edge_walk','buttress_coast','home_aerial','small_aerial','small_beach']","['forest_edge_south','forest_edge_north','root_beach','home_aerial','small_aerial','small_beach']")
 (H/name).write_text(s)
print('H232 delivery helpers prepared; only current environment outputs selected.')
