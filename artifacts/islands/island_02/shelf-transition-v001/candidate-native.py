"""Small serial Unreal operations for the bounded shelf fairing trial."""
from pathlib import Path
import json,copy,runpy,gzip
DEST='/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial'
def run(N,s,H,mode,out,observe,verify):
 U=N.U;R=N.module('probe_production_water');F=N.module('place_foliage_rollout');V=N.module('make_navigation_scene');E=U.MaterialEditingLibrary;water=runpy.run_path(str(H/'water-native.py'));c=U.find_object(None,s['group']['component']);export=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+export['mesh'];r={}
 if mode=='INSPECT_FAIRING':
  r.update(result='SHELF_FAIRING_DEPENDENCIES_INSPECTED',water=water['inspect'](N,s),terrain_build=R.encode(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_build_settings(c.static_mesh,0)),instance_api=U.InstancedStaticMeshComponent.update_instance_transform.__doc__)
  groups=[]
  for ak,a in s['before']['actors'].items():
   if a['label'].startswith('Island02_ReefShelf_'):
    rc=F.live_hism(U.find_object(None,ak));groups.append(dict(actor=ak,component=rc.get_path_name(),variant=a['label'][-1],count=rc.get_instance_count(),mesh=rc.static_mesh.get_path_name()))
  assert len(groups)==4 and sum(g['count'] for g in groups)==599;s['reefs']=groups;N.write(H/'reef-groups.json',groups);r['reefs']=groups
 elif mode=='IMPORT_FAIRING':
  assert s['selected']=='Original' and not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(export['fbx']))==export['fbx_sha256'];old=c.static_mesh;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');I.FBX=export['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
  mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==export['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));body=mesh.get_editor_property('body_setup');oldbody=old.get_editor_property('body_setup')
  for key in ['collision_trace_flag','double_sided_geometry']:body.set_editor_property(key,oldbody.get_editor_property(key))
  # Preserve inherited mesh defaults as well as component overrides.
  for i in range(5):mesh.set_material(i,old.get_material(i))
  U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',export['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
  r.update(result='SHELF_FAIRING_MESH_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),build_settings=R.encode(sub.get_lod_build_settings(mesh,0)),body={k:R.encode(body.get_editor_property(k)) for k in ['collision_trace_flag','double_sided_geometry']});N.write(H/'native-import.json',r)
 elif mode in ('DUMP_CANDIDATE','DUMP_COLORS'):r.update(runpy.run_path(str(H/'dump-native.py'))['run'](N,s,H,mode,out,verify))
 elif mode=='PREPARE_WATER':r.update(water['prepare'](N,s,out))
 elif mode in ('APPLY_FAIRING','RESTORE_FAIRING'):
  candidate=mode=='APPLY_FAIRING';assert s['selected']==('Original' if candidate else 'Fairing01')
  if not candidate:
   assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['before'],'Exact original map reloaded');s.update(after=copy.deepcopy(s['before']),selected='Original');verify();return dict(result='SHELF_FAIRING_ORIGINAL_RESTORED_FROM_DISK',actors=593)
  if candidate:
   assert json.loads((H/'native-fidelity-review.json').read_text())['result']=='SHELF_FAIRING1_NATIVE_FIDELITY_PASS';assert json.loads((H/'color-fidelity.json').read_text())['result']=='SHELF_FAIRING1_RENDER_COLORS_PASS'
  expected=copy.deepcopy(s['before']);base=expected['actors'][s['group']['actor']]['components'][s['group']['component']];c.get_owner().modify();c.modify();assert c.set_static_mesh(U.load_asset(asset if candidate else base['mesh']));base['mesh']=c.static_mesh.get_path_name();water['select'](N,s,candidate,expected)
  original=json.loads((H.with_name('reef-clusters-v001')/'placements.json').read_text())['rows'];target=json.loads((H/'placements.json').read_text())['rows'];shifts={row['name']:row['shift_z_m'] for row in json.loads((H/'reef-adjustments.json').read_text())};s.setdefault('original_poses',{});errors={};p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion()
  for group in s['reefs']:
   rc=U.find_object(None,group['component']);variant=group['variant'];oldrows=[row for row in original if row['variant']==variant];rows=[row for row in (target if candidate else original) if row['variant']==variant];assert len(rows)==rc.get_instance_count();rc.get_owner().modify();rc.modify()
   for i,row in enumerate(oldrows):
    delta=shifts[row['name']]
    if not delta:continue
    key=(variant,i)
    if candidate:
     tr=rc.get_instance_transform(i,False);s['original_poses'][key]=tr;t=tr.get_editor_property('translation');new=rc.get_instance_transform(i,False);new.set_editor_property('translation',U.Vector(t.x,t.y,t.z+delta*100))
    else:new=s['original_poses'][key]
    assert rc.update_instance_transform(i,new,False,True,True)
   poses=[U.Transform(N.local_world(p,x['position_m']),(wq*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale'])) for x in rows]
   errors[variant]=N.module('place_groundcover').verify_generated_poses([F.observed_pose(rc.get_instance_transform(i,True)) for i in range(rc.get_instance_count())],[F.observed_pose(t) for t in poses]);assert rc.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
  actual=observe()
  for group in s['reefs']:
   row=expected['actors'][group['actor']]['components'][group['component']];live=actual['actors'][group['actor']]['components'][group['component']]
   for key in ('instance_local_transforms','instance_transforms_sha256'):row[key]=live[key]
  V.C.equal(actual,expected,'Only imported terrain, dependent water and measured stone vertical shifts')
  if not candidate:V.C.equal(actual,s['before'],'Exact restored world')
  s.update(after=expected,selected='Fairing01' if candidate else 'Original');r.update(result='SHELF_FAIRING_SELECTED',selected=s['selected'],stone_pose_errors=errors,actors=593)
  if candidate:(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0));N.write(H/'apply-proof.json',r)
 else:raise ValueError(mode)
 verify();return r
