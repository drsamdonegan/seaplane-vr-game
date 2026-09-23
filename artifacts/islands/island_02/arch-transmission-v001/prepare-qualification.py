"""Qualify the single saved candidate with wide views, motion and finite ABBA timing."""
from pathlib import Path
import json
H=Path(__file__).parent
p=H/'native-pilot.py';t=p.read_text().replace('os,math,traceback','os,math,traceback,runpy')
needle=" out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id"
assert t.count(needle)==1
t=t.replace(needle,""" for group in ('COST','MOTION'):
  if mode in (group+'_STATUS',group+'_CANCEL'):
   task=s[group.lower()];assert task['run_id']==run_id
   if mode.endswith('_CANCEL') and task['active']:task['finish']('Explicit cancellation')
   return json.dumps(task['record'])
  assert not s or not s.get(group.lower(),{}).get('active')
"""+needle)
t=t.replace("   if mode.startswith('PREPARE_'):","""   if mode=='COST':
    assert s['selected']=='Original';return runpy.run_path(str(H/'cost.py'))['start'](N,s,out,run_id,observe)
   elif mode=='MOTION_START':
    assert s['selected']=='CoherentVolume01';s['motion_kind']='arch';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('PREPARE_'):""")
t=t.replace("targets=targets,selected='Original');setattr", "targets=targets,component=targets['water'],selected='Original');setattr")
needle="     for p,d in q['packages'].items():assert N.sha(N.ROOT/p)==d\n"
assert t.count(needle)==1
t=t.replace(needle,needle+"""     V.C.equal(W.graph_proof(N,U.load_asset(q['parent']))[1],q['graph'],'Fresh complete candidate graph')
     loaded=U.load_asset(q['parent']);bn={}
     for node in E.get_material_expressions(loaded):
      if node.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
       tex=node.get_editor_property('texture');bn[node.get_name()]=tex.get_path_name() if tex else None
     V.C.equal(bn,q['texture_bindings'],'Fresh explicit texture fields')
     for key,value in q['instance_parameters'].items():V.C.equal([v.export_text() for v in mat.get_editor_property(key)],value,'Fresh instance '+key)
     source=U.load_asset(original['parent']);candidate_flags={}
     for prop in ('screen_space_reflections','use_hq_forward_reflections','use_planar_forward_reflections'):
      assert loaded.get_editor_property(prop)==source.get_editor_property(prop);candidate_flags[prop]=str(loaded.get_editor_property(prop))
     source_nodes={n.get_name():n for n in E.get_material_expressions(source)}
     for node in E.get_material_expressions(loaded):
      if node.get_class().get_name()=='MaterialExpressionTransform':
       for prop in ('transform_source_type','transform_type'):assert node.get_editor_property(prop)==source_nodes[node.get_name()].get_editor_property(prop)
     N.write(out/'fresh-candidate.json',dict(result='FRESH_GRAPH_TEXTURES_PARAMETERS_TRANSFORMS_FLAGS_EXACT',signature=q['signature'],texture_bindings=bn,flags=candidate_flags,packages=q['packages']))
""")
p.write_text(t)
t=(H.with_name('water-facet-qualification-v001')/'cost.py').read_text()
t=t.replace("q=json.loads((H.with_name('water-normal-diagnosis-v001')/'WaterFacet01.json').read_text());old=json.loads((H/'pilot-inspection.json').read_text())","q=json.loads((H/'CoherentVolume01.json').read_text());old=json.loads((H.with_name('arch-delivery-v001')/'production-manifest.json').read_text())")
t=t.replace("old['material']","old['water']").replace("['float_water','arch_passage','aerial']","['inside','arch_passage','lagoon_overhead']").replace('WATER_FACET','COHERENT_VOLUME')
(H/'cost.py').write_text(t)
(H/'motion.py').write_bytes((H.with_name('arch-shader-v001')/'motion.py').read_bytes())
(H/'motion-config.json').write_text(json.dumps(dict(arch=dict(first=[-5,120,2.6],last=[5,116,2.6],aim=[18,94,-4])),indent=2)+'\n')
t=(H/'capture-candidate.py').read_text().replace('aaa172-coherent','aaa172-qualified').replace("    for name in ['CoherentVolume01']:","    for name in []:").replace("['inside','frame20','down']","['arch_passage','entrance_taxi','lagoon_overhead','shore_float','home']")
t=t.replace("'candidate-'+variant+'-'+view+'.png'","'wide-'+variant+'-'+view+'.png'").replace("'candidate-comparisons.json'","'wide-comparisons.json'").replace("'candidate-close.json'","'qualification-close.json'").replace('SIX_SETTLED_COHERENT_VOLUME_COMPARISONS','TEN_SETTLED_WIDE_VOLUME_COMPARISONS')
needle="   finally:\n    if opened:"
assert t.count(needle)==1
t=t.replace(needle,"""    await op('SELECT_CoherentVolume01','motion-select')
    import time
    motionrun=PREFIX+'-motion';out=ROOT/motionrun
    async def motion(mode):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_ARCH_TRANSMISSION1_'+mode,run_id=motionrun))
    begin=await motion('MOTION_START');assert begin['result']=='RUNNING';start=time.perf_counter();frames=[];finished=False
    try:
     await asyncio.sleep(2.5)
     while time.perf_counter()-start<15.5 and len(frames)<80:
      requested=time.perf_counter()-start
      frame=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\\x89PNG\\r\\n\\x1a\\n')
      name=f'native-{len(frames):03d}';(out/(name+'.png')).write_bytes(raw);row=dict(name=name,request_host_seconds=requested,complete_host_seconds=time.perf_counter()-start,sha256=hashlib.sha256(raw).hexdigest(),**frame);write(out/(name+'.json'),row);frames.append(row)
      await asyncio.sleep(max(0,.25-(time.perf_counter()-start-requested)))
     write(out/'capture-times.json',frames)
     while True:
      result=await motion('MOTION_STATUS')
      if result['result']!='RUNNING':finished=True;break
      assert time.perf_counter()-start<40
      await asyncio.sleep(2)
     assert result['result']=='ARCH_SHADER1_MOTION_RESTORED',result
     write(H/'motion-receipt.json',dict(result=result,frames=frames,raw=str(out)))
     print('Motion captured '+str(len(frames))+' original frames',flush=True)
    finally:
     if not finished:write(H/'motion-cancel.json',await motion('MOTION_CANCEL'))
    await op('RESTORE','motion-restore')
    costrun=PREFIX+'-cost'
    async def cost(mode):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_ARCH_TRANSMISSION1_'+mode,run_id=costrun))
    result=await cost('COST');assert result['result']=='RUNNING';finished=False
    try:
     while True:
      await asyncio.sleep(5);result=await cost('COST_STATUS')
      if result['result']!='RUNNING':finished=True;break
     write(H/'cost-receipt.json',result);assert result['result']=='COHERENT_VOLUME_ABBA_RESTORED',result
     print('Twelve ABBA profiles complete and restored',flush=True)
    finally:
     if not finished:write(H/'cost-cancel.json',await cost('COST_CANCEL'))
   finally:
    if opened:""")
(H/'capture-qualification.py').write_text(t)
t=(H.with_name('water-facet-qualification-v001')/'analyze-cost.py').read_text().replace('aaa159-facet-cost-1','aaa172-qualified-cost').replace('WATER_FACET_ABBA_RESTORED','COHERENT_VOLUME_ABBA_RESTORED')
(H/'analyze-cost.py').write_text(t)
print('Fresh qualification, wide pairs, motion and ABBA prepared.')
