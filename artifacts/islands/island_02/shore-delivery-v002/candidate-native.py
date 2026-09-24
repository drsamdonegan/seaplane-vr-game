"""Serial, isolated shoreline transfer and independent scope checks."""
from pathlib import Path
import json,copy,gzip,runpy,math,re
def Norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
DEST='/Game/SeaplaneVR/Islands/Island02/ShoreDistance_V1Trial'

def scope(N,s,H,actual,require_tag=True):
 U=N.U;V=N.module('make_navigation_scene');expected=copy.deepcopy(s['before']);g=s['group'];exp=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+exp['mesh']);old=U.load_asset(g['mesh']);row=expected['actors'][g['actor']]['components'][g['component']];row['mesh']=mesh.get_path_name();sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 assert sub.get_lod_build_settings(mesh,0).export_text()==sub.get_lod_build_settings(old,0).export_text()
 for k in ('collision_trace_flag','double_sided_geometry'):assert mesh.get_editor_property('body_setup').get_editor_property(k)==old.get_editor_property('body_setup').get_editor_property(k)
 for i in range(5):assert mesh.get_material(i)==old.get_material(i)
 if require_tag:assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==exp['fbx_sha256']
 q=json.loads((H/'water-inspection.json').read_text());w=json.loads((H/'water-manifest.json').read_text());W=N.module('new_island_water_native');assert W.graph_proof(N,U.load_asset(w['parent']))[0]==w['graph_signature']
 bindings=lambda m:{n.get_name():n.get_editor_property('texture').get_path_name() for n in U.MaterialEditingLibrary.get_material_expressions(m) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')}
 assert bindings(U.load_asset(w['parent']))=={k:(w['texture'] if v==q['texture'] else v) for k,v in bindings(U.load_asset(q['parent'])).items()}
 for k in ('materials','override_materials'):expected['actors'][q['actor']]['components'][q['component']][k]=[w['material']]
 m=json.loads((H/'depth-balance-manifest.json').read_text())
 for slot,record in [(1,m['records'][0]),(3,m['records'][0]),(4,m['records'][1])]:
  for k in ('materials','override_materials'):expected['actors'][g['actor']]['components'][g['component']][k][slot]=record['candidate']
 changed=0;roundoff=0.;height_error=0.
 for group in json.loads((H/'stone-mapping.json').read_text()):
  base=expected['actors'][group['actor']]['components'][group['component']];live=actual['actors'][group['actor']]['components'][group['component']]
  for row,a,b in zip(group['rows'],base['instance_local_transforms'],live['instance_local_transforms']):
   delta=row['shift_z_m'];assert a[:2]==b[:2];err=abs(b[2]-a[2]-delta*100);assert err<1e-5;rot=max(abs(x-y) for x,y in zip(a[3:],b[3:]));assert rot<1e-12;roundoff=max(roundoff,rot);height_error=max(height_error,err)
   if delta:changed+=1
   else:assert a==b
  for k in ('instance_local_transforms','instance_transforms_sha256'):base[k]=live[k]
 assert changed==json.loads((H/'source-manifest.json').read_text())['moved_stones'];V.C.equal(Norm(actual),Norm(expected),'Terrain mesh, water atlas material and measured stone Z shifts only')
 r=dict(result='SHORELINE_FORM1_SCOPE_VERIFIED',actors=625,changed_stone_heights=changed,maximum_stone_height_error_cm=height_error,rotation_scale_maximum_roundoff=roundoff,all_other_observed_fields_exact=True,terrain_defaults_build_collision_exact=True,whole_goal_accepted=False);N.write(H/'scope-proof.json',r);return expected,r

def run(N,s,H,mode,out,observe,verify):
 U=N.U;R=N.module('probe_production_water');V=N.module('make_navigation_scene');c=U.find_object(None,s['terrain']);export=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+export['mesh'];water=runpy.run_path(str(H/'water-native.py'));r={}
 if mode=='INSPECT_TRANSFER':
  ak=next(k for k,a in s['before']['actors'].items() if s['terrain'] in a['components']);s['group']=dict(actor=ak,component=s['terrain'],mesh=c.static_mesh.get_path_name());N.write(H/'group.json',s['group']);p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());source=json.loads((H/'stone-before.json').read_text());adjust={row['name']:row for row in json.loads((H/'stone-adjustments.json').read_text())};groups=[];used=set();max_error=0.
  paths=json.loads((H.with_name('shore-contact-v002')/'groups.json').read_text())+json.loads((H.with_name('shelf-transition-v001')/'reef-groups.json').read_text())
  for group in paths:
   rc=U.find_object(None,group['component']);assert rc and rc.get_instance_count()==group['count'];assert rc.get_world_transform().translation==U.Vector(0,0,0);assert rc.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
   dry='C_118.' in group['component'] or 'C_119.' in group['component'] or 'C_120.' in group['component'] or 'C_121.' in group['component'];pool={name:q for name,q in source.items() if name.startswith('Island02_BeachScatter_')==dry and q['mesh_name'].endswith('_'+group['variant'])};rows=[]
   assert len(pool)==group['count']
   native={name:N.local_world(p,[q['position'][0],-q['position'][1],q['position'][2]]) for name,q in pool.items()}
   for i in range(rc.get_instance_count()):
    t=rc.get_instance_transform(i,True).translation;name=min(native,key=lambda name:(native[name]-t).length());err=(native[name]-t).length();assert err<.02 and name not in used,(name,err);used.add(name);max_error=max(max_error,err);rows.append(dict(index=i,name=name,shift_z_m=adjust[name]['shift_z_m'],source_match_error_cm=err))
   groups.append(dict(actor=group['actor'],component=group['component'],count=group['count'],mesh=rc.static_mesh.get_path_name(),rows=rows))
  assert len(used)==2454;N.write(H/'stone-mapping.json',groups);r.update(result='SHORELINE_FORM1_TRANSFER_INSPECTED',water=water['inspect'](N,s),stone_groups=8,stones=2454,maximum_source_pose_match_error_cm=max_error,terrain_build=R.encode(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_build_settings(c.static_mesh,0)))
 elif mode=='IMPORT':
  assert s['selected']=='Original' and not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(export['fbx']))==export['fbx_sha256'];old=c.static_mesh;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');I.FBX=export['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
  mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==export['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
  for key in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(key,old.get_editor_property('body_setup').get_editor_property(key))
  for i in range(5):mesh.set_material(i,old.get_material(i))
  U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',export['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r.update(result='SHORELINE_FORM1_MESH_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0));N.write(H/'native-import.json',r)
 elif mode in ('DUMP_CANDIDATE','DUMP_COLORS'):r.update(runpy.run_path(str(H/'dump-native.py'))['run'](N,s,H,mode,out,verify))
 elif mode=='PREPARE_WATER':r.update(water['prepare'](N,s,out))
 elif mode=='APPLY':
  assert s['selected']=='Original';assert json.loads((H/'native-fidelity-review.json').read_text())['result']=='SHORELINE_FORM1_NATIVE_FIDELITY_PASS';assert json.loads((H/'color-fidelity.json').read_text())['result']=='SHORELINE_FORM1_RENDER_COLORS_PASS';c.get_owner().modify();c.modify();assert c.set_static_mesh(U.load_asset(asset));water['select'](N,s,True,copy.deepcopy(s['before']))
  for group in json.loads((H/'stone-mapping.json').read_text()):
   rc=U.find_object(None,group['component']);rc.get_owner().modify();rc.modify()
   for row in group['rows']:
    if not row['shift_z_m']:continue
    tr=rc.get_instance_transform(row['index'],False);t=tr.translation;tr.translation=U.Vector(t.x,t.y,t.z+row['shift_z_m']*100);assert rc.update_instance_transform(row['index'],tr,False,True,True)
  m=json.loads((H/'depth-balance-manifest.json').read_text())
  for slot,record in [(1,m['records'][0]),(3,m['records'][0]),(4,m['records'][1])]:
   mi=U.load_asset(record['candidate']);assert water['parameters'](U,R,mi)==record['after'];c.set_material(slot,mi)
  actual=observe();expected,r=scope(N,s,H,actual);s.update(after=expected,selected='ShoreGrade01');(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0));N.write(H/'apply-proof.json',r)
 elif mode=='RESTORE':
  assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(Norm(observe()),Norm(s['before']),'Exact original map reloaded');s.update(after=copy.deepcopy(s['before']),selected='Original');r.update(result='SHORELINE_FORM1_ORIGINAL_RESTORED')
 elif mode=='SCOPE_PROOF':
  if s['selected']=='Original':r.update(result='SHORELINE_FORM1_ORIGINAL_SCOPE_EXACT')
  else:expected,r=scope(N,s,H,observe())
 else:raise ValueError(mode)
 verify();return r
