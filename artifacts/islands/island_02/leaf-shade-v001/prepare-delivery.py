"""Prepare delivery helpers for the current leaf-shading checkpoint."""
from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('water-bake-v001')
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py']:
 text=(P/name).read_text();text=text.replace('new-island-water-bake-1','new-island-leaf-shade-1').replace('runtime-water-bake-review-1','runtime-leaf-shade-review-1').replace('new-island-crown-lod-1','new-island-water-bake-1').replace('Local baked lagoon water review build','Source-shaded canopy and refreshed lagoon reflection review build')
 if name=='verify-cook.py':
  text=text.replace("include('/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/M_WaterBake01');include('/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/T_LagoonReflection01')", "include('/Game/SeaplaneVR/Islands/Island02/LeafShade_V1Trial/M_WaterLeafShade01');include('/Game/SeaplaneVR/Islands/Island02/LeafShade_V1Trial/T_LagoonReflection02');include('/Game/SeaplaneVR/Islands/Island02/LeafShade_V1Trial/T_BoughOcclusion01')")
 assert not (H/name).exists();(H/name).write_text(text)
c=R/'gates/mcp/aaa19-leaf-shade-package-1';c.mkdir(exist_ok=False)
for name in ['build.ps1','restore-generated-logs.py']:(c/name).write_text((R/'gates/mcp/aaa18-water-bake-package-1'/name).read_text().replace('new-island-water-bake-1','new-island-leaf-shade-1').replace('island_02/water-bake-v001','island_02/leaf-shade-v001'))
c=R/'gates/mcp/aaa19-leaf-shade-reopen-1';c.mkdir(exist_ok=False);(c/'launch.ps1').write_text((R/'gates/mcp/aaa19-leaf-shade-native-2/launch.ps1').read_text().replace('aaa19-leaf-shade-native-2','aaa19-leaf-shade-reopen-1'))
print('Leaf shade delivery helpers ready')
