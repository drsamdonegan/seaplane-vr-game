import json,copy

def run(N,s,H,observe):
 U=N.U;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');p=json.loads((H/'prepared2.json').read_text());assert s['candidates']==p['materials'] and len(p['materials'])==1
 expected=copy.deepcopy(s['before']);changed=0
 for path,g in s['components'].items():
  row=expected['actors'][g['actor']]['components'][path];overrides=list(row['override_materials'])
  for i,old in enumerate(g['materials']):
   if old not in p['materials']:continue
   changed+=1
   while len(overrides)<=i:overrides.append(None)
   overrides[i]=p['materials'][old]
  row['materials']=[p['materials'].get(x,x) for x in row['materials']];row['override_materials']=overrides
 assert changed==1;V.C.equal(observe(),expected,'Only the single camp canvas binding differs')
 for src,row in s['materials'].items():assert W.graph_proof(N,U.load_asset(src))[0]==row['signature']
 for src,path in p['materials'].items():
  sig,g=W.graph_proof(N,U.load_asset(path));assert sig==p['proof'][src]['signature'];expected=copy.deepcopy(s['materials'][src]['graph'])
  for n in expected['nodes']:
   props=p['proof'][src]['changed_node_properties'].get(n['node'].split(':')[-1],{});n['properties'].update(props)
  V.C.equal(json.loads(json.dumps(g).replace(path,src)),expected,'Only declared shader code bodies differ; settings and outputs retained')
  assert g['outputs']['MP_WORLD_POSITION_OFFSET']['node'] is None
 r=dict(result='CAMP_FINISH_SCOPE_PASS',actors=593,materials=1,bindings=1,all_other_world_fields_exact=True,geometry_collision_motion_unchanged=True,whole_goal_accepted=False);N.write(H/'scope-proof.json',r);return r
