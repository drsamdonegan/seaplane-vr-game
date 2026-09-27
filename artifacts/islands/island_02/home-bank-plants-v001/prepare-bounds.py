"""Give 12 home-bank plants explicit finite wind bounds shared by both LOD paths."""
import json,math,hashlib
DEST='/Game/SeaplaneVR/Islands/HomeBankPlants_V1'

def mesh_fingerprint(N,mesh):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
 for lod in range(mesh.get_num_lods()):
  sections=[]
  for section in range(mesh.get_num_sections(lod)):
   data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section)
   record=dict(vertices=[N.xyz(v) for v in data[0]],triangles=list(data[1]),normals=[N.xyz(v) for v in data[2]],uvs=[[v.x,v.y] for v in data[3]],tangents=[dict(x=N.xyz(v.tangent_x),flip_y=v.flip_tangent_y) for v in data[4]])
   sections.append(dict(geometry_sha256=hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest(),material_slot=sub.get_lod_material_slot(mesh,lod,section),collision=sub.is_section_collision_enabled(mesh,lod,section)))
  rows.append(dict(triangles=mesh.get_num_triangles(lod),build=sub.get_lod_build_settings(mesh,lod).export_text(),sections=sections))
 return dict(lods=rows,screens=list(sub.get_lod_screen_sizes(mesh)),collision=mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag').name)

def run(N,s,H,recover=False):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');survey=json.loads((H/'material-survey.json').read_text());sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 existing=list(U.EditorAssetLibrary.list_assets(DEST,True,False))
 if recover:
  partial=json.loads((H/'partial-bounds-material.json').read_text());assert len(existing)==len(partial)==1 and 'M_BankRoot01' in existing[0]
 else:assert not existing,'Versioned candidate already exists; inspect instead of overwriting'
 assert len(survey)==3 and sum(len(r['scales']) for r in survey)==12
 common=survey[0]['materials'];assert all(r['materials']==common for r in survey)
 bound=max(float(m['properties']['max_world_position_offset_displacement']) for m in common);assert bound==28
 proofs={};materials={};meshes={};originals={}
 def pin(path):
  p='unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p)
 for i,row in enumerate(common):
  src=U.load_asset(row['path']);pin(src.get_path_name());signature,graph=W.graph_proof(N,src)
  path=DEST+'/'+['M_BankRoot01','M_BankBranches01','M_BankLeaves01'][i]
  mat=U.load_asset(path) if recover and i==0 else U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),path);assert mat
  old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET);old_output=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET);assert old
  if recover and i==0:
   clamps=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionClamp)];assert len(clamps)==1;clamp=clamps[0]
  else:clamp=E.create_material_expression(mat,U.MaterialExpressionClamp,1000,2900)
  clamp.set_editor_property('min_default',-bound);clamp.set_editor_property('max_default',bound);clamp.set_editor_property('desc','Preserve original primitive 28cm WPO clamp; mesh bounds carry wind envelope for consistent HISM LOD')
  assert str(E.get_material_expression_input_names(clamp)[0])=='None'
  assert E.connect_material_expressions(old,old_output,clamp,'')
  assert E.connect_material_property(clamp,'',U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
  mat.set_editor_property('max_world_position_offset_displacement',0)
  errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
  new_sig,new_graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(new_graph).replace(mat.get_path_name(),src.get_path_name()));nodes={n['node']:n for n in normalized['nodes']}
  for node in graph['nodes']:assert node==nodes[node['node']],'Existing material node changed'
  for prop,value in graph['outputs'].items():
   if prop!='MP_WORLD_POSITION_OFFSET':assert normalized['outputs'][prop]==value,prop
  for prop in ['MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR']:
   key=getattr(U.MaterialProperty,prop);a=E.get_material_property_input_node(src,key);b=E.get_material_property_input_node(mat,key)
   assert (a.get_name() if a else None)==(b.get_name() if b else None)
   assert E.get_material_property_input_node_output_name(src,key)==E.get_material_property_input_node_output_name(mat,key)
  assert mat.get_editor_property('dithered_lod_transition') and mat.get_editor_property('used_with_instanced_static_meshes')
  assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  materials[src.get_path_name()]=mat.get_path_name();proofs[src.get_path_name()]=dict(source_signature=signature,candidate_signature=new_sig,candidate_graph=new_graph,clamp_cm=bound,original_nodes_and_surface_outputs_exact=True,compile_errors=[])
  N.write(H/'material-candidates.json',dict(materials=materials,proofs=proofs))
 mesh_proofs=[]
 for row in survey:
  src=U.load_asset(row['mesh']);pin(src.get_path_name());mesh=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),DEST+'/'+src.get_name()+'_Bounds01');assert mesh
  # A local cube of this radius contains the inverse-transformed world WPO cube,
  # for any rotation and every retained positive instance scale.
  minimum=min(v for scale in row['scales'] for v in scale);assert minimum>0
  pad=math.sqrt(3)*bound/minimum+.1
  for key in ['negative_bounds_extension','positive_bounds_extension']:
   old=src.get_editor_property(key);mesh.set_editor_property(key,U.Vector(old.x+pad,old.y+pad,old.z+pad))
  for i,m in enumerate(common):mesh.set_material(i,U.load_asset(materials[m['path']]))
  original=mesh_fingerprint(N,src);candidate=mesh_fingerprint(N,mesh);assert original==candidate,'LOD geometry/settings changed'
  assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
  meshes[src.get_path_name()]=mesh.get_path_name();mesh_proofs.append(dict(source=src.get_path_name(),candidate=mesh.get_path_name(),minimum_instance_scale=minimum,local_padding_cm=pad,finite_world_axis_wpo_cm=bound,fidelity=original))
  N.write(H/'mesh-candidates.json',dict(meshes=meshes,proofs=mesh_proofs))
 s.update(materials=materials,meshes=meshes)
 N.write(H/'original-plant-assets.json',originals)
 return dict(result='BOUNDED_HOME_PLANT_CANDIDATES_SAVED_UNASSIGNED',meshes=3,materials=3,instances=12,all_four_source_lods_exact=True,automatic_dither_retained=True)

