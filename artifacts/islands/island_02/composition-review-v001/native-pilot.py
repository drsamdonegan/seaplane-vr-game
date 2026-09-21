"""Fresh integrated visual survey and scene inspection before composition changes."""
from pathlib import Path
import json,gzip,re,os,traceback,copy,runpy
H=Path(__file__).parent;P=H.with_name('beach-stone-delivery-v001');KEY='_island02_composition_review1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa102-composition-review-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();w=observe()
  if s.get('preview',False):
   groups={}
   for row in read(H/'ledge-selection.json')['placements']:groups.setdefault(row['component'],set()).add(row['index'])
   for actor,a in w['actors'].items():
    for cp,c in a['components'].items():
     if cp not in groups:continue
     old=s['before']['actors'][actor]['components'][cp]
     for i,(actual,before) in enumerate(zip(c['instance_local_transforms'],old['instance_local_transforms'])):
      expected=before[:7]+[v*.55 for v in before[7:]] if i in groups[cp] else before
      if s.get('fitted') and i in groups[cp]:expected[2]-=next(row['contact_sink_m']*100 for row in read(H/'source-manifest.json')['placements'] if row['component']==cp and row['index']==i)
      assert len(actual)==len(expected) and max(abs(x-y) for x,y in zip(actual,expected))<1e-10,(cp,i)
     for key in ('instance_local_transforms','instance_transforms_sha256'):c[key]=old[key]
  V.C.equal(w,s['before'],'Only selected23 cliffside tree scales in diagnostic');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def select(enabled):
  manifest=read(H/'source-manifest.json');assert N.sha(Path(manifest['source']))==manifest['source_sha256'];assert N.sha(H/'preview-recipe.json')==manifest['recipe_sha256']
  # Reconstruct each phase from saved matrices: repeated decomposition/recomposition
  # introduces sub-epsilon quaternion differences that invalidate exact world hashes.
  assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(preview=False,fitted=False,selected=False);verify()
  if not enabled:s['after']=observe();return
  for row in manifest['placements']:
   c=U.find_object(None,row['component']);assert c.static_mesh.get_path_name()==row['mesh'] and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
   old=next(a for a in s['before']['actors'].values() if row['component'] in a['components'])['components'][row['component']]['instance_local_transforms'][row['index']]
   t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(old[0],old[1],old[2]-(row['contact_sink_m']*100 if enabled else 0));t.scale3d=U.Vector(*([v*.55 for v in old[7:]] if enabled else old[7:]));assert c.update_instance_transform(row['index'],t,False,True,True)
  s.update(preview=enabled,fitted=enabled,selected=enabled);verify();s['after']=observe()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Full saved world exact');s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(w).encode(),mtime=0));r.update(result='COMPOSITION_BASELINE_INSPECTED',actors=len(w['actors']));N.write(H/'inspection.json',r)
  else:
   assert s;verify()
   if mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name))
   elif mode=='INSPECT_FOLIAGE':
    groups=[];materials={};W=N.module('new_island_water_native');E=U.MaterialEditingLibrary
    for actor,a in s['before']['actors'].items():
     if not a['label'].startswith(('Island02_Canopy_','Island02_Understorey','Island02_BeachGrass_')):continue
     for cp,row in a['components'].items():
      if not row.get('mesh'):continue
      c=U.find_object(None,cp);poses=[]
      for i in range(c.get_instance_count()):
       t=c.get_instance_transform(i,world_space=True);poses.append(dict(index=i,location=N.xyz(t.translation),scale=N.xyz(t.scale3d),rotation=[float(t.rotation.x),float(t.rotation.y),float(t.rotation.z),float(t.rotation.w)]))
      groups.append(dict(actor=actor,label=a['label'],component=cp,mesh=row['mesh'],materials=row['materials'],poses=poses,collision=str(c.get_collision_enabled())))
      for path in row['materials']:
       if path in materials:continue
       asset=U.load_asset(path);parent=asset.get_editor_property('parent') if isinstance(asset,U.MaterialInstanceConstant) else asset;sig,graph=W.graph_proof(N,parent);materials[path]=dict(parent=parent.get_path_name(),signature=sig,graph=graph)
    N.write(H/'foliage-inspection.json',dict(groups=groups,materials=materials));r.update(result='FOLIAGE_GROUPS_INSPECTED',groups=len(groups),instances=sum(len(g['poses']) for g in groups),materials=len(materials))
   elif mode=='INSPECT_ROOT_SURFACES':
    actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();terrain=next(a for a in actors if a.get_actor_label()=='Island02_Continuous69_Diagnostic');ignore=[a for a in actors if a!=terrain];probe=N.module('probe_journey_spawn');p=read(H.with_name('massing-v035')/'runtime-config.json');rows=[]
    for g in read(H/'foliage-inspection.json')['groups']:
     if 'broadleaf' not in g['label']:continue
     for pose in g['poses']:
      wx,wy,wz=pose['location'];dx=(wx-234000)/100;dy=(wy-312000)/100;x=.8*dx-.6*dy;y=.6*dx+.8*dy;z=wz/100
      if not (95<y<255 and abs(x)<110 and z>8):continue
      def ray(start,end):return probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,start),N.local_world(p,end),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
      rows.append(dict(group=g['label'],component=g['component'],index=pose['index'],local=[x,y,z],vertical=ray([x,y,150],[x,y,-10]),radial=ray([0,170,z],[x*1.1,170+(y-170)*1.1,z])))
    N.write(H/'root-surfaces.json',dict(result='INNER_MATURE_TREE_SURFACES_INSPECTED',rows=rows));r.update(result='INNER_MATURE_TREE_SURFACES_INSPECTED',trees=len(rows))
   elif mode=='INSPECT_LEDGE_CONTEXT':
    import math
    actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();terrain=next(a for a in actors if a.get_actor_label()=='Island02_Continuous69_Diagnostic');ignore=[a for a in actors if a!=terrain];probe=N.module('probe_journey_spawn');p=read(H.with_name('massing-v035')/'runtime-config.json');rows=[]
    for row in read(H/'root-surfaces.json')['rows']:
     x,y,z=row['local'];q=row['radial']
     if not q['blocking_hit']:continue
     root=N.xyz(N.local_world(p,[x,y,z]));gap=math.dist(root,q['impact_point_cm'])/100
     if gap>3:continue
     length=math.hypot(x,y-170);dx=x/length;dy=(y-170)/length;heights=[]
     for distance in (6,12):
      hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x+dx*distance,y+dy*distance,150]),N.local_world(p,[x+dx*distance,y+dy*distance,-10]),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));heights.append(hit['impact_point_cm'][2]/100 if hit['blocking_hit'] else None)
     rows.append(dict(group=row['group'],component=row['component'],index=row['index'],local=row['local'],radial_gap_m=gap,outward_ground_heights=heights,root_normal_z=row['vertical']['impact_normal'][2]))
    N.write(H/'ledge-context.json',dict(result='NEAR_FACE_LEDGE_CONTEXT_INSPECTED',rows=rows));r.update(result='NEAR_FACE_LEDGE_CONTEXT_INSPECTED',trees=len(rows))
   elif mode=='PREVIEW_STUNTED':
    assert not s.get('preview',False);rows=read(H/'ledge-selection.json')['placements'];assert len(rows)==23;s['preview']=True
    for row in rows:
     c=U.find_object(None,row['component']);assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION;t=c.get_instance_transform(row['index'],True);t.scale3d=U.Vector(*[v*.55 for v in N.xyz(t.scale3d)]);assert c.update_instance_transform(row['index'],t,True,True,True)
    r.update(result='STUNTED_LEDGE_COMPOSITION_DIAGNOSTIC',trees=23,scale_factor=.55,scope='Unsaved visual prototype; source and footprint validation pending. No assets saved.')
   elif mode=='SELECT_FITTED':
    select(True);r.update(result='SOURCE_VALIDATED_CLIFFSIDE_GROWTH_PREVIEW',trees=23,corrected_contacts=3);N.write(H/'native-candidate.json',dict(r,source_manifest_sha256=N.sha(H/'source-manifest.json')))
   elif mode=='DIAGNOSE_ROUNDTRIP':
    current=observe();rows=[]
    for row in read(H/'source-manifest.json')['placements']:
     a=next(a for a in s['before']['actors'] if row['component'] in s['before']['actors'][a]['components']);old=s['before']['actors'][a]['components'][row['component']]['instance_local_transforms'][row['index']];expected=old[:7]+[v*.55 for v in old[7:]];expected[2]-=row['contact_sink_m']*100;actual=current['actors'][a]['components'][row['component']]['instance_local_transforms'][row['index']];rows.append(dict(component=row['component'],index=row['index'],deltas=[x-y for x,y in zip(actual,expected)]))
    N.write(H/'roundtrip-diagnosis.json',dict(rows=rows,maximum_absolute_delta=max(abs(x) for row in rows for x in row['deltas'])));r.update(result='ROUNDTRIP_DIAGNOSED')
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START_WALL':
    assert s.get('fitted');s['motion_kind']='wall';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='EXPORT_PREVIEW_RECIPE':
    assert s.get('preview',False);rows=[]
    for row in read(H/'ledge-selection.json')['placements']:
     c=U.find_object(None,row['component']);t=c.get_instance_transform(row['index'],True);rot=t.rotation.rotator();assert abs(rot.pitch)<1e-6 and abs(rot.roll)<1e-6;assert c.get_editor_property('num_custom_data_floats')==2;data=list(c.get_editor_property('per_instance_sm_custom_data'));suffix=row['group'].split('_broadleaf_')[-1];letter,number=suffix.split('_');variant='Crown_'+('R' if letter=='rim' else letter.upper())+number;original=next(a for a in s['before']['actors'].values() if a['label']==row['group'])['components'][row['component']]['instance_local_transforms'][row['index']]
     rows.append(dict(row,variant=variant,mesh=c.static_mesh.get_path_name(),yaw_deg=float(rot.yaw)+36.86989764584402,scale_before=original[7:],scale_after=N.xyz(t.scale3d),root_width_delta=data[row['index']*2],root_depth_local_cm=data[row['index']*2+1]))
    N.write(H/'preview-recipe.json',dict(result='STUNTED23_VISUAL_RECIPE_EXPORTED',scale_factor=.55,placements=rows,scope='Actual native unsaved preview. Blender source/footprint validation required before promotion.'));r.update(result='STUNTED23_VISUAL_RECIPE_EXPORTED',trees=len(rows))
   elif mode=='RESTORE':
    assert s.get('preview',False);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['preview']=False;verify();r.update(result='COMPOSITION_PRODUCTION_RESTORED')
   elif mode=='CLOSE':
    if s.get('preview',False):
     assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['preview']=False
    verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COMPOSITION_SURVEY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
