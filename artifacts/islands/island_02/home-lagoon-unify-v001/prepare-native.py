from pathlib import Path
import re,json,hashlib
H=Path(__file__).parent;P=H.with_name('home-shore-foot-v001');R=H.parents[3]
p=H/'native.py';text=p.read_text();assert 'OWNER=21564' in text;text=text.replace('OWNER=21564','OWNER=25508')
old=(P/'native.py').read_text();branch=old[old.index("    elif mode=='REFLECTION_INSPECT':"):old.index("    elif mode=='SAVE':")];branch='\n'.join(line[3:] if line.startswith('   ') else line for line in branch.splitlines())+'\n';branch=re.sub(r'(HomeLagoon|HomeWater)(0[34])',lambda m:m[1]+f'{int(m[2])+1:02}',branch).replace('HomeCanopy_V1','HomeShoreFoot_V1').replace('HomeArt_OfflineCapture206','HomeArt_OfflineCapture207')
needle=" elif mode=='SAVE':";assert needle in text;text=text.replace(needle,branch+needle)
text=text.replace(' a=copy.deepcopy(w)',' a=copy.deepcopy(w)\n if s.get(\'capture_actor\'):a[\'actors\'].pop(s[\'capture_actor\'].get_path_name())')
needle=" if stable(a)!=stable(s['before']):"
extra=""" if s.get('water'):
  row=s['water'];c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']];assert c['materials']==[row['new']] and c['override_materials']==[row['new']];c['materials']=old['materials'];c['override_materials']=old['override_materials']
"""
text=text.replace(needle,extra+needle).replace("for path in s['meshes'].values():assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)","for path in list(s['meshes'].values())+s.get('water_assets',[]):assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)")
text=text.replace("for p in s['meshes'].values()];r.update", "for p in list(s['meshes'].values())+s.get('water_assets',[])];r.update")
p.write_text(text)
assets=json.loads((H/'original-assets.json').read_text())
for path,digest in json.loads((P/'saved-manifest.json').read_text())['packages'].items():assets[path]=digest
(H/'original-assets.json').write_text(json.dumps(assets,indent=2))
for name in ['prepare-runtime.py','finish-delivery.py','select-delivery.py','launch-runtime.ps1','restore-build-logs.ps1','audit-closure.py','stage-scoped.py']:
 text=(P/name).read_text().replace('home-shore-foot-v001','home-lagoon-unify-v001').replace('aaa206','aaa207').replace('home-shore-beauty-1','home-lagoon-united-1')
 if name=='prepare-runtime.py':
  text=text.replace('HomeShoreFoot_V1','HomeLagoonUnited_V1').replace('HomeWater04','HomeWater05').replace('HomeLagoon04','HomeLagoon05').replace("['home_west_tuft','home_water','home_tuft_wide','home_aerial','small_aerial','small_beach']","['home_water','home_beach_wall','home_tuft_wide','home_aerial','small_aerial','small_beach']").replace('home shore planting and natural rock shelf pass','coherent home lagoon limestone and clear timber approach pass')
 if name=='select-delivery.py':text=text.replace('home-canopy-distance-1','home-shore-beauty-1')
 if name=='stage-scoped.py':text=text.replace("[*H.rglob('*'),*H.with_name('home-shore-planting-v001').rglob('*')]","H.rglob('*')")
 (H/name).write_text(text)
p=H/'.gitignore';p.write_text(p.read_text()+'\n*-geometry.npz\n*-source.npz\nshared-field.npz\n*-before-alignment.npz\n*-before-alignment.fbx\n')
print('Native reflection integration and scoped delivery helpers prepared')
