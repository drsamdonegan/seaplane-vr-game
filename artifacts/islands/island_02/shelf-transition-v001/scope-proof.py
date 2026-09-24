"""Independently reconstruct the allowed six-component world difference."""
import json,copy
def verify(N,s,H):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');R=N.module('probe_production_water');E=U.MaterialEditingLibrary;actual=O.observe(U,V);expected=copy.deepcopy(s['before']);assert s['selected']=='Fairing01';g=s['group'];asset='/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial/SM_Island02_ShelfFairing01.SM_Island02_ShelfFairing01';row=expected['actors'][g['actor']]['components'][g['component']];old=U.load_asset(row['mesh']);mesh=U.load_asset(asset);row['mesh']=asset
 export=json.loads((H/'export-manifest.json').read_text());assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==export['fbx_sha256'];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert sub.get_lod_build_settings(mesh,0).export_text()==sub.get_lod_build_settings(old,0).export_text()
 for prop in ('collision_trace_flag','double_sided_geometry'):assert mesh.get_editor_property('body_setup').get_editor_property(prop)==old.get_editor_property('body_setup').get_editor_property(prop)
 for i in range(5):assert mesh.get_material(i)==old.get_material(i)
 for path,proof in json.loads((H/'materials.json').read_text()).items():assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
 q=json.loads((H/'water-inspection.json').read_text());water=json.loads((H/'water-manifest.json').read_text());sig,graph=W.graph_proof(N,U.load_asset(water['parent']));assert sig==water['graph_signature'];assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['graph_signature']
 for key in ('materials','override_materials'):expected['actors'][q['actor']]['components'][q['component']][key]=[water['material']]
 oldrows=json.loads((H.with_name('reef-clusters-v001')/'placements.json').read_text())['rows'];shifts={x['name']:x['shift_z_m'] for x in json.loads((H/'reef-adjustments.json').read_text())};max_rotation_scale_roundoff=0.;changed=0
 for group in s['reefs']:
  before=expected['actors'][group['actor']]['components'][group['component']];live=actual['actors'][group['actor']]['components'][group['component']];rows=[x for x in oldrows if x['variant']==group['variant']];assert len(rows)==len(live['instance_local_transforms'])
  for row,a,b in zip(rows,before['instance_local_transforms'],live['instance_local_transforms']):
   delta=shifts[row['name']];assert a[:2]==b[:2] and abs(b[2]-a[2]-delta*100)<1e-6;error=max(abs(x-y) for x,y in zip(a[3:],b[3:]));assert error<1e-12;max_rotation_scale_roundoff=max(max_rotation_scale_roundoff,error)
   if delta:changed+=1
   else:assert a==b
  for key in ('instance_local_transforms','instance_transforms_sha256'):before[key]=live[key]
 V.C.equal(actual,expected,'All593 actor records exact outside explicit local geometry, atlas binding and71 reef heights');assert changed==71
 r=dict(result='SHELF_FAIRING_SCOPE_VERIFIED',actors=593,terrain_mesh_bindings=1,water_material_bindings=1,reef_groups=4,changed_stone_heights=changed,all_other_observed_fields_exact=True,reef_rotation_scale_maximum_roundoff=max_rotation_scale_roundoff,terrain_material_defaults_build_collision_exact=True,original_shore_cliff_water_graphs_exact=True,source_sha256=export['source_sha256'],whole_goal_accepted=False);N.write(H/'scope-proof.json',r);return r