def finish_meshes(N,s,H):
 U=N.U;W=N.module('new_island_water_native');survey=json.loads((H/'material-survey.json').read_text());saved=json.loads((H/'material-candidates.json').read_text());materials=saved['materials'];assert len(materials)==3
 for src,dst in materials.items():assert W.graph_proof(N,U.load_asset(dst))[0]==saved['proofs'][src]['candidate_signature']
 assert json.loads((H/'partial-mesh-proof.json').read_text())['result']=='PARTIAL_MESH_INSPECTED'
 meshes={};proofs=[];originals={};bound=28.0
 for row in survey:
  src=U.load_asset(row['mesh']);path=DEST+'/'+src.get_name()+'_Bounds01'
  minimum=min(v for scale in row['scales'] for v in scale);pad=math.sqrt(3)*bound/minimum+.1
  if U.EditorAssetLibrary.does_asset_exist(path):
   assert not meshes;mesh=U.load_asset(path)
   for key in ['negative_bounds_extension','positive_bounds_extension']:
    expected=[v+pad for v in N.xyz(src.get_editor_property(key))];assert max(abs(a-b) for a,b in zip(expected,N.xyz(mesh.get_editor_property(key))))<1e-5
  else:
   mesh=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),path);assert mesh
   for key in ['negative_bounds_extension','positive_bounds_extension']:
    old=src.get_editor_property(key);mesh.set_editor_property(key,U.Vector(old.x+pad,old.y+pad,old.z+pad))
   for i,m in enumerate(row['materials']):mesh.set_material(i,U.load_asset(materials[m['path']]))
  original=mesh_fingerprint(N,src);candidate=mesh_fingerprint(N,mesh);assert original==candidate,'Actual mesh data changed'
  assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
  meshes[src.get_path_name()]=mesh.get_path_name();proofs.append(dict(source=src.get_path_name(),candidate=mesh.get_path_name(),minimum_instance_scale=minimum,local_padding_cm=pad,finite_world_axis_wpo_cm=bound,fidelity=original))
 for src in list(meshes)+list(materials):
  p='unreal/SeaplaneVR/Content/'+src[6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p)
 N.write(H/'original-plant-assets.json',originals);N.write(H/'mesh-candidates.json',dict(meshes=meshes,proofs=proofs));s.update(materials=materials,meshes=meshes)
 return dict(result='BOUNDED_HOME_PLANT_CANDIDATES_SAVED_UNASSIGNED',meshes=3,materials=3,instances=12,all_four_source_lods_exact=True,automatic_dither_retained=True)
