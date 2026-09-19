"""Prepare reviewed delivery helpers without launching overlapping GPU owners."""
from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('crown-lod-v001')
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py']:
 text=(P/name).read_text();text=text.replace('new-island-crown-lod-1','new-island-water-bake-1').replace('runtime-crown-lod-review-1','runtime-water-bake-review-1').replace('new-island-leaf-polish-2','new-island-crown-lod-1').replace('Distant crown LOD review build','Local baked lagoon water review build')
 if name=='prepare-runtime.py':text=text.replace("t=json.loads", "views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]))\nt=json.loads")
 if name=='verify-cook.py':text=text.replace("include(water['parent']);include(water['texture'])", "include(water['texture']);include('/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/M_WaterBake01');include('/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/T_LagoonReflection01')")
 assert not (H/name).exists();(H/name).write_text(text)
c=R/'gates/mcp/aaa18-water-bake-package-1';c.mkdir(exist_ok=False)
for name in ['build.ps1','restore-generated-logs.py']:(c/name).write_text((R/'gates/mcp/aaa15-crown-lod-package-1'/name).read_text().replace('new-island-crown-lod-1','new-island-water-bake-1').replace('island_02/crown-lod-v001','island_02/water-bake-v001'))
c=R/'gates/mcp/aaa18-water-bake-reopen-1';c.mkdir(exist_ok=False);(c/'launch.ps1').write_text((R/'gates/mcp/aaa18-water-bake-native-1/launch.ps1').read_text().replace('aaa18-water-bake-native-1','aaa18-water-bake-reopen-1'))
print('Delivery helpers prepared')
