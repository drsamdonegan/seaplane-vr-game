from pathlib import Path
import json,subprocess,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('weathered-stones-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
assert not (H/'shore-diagnostic-helper.py').exists();(H/'shore-diagnostic-helper.py').write_bytes((H/'native-pilot.py').read_bytes());(H/'terrain-groups.json').write_bytes((H/'groups.json').read_bytes())
t=(P/'native-pilot.py').read_text()
for a,b in [('twig-continuity-v001','tree-breeze-v001'),('_island02_weathered_stones1','_island02_shore_contact2'),('WeatheredStones_V1Trial','BeachStones_V1Trial'),('Island02_ReefShelf_','Island02_Dressing_pebble_'),("==599","==1855"),('stones=599','stones=1855'),('reef_stones=1855','reef_stones=599'),('Weathered01','BeachStone01'),('WEATHERED_STONES','BEACH_STONES'),('JourneyBeforeWeatheredStones','JourneyBeforeBeachStones')]:t=t.replace(a,b)
t=t.replace("tree_source_sha256=saved['tree_source_sha256'],actors", "tree_source_sha256=saved['tree_source_sha256'],tree_derivatives=saved['tree_derivatives'],actors")
t=t.replace("   if candidate:\n    scope()", "   if candidate:\n    scope()\n    runpy.run_path(str(H/'verify-native.py'))['run'](N,H)")
a=t.index("views=dict(");b=t.index(";r.update(N.capture_view",a)
t=t[:a]+"views=dict(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]),stone_close=dict(position=[35,213,1.05],target=[37,217,-1]),arch_water=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_BEACH':'beach_detail','VIEW_CONTACT':'contact_close','VIEW_PEBBLE':'pebble_close','VIEW_STONE':'stone_close','VIEW_ARCH':'arch_water'}[mode]"+t[b:]
(H/'native-pilot.py').write_text(t)
t=(P/'import.py').read_text().replace('/Game/SeaplaneVR/Islands/Island02/ReefShelf_V1Trial/M_ReefStone01','/Game/SeaplaneVR/Islands/Island02/BeachScatter_V1Trial/M_BeachPebble03')
a=t.index('  partial=');b=t.index('  assert mesh.get_num_sections',a)
t=t[:a]+"  task=U.AssetImportTask();task.filename=row['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0])\n"+t[b:]
(H/'import.py').write_text(t.replace('REEF_CLUSTER','BEACH_STONE'))
for name in ('aaa40-beach-native-1','aaa40-beach-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 (c/'launch.ps1').write_text((R/'gates/mcp/aaa40-shore-contact-native-1/launch.ps1').read_text().replace('aaa40-shore-contact-native-1',name))
prior=H.with_name('tree-breeze-v001');rows=json.loads((prior/'protected-before.json').read_text());saved=json.loads((prior/'saved-manifest.json').read_text());rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in saved['new_packages'].items()]
for row in rows:
 with (R/row['path']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],row['path']
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n');print('Prepared native review; protected files',len(rows))
