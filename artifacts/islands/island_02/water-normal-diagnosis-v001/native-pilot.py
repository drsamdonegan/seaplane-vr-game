"""Read the production normal chain and omitted transform/texture fields; no mutations."""
from pathlib import Path
import json,gzip,re,os,traceback
H=Path(__file__).parent;P=H.with_name('reflection-delivery-v001');Q=H.with_name('water-sun-response-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 if mode.startswith('TEST_'):
  return __import__('runpy').run_path(str(H/'test-pilot.py'))['main'](N,mode.removeprefix('TEST_'),run_id)
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');R=N.module('probe_production_water');E=U.MaterialEditingLibrary;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem)
 assert mode=='INSPECT_CLOSE';assert os.getpid()==read(N.ROOT/'gates/mcp/aaa158-water-normal-native-1/editor-process.json')['pid']
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());result=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  N.clean_world();before=norm(O.observe(U,V));V.C.equal(before,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current canonical625world')
  s=read(P/'production-manifest.json');water=read(P.with_name('lagoon-light-delivery-v001')/'water-inspection.json');c=U.find_object(None,water['component']);mi=c.get_material(0);assert mi.get_path_name()==s['water'];mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat);assert sig==s['water_graph_signature']
  bypath={n['node']:n for n in graph['nodes']};nodes={n.get_name():n for n in E.get_material_expressions(mat)};selected={}
  def visit(path):
   if path is None or path in selected:return
   row=bypath[path];selected[path.rsplit(':',1)[-1]]=row
   for src in row['input_nodes_in_native_order']:
    if src is not None and src.rsplit(':',1)[-1] not in selected:visit(src)
  # Both material normal and local reflection use this exact source.
  visit(nodes['MaterialExpressionTransform_0'].get_path_name())
  transform=nodes['MaterialExpressionTransform_0'];spaces={key:str(transform.get_editor_property(key)) for key in ('transform_source_type','transform_type')}
  scalar={};textures={}
  for name,row in selected.items():
   n=nodes[name]
   if row['class']=='MaterialExpressionScalarParameter':
    p=n.get_editor_property('parameter_name');scalar[str(p)]=float(E.get_material_instance_scalar_parameter_value(mi,p))
   if row['class']=='MaterialExpressionTextureSampleParameter2D':
    p=n.get_editor_property('parameter_name');t=E.get_material_instance_texture_parameter_value(mi,p);assert t
    textures[str(p)]=dict(path=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],properties={key:str(t.get_editor_property(key)) for key in ('srgb','compression_settings','lod_bias','lod_group','mip_gen_settings','filter','never_stream')})
  rejected=read(Q/'WaterSun01.json');candidate=U.load_asset(rejected['parent']);assert W.graph_proof(N,candidate)[0]==rejected['signature']
  actual_nodes={n.get_name():n for n in E.get_material_expressions(candidate)}
  candidate_spaces={key:str(actual_nodes['MaterialExpressionTransform_0'].get_editor_property(key)) for key in spaces};assert candidate_spaces==spaces
  for p,d in {**s['packages'],**rejected['packages']}.items():assert N.sha(N.ROOT/p)==d,p
  for file,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/file)==s[key]
  V.C.equal(norm(O.observe(U,V)),before,'No world fields mutated');N.clean_world()
  result.update(result='NORMAL_CHAIN_READ_ONLY_INSPECTED_CLOSED',material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,normal_output=graph['outputs']['MP_NORMAL'],normal_ancestors=selected,transform_spaces=spaces,rejected_transform_spaces=candidate_spaces,effective_scalar_parameters=scalar,texture_parameters=textures,water_component=before['actors'][water['actor']]['components'][water['component']],rejected_candidate_signature=rejected['signature'],scope='Fresh canonical625world; native graph and effective instance inputs; read-only omitted transform and texture fields. No viewport, material, map or runtime changes.')
  N.write(H/'inspection.json',result);N.write(out/'result.json',result);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps({k:v for k,v in result.items() if k not in ('normal_ancestors','water_component','texture_parameters')})
 except Exception:
  result['error']=traceback.format_exc();N.write(out/'result.json',result);raise
