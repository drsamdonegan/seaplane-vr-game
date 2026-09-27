"""Adapt prior scenery-only delivery helpers to the new canopy asset scope."""
from pathlib import Path
H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v003')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','record-packaged-review.py','restore-build-logs.ps1','select-delivery.py','audit-closure.py','stage-scoped.py']:
    text=(P/name).read_text(encoding='utf-8').replace('aaa203','aaa204').replace('home-lagoon-beauty-4','home-canopy-distance-1').replace('home-lagoon-beauty-3','home-lagoon-beauty-4').replace('home-lagoon-geology-v003','home-canopy-distance-v001')
    if name=='prepare-runtime.py':
        text=text.replace("['home_beach_wall','home_water','home_back','home_right_entry','small_aerial','small_beach']","['home_distant','home_transition','home_midrange','home_glade','small_aerial','small_beach']")
        text=text.replace('after beach-side home-lagoon limestone and shared backing integration','after the home distant woodland integration')
        text=text.replace("required={", "# Source proxies are embedded into candidate LOD2, not runtime references.\nruntime_assets=[p for p in manifest['packages'] if '/SM_HomeFarCrown_' not in p]\nassert len(runtime_assets)==54\nassets.update('/Game/'+p.split('/Content/')[1][:-7] for p in runtime_assets)\nrequired={",1)
    text=text.replace('SAVED_AND_PACKAGED_BEACH_WALL_REVIEWED','SAVED_AND_PACKAGED_HOME_CANOPY_REVIEWED')
    (H/name).write_text(text,encoding='utf-8')
print('Scenery-only delivery helpers prepared; not executed.')
