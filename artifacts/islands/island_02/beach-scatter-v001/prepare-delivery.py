from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('jetty-finish-v001')
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py']:
 text=(P/name).read_text().replace('new-island-jetty-finish-1','new-island-beach-scatter-1').replace('runtime-jetty-finish-review-1','runtime-beach-scatter-review-1').replace('new-island-leaf-shade-2','new-island-jetty-finish-1').replace('Rounded barrel, rope and fender surface review build','Graded beach pebble and limestone surface review build')
 if name=='prepare-runtime.py':text=text.replace('t=json.loads',"views.update(pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]))\n\nt=json.loads")
 if name=='verify-cook.py':
  text=text.replace('/LeafShade_V1Trial/M_WaterLeafShade01','/BeachScatter_V1Trial/M_WaterBeachScatter01').replace('/LeafShade_V1Trial/T_LagoonReflection03','/BeachScatter_V1Trial/T_LagoonReflection04')
  text=text.replace("include('/Game/SeaplaneVR/Islands/Island02/ShoreFinish", "include('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_Base');include('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_Normal')\ninclude('/Game/SeaplaneVR/Islands/Island02/ShoreFinish")
 assert not (H/name).exists();(H/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa21-beach-scatter-package-1';C.mkdir(exist_ok=False)
for name in ['build.ps1','restore-generated-logs.py']:
 text=(R/'gates/mcp/aaa20-jetty-finish-package-1'/name).read_text().replace('new-island-jetty-finish-1','new-island-beach-scatter-1').replace('island_02/jetty-finish-v001','island_02/beach-scatter-v001');(C/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa21-beach-scatter-reopen-1';C.mkdir(exist_ok=False);(C/'launch.ps1').write_text((R/'gates/mcp/aaa21-beach-scatter-native-2/launch.ps1').read_text().replace('aaa21-beach-scatter-native-2',C.name).rstrip()+'\n')
print('Fresh editor and delivery scripts prepared')
