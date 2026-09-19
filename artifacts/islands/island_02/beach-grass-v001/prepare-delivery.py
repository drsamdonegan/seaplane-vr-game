from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-foot-v001')/'transition-v002'
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py']:
 text=(P/name).read_text().replace('new-island-beach-foot-1','new-island-beach-grass-1').replace('runtime-beach-foot-review-1','runtime-beach-grass-review-1').replace('new-island-beach-scatter-1','new-island-beach-foot-1').replace('Feathered sand-to-rock beach contact review build','Beach grass proportion review build').replace('H.parent.with_name(','H.with_name(')
 if name=='verify-cook.py':text=text.replace('/BeachFoot_V1Trial/M_WaterBeachFoot01','/BeachGrass_V1Trial/M_WaterBeachGrass01').replace('/BeachFoot_V1Trial/T_LagoonReflection05','/BeachGrass_V1Trial/T_LagoonReflection06')
 assert not (H/name).exists();(H/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa23-beach-grass-package-1';C.mkdir(exist_ok=False)
for name in ['build.ps1','restore-generated-logs.py']:
 text=(R/'gates/mcp/aaa22-beach-foot-package-1'/name).read_text().replace('new-island-beach-foot-1','new-island-beach-grass-1').replace('island_02/beach-foot-v001/transition-v002','island_02/beach-grass-v001');(C/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa23-beach-grass-reopen-1';C.mkdir(exist_ok=False);(C/'launch.ps1').write_text((R/'gates/mcp/aaa23-beach-grass-native-1/launch.ps1').read_text().replace('aaa23-beach-grass-native-1',C.name).rstrip()+'\n')
print('Fresh editor and packaged review helpers prepared')
