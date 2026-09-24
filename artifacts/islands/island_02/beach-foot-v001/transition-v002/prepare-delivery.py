from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.parent.with_name('beach-scatter-v001')
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py']:
 text=(P/name).read_text().replace('new-island-beach-scatter-1','new-island-beach-foot-1').replace('runtime-beach-scatter-review-1','runtime-beach-foot-review-1').replace('new-island-jetty-finish-1','new-island-beach-scatter-1').replace('Graded beach pebble and limestone surface review build','Feathered sand-to-rock beach contact review build').replace('H.with_name(','H.parent.with_name(')
 if name=='prepare-runtime.py':text=text.replace('t=json.loads',"views.update(contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]))\n\nt=json.loads")
 if name=='verify-cook.py':text=text.replace('/BeachScatter_V1Trial/M_WaterBeachScatter01','/BeachFoot_V1Trial/M_WaterBeachFoot01').replace('/BeachScatter_V1Trial/T_LagoonReflection04','/BeachFoot_V1Trial/T_LagoonReflection05').replace("include('/Game/SeaplaneVR/Islands/Island02/ShoreFinish", "include('/Game/SeaplaneVR/Islands/Island02/BeachFoot_V1Trial/M_BeachContactBlend01')\ninclude('/Game/SeaplaneVR/Islands/Island02/ShoreFinish")
 assert not (H/name).exists();(H/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa22-beach-foot-package-1';C.mkdir(exist_ok=False)
for name in ['build.ps1','restore-generated-logs.py']:
 text=(R/'gates/mcp/aaa21-beach-scatter-package-1'/name).read_text().replace('new-island-beach-scatter-1','new-island-beach-foot-1').replace('island_02/beach-scatter-v001','island_02/beach-foot-v001/transition-v002');(C/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa22-beach-foot-reopen-1';C.mkdir(exist_ok=False);(C/'launch.ps1').write_text((R/'gates/mcp/aaa22-beach-foot-native-3/launch.ps1').read_text().replace('aaa22-beach-foot-native-3',C.name).rstrip()+'\n')
print('Fresh editor and delivery scripts prepared')
