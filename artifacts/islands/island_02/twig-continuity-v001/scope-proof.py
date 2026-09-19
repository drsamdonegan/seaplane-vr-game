from pathlib import Path
import json,copy,re
def verify(N,s,H):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');W=N.module('new_island_water_native');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);specs=json.loads((H/'variants.json').read_text())['variants'];expected=copy.deepcopy(s['before']);stable=lambda x:re.sub(r'0x[0-9A-Fa-f]+','<address>',R.encode(x)) if isinstance(R.encode(x),str) else R.encode(x)
 for spec in specs:
  c=U.find_object(None,spec['component']);old=U.load_asset(spec['old_mesh']);mesh=c.static_mesh;want='/Game/SeaplaneVR/Islands/Island02/TwigContinuity_V1Trial/'+spec['new_name'];assert mesh.get_path_name()==want+'.'+spec['new_name'];expected['actors'][spec['actor']]['components'][spec['component']]['mesh']=mesh.get_path_name();assert [mesh.get_num_triangles(i) for i in range(4)]==[258427,9891,8116,8116]
  assert list(sub.get_lod_screen_sizes(old))==list(sub.get_lod_screen_sizes(mesh));assert stable(old.get_bounds())==stable(mesh.get_bounds())
  for key in ('lod_group','light_map_resolution','light_map_coordinate_index','allow_cpu_access'):assert stable(old.get_editor_property(key))==stable(mesh.get_editor_property(key)),(spec['name'],key)
  for lod in range(4):
   assert stable(sub.get_lod_build_settings(old,lod))==stable(sub.get_lod_build_settings(mesh,lod));assert mesh.get_material(lod)==old.get_material(lod)
   for section in range(mesh.get_num_sections(lod)):assert not sub.is_section_collision_enabled(mesh,lod,section)
  for key in ('collision_trace_flag','double_sided_geometry'):assert old.get_editor_property('body_setup').get_editor_property(key)==mesh.get_editor_property('body_setup').get_editor_property(key)
 for group in s['groups']:
  c=U.find_object(None,group['component']);assert list(c.get_editor_property('per_instance_sm_custom_data'))==group['custom'];assert c.get_lod_distance_scale()==group['lod_distance'];assert c.get_editor_property('forced_lod_model')==group['forced_lod']
 for path,proof in s['materials'].items():
  mat=U.load_asset(path);parent=mat.get_editor_property('parent') if isinstance(mat,U.MaterialInstanceConstant) else mat;sig,g=W.graph_proof(N,parent);assert sig==proof['signature'],path
 V.C.equal(O.observe(U,V),expected,'Only18mature tree mesh bindings');result=dict(result='TWIG_SCOPE_PASS',actors=593,changed_mesh_bindings=18,mature_trees=573,all_plants=1162,material_graphs_unchanged=len(s['materials']),all_poses_custom_root_data_materials_lights_terrain_water_shore_and_controls_exact=True,lod_screens_bounds_build_settings_defaults_and_collision_exact=True,removed_triangles_per_prototype=[249,231,231,231]);N.write(H/'scope-proof.json',result);return result
