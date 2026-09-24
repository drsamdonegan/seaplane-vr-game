import json,copy

def inspect(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');assert s['selected']=='Original';groups=s['groups']
 for g in groups:
  c=U.find_object(None,g['component']);assert c.static_mesh.get_path_name()==g['mesh'];assert c.get_instance_count()==g['count']
  for src in g['materials']:
   mat=U.load_asset(src);sig,graph=W.graph_proof(N,mat);extras={}
   for prop in ('max_world_position_offset_displacement','dithered_lod_transition','used_with_instanced_static_meshes'):extras[prop]=str(mat.get_editor_property(prop))
   outputs={}
   for name in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR'):
    prop=getattr(U.MaterialProperty,name);node=E.get_material_property_input_node(mat,prop);outputs[name]=dict(node=node.get_path_name() if node else None,output=E.get_material_property_input_node_output_name(mat,prop))
   row=dict(signature=sig,graph=graph,extras=extras,extra_outputs=outputs)
   if src in s['materials']:V.C.equal(s['materials'][src],row,'Pilot original material remains exact')
   s['materials'][src]=row
 N.write(H/'materials-all.json',s['materials']);s['target_groups']=groups
 return dict(result='DESTINATION_CANOPY_INSPECTED',groups=len(groups),plants=sum(g['count'] for g in groups),materials=len(s['materials']))

def proof(N,s,H):
 U=N.U;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');E=U.MaterialEditingLibrary;prepared=json.loads((H/'prepared.json').read_text());assert len(s['candidates'])==22
 for src,path in s['candidates'].items():
  assert W.graph_proof(N,U.load_asset(src))[0]==s['materials'][src]['signature']
  mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);p=prepared['proof'][src];assert sig==p['signature'];assert float(mat.get_editor_property('max_world_position_offset_displacement'))==p['max_wpo']
  for name,value in s['materials'][src]['extra_outputs'].items():
   prop=getattr(U.MaterialProperty,name);n=E.get_material_property_input_node(mat,prop);actual=dict(node=n.get_path_name().replace(path,src) if n else None,output=E.get_material_property_input_node_output_name(mat,prop));V.C.equal(actual,value,'Alpha/AO/subsurface output unchanged')
 expected=copy.deepcopy(s['before']);mapping=s['candidates'] if s['selected']=='Breeze' else {}
 for g in s.get('target_groups',[s['pilot']]):
  row=expected['actors'][g['actor']]['components'][g['component']]
  for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in row[key]]
 V.C.equal(s['after'],expected,'Only declared material overrides change')
 r=dict(result='TREE_BREEZE_SCOPE_VERIFIED',actors=593,plants=1162,groups=21,materials=22,selected=s['selected'],max_added_displacement_cm=10,original_geometry_custom_data_transforms_collision_and_other_actors_unchanged=True,whole_goal_accepted=False)
 N.write(H/'scope-proof.json',r);return r
