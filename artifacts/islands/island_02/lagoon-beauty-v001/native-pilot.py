"""Trees, sand and local water art study; preserve accepted cliffs and physics."""
from pathlib import Path
import json,gzip,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('lagoon-shore-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_lagoon_beauty1'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');observe=lambda:O.observe(U,V);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);canonical=N.MAP;prior=json.loads((P/'study-manifest.json').read_text());s=getattr(U,KEY,None);content=N.ROOT/'unreal/SeaplaneVR/Content';light=runpy.run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state']
 def clean():
  assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  dirty={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert dirty<=({s['active_map']} if s and s['applied'] else set()),dirty
 def verify():
  assert s and s['pid']==os.getpid() and ed.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current beauty world exact');V.C.equal(light(U,s['sun_component']),s['sun_before'],'Accepted sunlight unchanged');clean()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['pid']==os.getpid() and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Motion callback active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='OPEN':
   N.clean_world();assert not s;before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before beauty')
   for k,d in prior['retained_packages'].items():assert N.sha(content/k)==d,k
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Accepted LagoonShore01 exact')
   sun=next(a for a in after['actors'].values() if a['label']=='Sun');sc=next(k for k,c in sun['components'].items() if c['class'].endswith('.DirectionalLightComponent'));s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=prior['map'],applied=False,sun_component=sc,sun_before=light(U,sc));setattr(U,KEY,s);verify();(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'sun-before.json',s['sun_before']);r.update(result='LAGOON_BEAUTY1_CURRENT_MAP_OPENED',map=prior['map'])
  elif mode=='RECOVER_PREPARE':
   assert s and not s['applied'];V.C.equal(observe(),s['before'],'Failed preparation never changed world');V.C.equal(light(U,s['sun_component']),s['sun_before'],'Sun unchanged')
   owned='/Game/SeaplaneVR/Islands/Island02/LagoonBeauty_V1Trial/M_Water';dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert dirty==[owned],dirty
   assert not (content/(owned[6:]+'.uasset')).exists();asset=U.load_asset(owned);assert asset;N.write(out/'inspected-owned-unsaved.json',dict(asset=asset.get_path_name(),dirty=dirty,world_unchanged=True));assert U.EditorAssetLibrary.delete_asset(owned);clean();r.update(result='LAGOON_BEAUTY1_UNASSIGNED_UNSAVED_MATERIAL_DISCARDED')
  else:
   verify();N.MAP=s['active_map']
   if mode=='INSPECT':
    assert not s['applied'];bindings=[];materials={}
    for ak,a in s['before']['actors'].items():
     if not(a['label'].startswith('Island02_Canopy_') or a['label'] in ('GEN_Sea','Island02_Continuous69_Diagnostic')):continue
     for ck,c in a['components'].items():
      for i,m in enumerate(c.get('materials',[])):
       role='water' if a['label']=='GEN_Sea' else 'sand' if a['label']=='Island02_Continuous69_Diagnostic' and i in (1,3) else 'leaf' if ('IndividualLeaves' in m or 'LeafClusters' in m) else None
       if not role:continue
       bindings.append(dict(actor=ak,component=ck,label=a['label'],slot=i,role=role,material=m))
       if m in materials:continue
       mat=U.load_asset(m);parent=mat.get_editor_property('parent') if isinstance(mat,U.MaterialInstanceConstant) else mat;sig,g=W.graph_proof(N,parent)
       params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mat,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mat)} for kind in ('scalar','vector','texture')} if parent!=mat else None
       extra={prop:dict(node=R.encode(E.get_material_property_input_node(parent,getattr(U.MaterialProperty,prop))),output=E.get_material_property_input_node_output_name(parent,getattr(U.MaterialProperty,prop))) for prop in ('MP_OPACITY_MASK','MP_SUBSURFACE_COLOR')}
       materials[m]=dict(role=role,material=m,parent=parent.get_path_name(),signature=sig,graph=g,parameters=params,extra_outputs=extra,extra_settings={k:R.encode(parent.get_editor_property(k)) for k in ('two_sided','shading_model','opacity_mask_clip_value')})
    N.write(H/'inspection.json',dict(bindings=bindings,materials=materials));r.update(result='LAGOON_BEAUTY1_MATERIALS_INSPECTED',materials=len(materials),bindings=len(bindings))
   elif mode=='MOTION_START':
    helper=H/'motion.py';(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
    if mode=='VIEW_HOME':r.update(W.home_view(N,out))
    else:
     p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(dict(beach_detail=dict(position=[12,234,1.8],target=[-5,243,1]),canopy_detail=dict(position=[77,196,72],target=[65,224,48]),shore_close=dict(position=[38,164,2.6],target=[60,171,-2])));p['review_cameras_local_m']=views
     name=dict(VIEW_CLOSE='shore_close',VIEW_ARCH='arch_passage',VIEW_JETTY='jetty_float_height',VIEW_BEACH='beach_to_water',VIEW_OVERHEAD='lagoon_overhead',VIEW_WHOLE='whole_island',VIEW_CANOPY='canopy_detail',VIEW_SAND='beach_detail')[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode in ('PREPARE','APPLY','REVISE','REFINE_DETAIL','SAVE','REOPEN','RESTORE'):
    helper=H/'material-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out,prior))
   elif mode=='CLOSE':
    assert not s['applied'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical after beauty');setattr(U,KEY,None);r.update(result='LAGOON_BEAUTY1_CANONICAL_RESTORED')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
