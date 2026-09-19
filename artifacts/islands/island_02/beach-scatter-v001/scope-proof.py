"""Verify protected world fields and the refreshed cube-only water copy."""
import json,copy,gzip
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water');F=N.module('place_foliage_rollout');O=N.module('assign_production_cockpit');world=O.observe(U,V);expected=copy.deepcopy(s['before']);facts=json.loads((H/'inspection.json').read_text());source=json.loads((H/'source-manifest.json').read_text());placements=json.loads((H/'placements.json').read_text())['rows'];assert N.sha(H/'placements.json')==source['placements_sha256'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion();errors={}
 mat=json.loads((H/'material-proof3.json').read_text());assert W.graph_proof(N,U.load_asset(mat['material']))[0]==mat['signature']
 for row in facts['rows']:
  if 'pebble_' not in row['label']:continue
  c=U.find_object(None,row['component']);target=expected['actors'][row['actor']]['components'][row['component']];actual=world['actors'][row['actor']]['components'][row['component']];subset=[r for r in placements if r['variant']==row['label'][-1]]
  intended=[U.Transform(N.local_world(p,r['position_m']),(wq*U.Quat(*r['quaternion_xyzw'])).rotator(),U.Vector(*r['scale'])) for r in subset]
  errors[row['label']]=N.module('place_groundcover').verify_generated_poses(actual['instance_local_transforms'],[F.observed_pose(t) for t in intended]);assert actual['instance_count']==len(subset)
  for k in ['instance_count','instance_local_transforms','instance_transforms_sha256']:target[k]=actual[k]
  target['materials']=target['override_materials']=[mat['material']]
  assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
 for path,row in facts['materials'].items():assert W.graph_proof(N,U.load_asset(path))[0]==row['signature']
 def norm(g):return json.loads(json.dumps(g).replace(g['material'],'MATERIAL'))
 water=None
 if s.get('water'):
  w=s['water'];sig0,g0=W.graph_proof(N,U.load_asset(w['parent']));sig1,g1=W.graph_proof(N,U.load_asset(w['candidate_parent']));a,b=norm(g0),norm(g1);oldcube='/Game/SeaplaneVR/Islands/Island02/LeafShade_V1Trial/T_LagoonReflection03.T_LagoonReflection03'
  assert U.find_object(None,w['candidate_parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==w['cube'];assert U.find_object(None,w['parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==oldcube
  assert a==json.loads(json.dumps(b).replace(w['cube'],oldcube));params={}
  for kind in ('scalar','vector','texture'):
   pair=[]
   for path in (w['original'],w['candidate']):
    asset=U.load_asset(path);names=getattr(E,'get_'+kind+'_parameter_names')(asset);getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');pair.append({str(n):R.encode(getter(asset,n)) for n in names})
   V.C.equal(*pair,'Unchanged water '+kind+' parameters');params[kind]=pair[0]
  c=U.find_object(None,w['component']);target=expected['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];target['materials']=target['override_materials']=[w['candidate']];water=dict(original_graph=sig0,candidate_graph=sig1,cube_only=True,parameters=params)
 V.C.equal(world,expected,'Full current world; four pebble groups and one optional cube-only water binding');assert not any(isinstance(a,U.SceneCaptureCube) for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
 proof=dict(result='BEACH_SCATTER1_SCOPE_VERIFIED',actors=len(world['actors']),pebbles=len(placements),pose_errors=errors,water=water,original_materials_exact=True,scope='Source/native poses within float HISM precision; no collision. Enumerated water graph fields plus explicit TextureObject pointer and parameter readback, not exhaustive hidden properties. Other observed world data exact.')
 N.write(H/'scope-proof.json',proof);return proof
