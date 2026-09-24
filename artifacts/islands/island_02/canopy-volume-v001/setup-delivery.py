from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('water-filter-v001')
for name in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','summarize-perf.py'):
 text=(P/name).read_text().replace('new-island-crest-waves-2','new-island-canopy-volume-1').replace('runtime-crest-waves-review-1','runtime-canopy-volume-review-1').replace('WATER_FILTER1','CANOPY_VOLUME1')
 if name=='prepare-runtime.py':text=text.replace('commands=[]; records=[]',"views.update(leaf_close=dict(position=[72,198,53],target=[65,204,53]))\ncommands=[]; records=[]")
 if name=='verify-cook.py':text=text.replace('/WaterFilter_V1Trial/M_CrestWaves','/CanopyVolume_V1Trial/M_WaterCanopyVolume01').replace('/LookIntegration_V1Trial/T_LagoonReflection08','/CanopyVolume_V1Trial/T_LagoonReflection09')
 if name=='select-build.py':text=text.replace('new-island-reef-shelf-1','new-island-crest-waves-2').replace('crossing-wave ripple','canopy crown shading')
 (H/name).write_text(text)
C=R/'gates/mcp/aaa28-canopy-volume-package-1';C.mkdir(exist_ok=False)
(C/'build.ps1').write_text((R/'gates/mcp/aaa27-crest-waves-package-2/build.ps1').read_text().replace('new-island-crest-waves-2','new-island-canopy-volume-1'))
A=Path('D:/SeaplaneVR-Authoring/new-island/reviews/2026-09-19-canopy-volume');A.mkdir(exist_ok=False)
print(A)
