from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-grass-v001')
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','verify-preservation.py']:
 text=(P/name).read_text().replace('new-island-beach-grass-1','new-island-grass-coverage-1').replace('runtime-beach-grass-review-1','runtime-grass-coverage-review-1').replace('new-island-beach-foot-1','new-island-beach-grass-1').replace('Beach grass proportion review build','Beach grass edge and coverage review build').replace('aaa23-beach-grass-package-1','aaa24-grass-coverage-package-1')
 if name=='verify-cook.py':
  text=text.replace("==584","==589").replace('/BeachGrass_V1Trial/M_WaterBeachGrass01','/GrassCoverage_V1Trial/M_WaterGrassCoverage01').replace('/BeachGrass_V1Trial/T_LagoonReflection06','/GrassCoverage_V1Trial/T_LagoonReflection07')
  text=text.replace("promotion['built_data']=", "include('/Game/SeaplaneVR/Islands/Island02/GrassCoverage_V1Trial/T_BeachGrassAlpha01')\npromotion['built_data']=")
 if name=='verify-preservation.py':
  text=text.replace("2026-09-19-beach-grass","2026-09-19-grass-coverage").replace('BEACH_GRASS_SCOPE_VERIFIED','GRASS_COVERAGE_SCOPE_VERIFIED').replace('BEACH_GRASS_PROTECTED_STATE_VERIFIED','GRASS_COVERAGE_PROTECTED_STATE_VERIFIED').replace('New assets are only four versioned reflection assets.','New assets are versioned beach material/alpha and four offline reflection assets.')
 assert not (H/name).exists();(H/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa24-grass-coverage-package-1';C.mkdir(exist_ok=False)
for name in ['build.ps1','restore-generated-logs.py']:
 text=(R/'gates/mcp/aaa23-beach-grass-package-1'/name).read_text().replace('new-island-beach-grass-1','new-island-grass-coverage-1').replace('island_02/beach-grass-v001','island_02/grass-coverage-v001');(C/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa24-grass-coverage-reopen-1';C.mkdir(exist_ok=False);(C/'launch.ps1').write_text((R/'gates/mcp/aaa24-grass-coverage-native-1/launch.ps1').read_text().replace('aaa24-grass-coverage-native-1',C.name).rstrip()+'\n')
print('Fresh editor, package and runtime verification helpers prepared')
