"""Create this revision's bounded review helper from the retained prior study."""
from pathlib import Path
import json, py_compile
H=Path(__file__).parent
S=H.with_name('woodland-review-v001')
target=H/'native-pilot.py'
assert not target.exists()
code=(S/'native-isolated.py').read_text()
code=code.replace("P=H.with_name('camp-review-v001');KEY='_island02_understorey2'", "P=H.with_name('camp-review-v001');S=H.with_name('woodland-review-v001');KEY='_island02_woodland_delivery1'")
code=code.replace('aaa91-canopy-review-1','aaa92-woodland-native-1')
for name in ('source-manifest.json','isolated-manifest.json','world-isolated.json.gz'):
    code=code.replace("H/'"+name+"'", "S/'"+name+"'")
a=code.index("   if mode=='APPLY':")
b=code.index("   elif mode.startswith('VIEW_'):",a)
code=code[:a]+code[b:].replace("   elif mode.startswith('VIEW_'):","   if mode.startswith('VIEW_'):",1)
a=code.index("   elif mode=='SAVE_TRIAL':")
b=code.index("   elif mode=='LOAD_TRIAL':",a)
code=code[:a]+code[b:]
code=code.replace("==read(P/'production-manifest.json')['map_sha256']", "==s.get('map_sha',read(P/'production-manifest.json')['map_sha256'])")
code=code.replace("   elif mode=='MOTION_START_APPROACH':\n    assert s['selected'];s.update(motion_kind='approach',after=observe());", "   elif mode=='MOTION_START_CLOSE':\n    assert s['selected'];s.update(motion_kind='close',after=observe());")
promotion='''   elif mode=='PROMOTE':
    assert s['map']==TRIAL and s['selected'] and not (H/'production-manifest.json').exists()
    assert read(H/'visual-review.json')['decision']=='retain_for_production'
    assert read(H/'all-lod-contact.json')['result']=='UNDERSTOREY_ALL_LOD_FOUNDATIONS_PASS'
    expected=json.loads(cleanpath(json.dumps(observe())))
    probe=N.module('probe_journey_spawn');layout=N.config();controls=[([x,y,12],[x,y,-38]) for x in (-18,0,18) for y in (-350,-250,-150,-75,0,75,150,190,210)]+[([x,y,12],[x,y,-38]) for x in (-5,0,5) for y in (215,220,225,230,235,240)]
    new_actors=[U.find_object(None,livepath(ap)) for ap in s['new']]
    def rays(ignore):return [probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(layout,a),N.local_world(layout,b),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False)) for a,b in controls]
    route_before=rays(new_actors);route_after=rays([]);V.C.equal(route_before,route_after,'45 entry/lagoon/jetty rays unchanged by shrubs');N.write(H/'route-check.json',dict(result='UNDERSTOREY_ROUTE_PAIRS_MATCH',pairs=45,before=route_before,after=route_after,scope='Matched rays with added batches ignored/included; not a played arrival or physical aircraft sweep.'))
    file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=file.with_name('L_IslandJourney_V1_BuiltData.uasset');backup=H/'JourneyBeforeUnderstorey.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256']
    assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),canonical);s['map_sha']=N.sha(file);assert U.EditorLoadingAndSavingUtils.load_map(canonical);s['map']=canonical;verify();V.C.equal(observe(),expected,'Exact normalized study retained in production');N.clean_world();assert N.sha(built)==read(P/'production-manifest.json')['built_data_sha256'];s['saved']=True
    (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='UNDERSTOREY_PRODUCTION_SAVED_REOPENED',map=canonical,map_sha256=s['map_sha'],prior_map_sha256=N.sha(backup),built_data=canonical+'_BuiltData',built_data_sha256=N.sha(built),actors=625,added=420,new_actors=s['new'],source_sha256=source['source_sha256'],package_pending=True);N.write(H/'production-manifest.json',r)
'''
code=code.replace("   elif mode=='RESTORE':",promotion+"   elif mode=='RESTORE':\n    assert not s.get('saved'), 'Use CLOSE for promoted production'")
code=code.replace("    assert not s['new'];ed.set_level_viewport_camera_info", "    assert not s['new'] or s.get('saved');ed.set_level_viewport_camera_info")
fresh='''  if mode=='OPEN_PRODUCTION':
   assert not s;N.clean_world();m=read(H/'production-manifest.json');w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))),'Fresh saved625actor production exact');s=dict(pid=os.getpid(),before=norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),map=canonical,new=m['new_actors'],selected=True,saved=True,map_sha=m['map_sha256']);setattr(U,KEY,s);assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==m['built_data_sha256'];r.update(result='UNDERSTOREY_FRESH_PRODUCTION_VERIFIED',actors=625,map_sha256=m['map_sha256']);N.write(H/'fresh-production.json',r)
  elif mode=='OPEN':
'''
code=code.replace("  if mode=='OPEN':\n",fresh)
target.write_text(code)
py_compile.compile(str(target),doraise=True)
(H/'motion.py').write_text((S/'motion.py').read_text().replace('WOODLAND_REVIEW1','WOODLAND_DELIVERY1'))
capture=(S/'capture-isolated-motion.py').read_text().replace("('approach','orbit')","('close',)").replace('WOODLAND_REVIEW1_ISOLATED_','WOODLAND_DELIVERY1_').replace('WOODLAND_REVIEW1_MOTION_RESTORED','WOODLAND_DELIVERY1_MOTION_RESTORED')
(H/'capture-motion.py').write_text(capture)
v=json.loads((H/'views.json').read_text())['shrubs_top'];x,y,z=v['target']
(H/'motion-config.json').write_text(json.dumps({'close':{'first':[x-5,y+5,z+35],'last':v['position'],'aim':v['target']}},indent=2))
print('AAA92 helpers prepared and syntax checked')
