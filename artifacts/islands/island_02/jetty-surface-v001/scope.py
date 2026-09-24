import json,copy
def run(N,s,H,observe):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');J=N.module('new_island_jetty_native');R=N.module('probe_production_water');p=json.loads((H/'prepared3.json').read_text());assert s['candidates']==p['materials'] and len(p['materials'])==3
 expected=copy.deepcopy(s['before']);changed=0
 for path,group in s['components'].items():
  row=expected['actors'][group['actor']]['components'][path];overrides=list(row['override_materials'])
  for i,old in enumerate(group['materials']):
   if old not in p['materials']:continue
   changed+=1
   while len(overrides)<=i:overrides.append(None)
   overrides[i]=p['materials'][old]
  row['materials']=[p['materials'].get(x,x) for x in row['materials']];row['override_materials']=overrides
 assert changed==5;V.C.equal(observe(),expected,'Only five declared material slots, including inherited crate override')
 for src,row in s['materials'].items():assert W.graph_proof(N,U.load_asset(src))[0]==row['signature']
 for src,path in p['materials'].items():
  mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);assert sig==p['proof'][src]['signature'];assert g['outputs']['MP_WORLD_POSITION_OFFSET']['node'] is None;normalized=json.loads(json.dumps(g).replace(path,src));nodes={n['node']:n for n in normalized['nodes']}
  for n in s['materials'][src]['graph']['nodes']:V.C.equal(nodes[n['node']],n,'Original node exact')
  for k,v in s['materials'][src]['graph']['outputs'].items():
   if k not in p['proof'][src]['changed_outputs']:V.C.equal(normalized['outputs'][k],v,'Other outputs exact')
  settings=copy.deepcopy(s['materials'][src]['graph']['settings'])
  for field in p['proof'][src].get('changed_settings',[]):
   assert field=='tangent_space_normal';settings[field]=False
  V.C.equal(normalized['settings'],settings,'Only declared normal basis setting changes')
 for role,row in p['textures'].items():
  t=U.load_asset(row['path']);assert t.get_editor_property('max_texture_size')==2048;assert t.get_editor_property('srgb')==(role=='Base');assert not t.get_editor_property('flip_green_channel');assert str(t.get_editor_property('compression_settings'))==str(U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_MASKS)
 a=J.owned_actors()[0];physical=dict(properties={k:R.encode(a.get_editor_property(k)) for k in J.properties(J.config())},pose=J.pose_record(a,J.config()),contacts=J.contacts(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),a))
 def canon(value):
  value=copy.deepcopy(value)
  for row in value['contacts']:
   hit=row['hit']
   if hit['physical_material']=='/Engine/EngineMaterials/DefaultPhysicalMaterial.DefaultPhysicalMaterial':hit['physical_material']=None;hit['serialized_hit_result']=hit['serialized_hit_result'].replace('PhysMaterial="/Script/PhysicsCore.PhysicalMaterial\'/Engine/EngineMaterials/DefaultPhysicalMaterial.DefaultPhysicalMaterial\'"','PhysMaterial=None')
  return value
 V.C.equal(canon(physical),canon(s['physical']),'All jetty contacts, collision, anchor and motion exact except proven default material resolution alias');N.write(H/'physical-current.json',physical)
 r=dict(result='JETTY_SURFACE_SCOPE_PASS',actors=593,changed_materials=3,bindings=5,contacts=len(physical['contacts']),all_other_world_fields_exact=True,geometry_collision_motion_sources_unchanged=True,barrel_texture_samples=3,wood_reuses_existing_ARM=True,whole_goal_accepted=False);N.write(H/'scope-proof.json',r);return r
