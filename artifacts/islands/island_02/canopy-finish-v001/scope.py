import json,copy
def run(N,s,H,observe):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');p=json.loads((H/'prepared.json').read_text());assert s['selected']=='Surface01' and len(p['materials'])==5
 expected=copy.deepcopy(s['before']);changed=0;plants=0
 for g in s['groups']:
  row=expected['actors'][g['actor']]['components'][g['component']]
  count=sum(x in p['materials'] for x in row['materials']);changed+=count
  if count:plants+=g['count']
  for key in ('materials','override_materials'):row[key]=[p['materials'].get(x,x) for x in row[key]]
 V.C.equal(observe(),expected,'Only18near-leaf overrides changed');assert changed==18 and plants==573
 for src,row in s['materials'].items():assert W.graph_proof(N,U.load_asset(src))[0]==row['signature']
 for src,path in p['materials'].items():
  mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);assert sig==p['proof'][src]['signature']
  for name,value in s['materials'][src]['extras'].items():assert str(mat.get_editor_property(name))==value
  for name,value in s['materials'][src]['extra_outputs'].items():
   prop=getattr(U.MaterialProperty,name);n=E.get_material_property_input_node(mat,prop);actual=dict(node=n.get_path_name().replace(path,src) if n else None,output=E.get_material_property_input_node_output_name(mat,prop));V.C.equal(actual,value,'Mask/AO/subsurface exact')
  tex={n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')};assert tex==s['materials'][src]['textures']
 r=dict(result='CANOPY_SURFACE_SCOPE_PASS',actors=593,groups=21,total_plants=1162,changed_materials=5,near_leaf_bindings=changed,mature_trees=plants,all_other_world_fields_exact=True,source_geometry_textures_root_data_lods_wind_mask_and_shadows_unchanged=True,new_texture_samples=0,whole_goal_accepted=False);N.write(H/'scope-proof.json',r);return r
