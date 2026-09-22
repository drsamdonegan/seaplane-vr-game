"""Two unassigned, texture-free lighting controls for the accepted terrain."""
def build(N,H,dest):
 U=N.U;E=U.MaterialEditingLibrary
 assert not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh diagnostic destination'
 G=N.module('build_forest_floor_materials').Graph;rows=[]
 for kind in ('Neutral','Face'):
  m=U.AssetToolsHelpers.get_asset_tools().create_asset('M_Arch'+kind+'01',dest,U.Material,U.MaterialFactoryNew());assert m
  m.set_editor_property('tangent_space_normal',False);g=G(m)
  g.out(g.node('Constant3Vector',constant=U.LinearColor(.45,.45,.45,1)),'BASE_COLOR')
  g.out(g.node('Constant',r=1),'ROUGHNESS');g.out(g.node('Constant',r=0),'SPECULAR')
  code=None
  if kind=='Face':
   code='float3 n=normalize(cross(ddy(P),ddx(P))); return dot(n,V)<0 ? -n : n;'
   g.out(g.custom('Geometric face normal, aligned to vertex orientation',code,dict(P=g.node('WorldPosition'),V=g.node('VertexNormalWS')),3),'NORMAL')
  errors=E.recompile_material(m);assert errors is not None and not list(errors),str(errors)
  U.EditorAssetLibrary.set_metadata_tag(m,'SeaplaneVR.DiagnosticOnly','Arch shading isolation; never production')
  assert U.EditorAssetLibrary.save_loaded_asset(m,False)
  stats=E.get_statistics(m)
  rows.append(dict(asset=m.get_path_name(),compile_errors=list(errors),face_normal_code=code,pixel_instructions=stats.get_editor_property('num_pixel_shader_instructions'),samplers=stats.get_editor_property('num_samplers')))
 r=dict(result='NEUTRAL_CONTROLS_SAVED_UNASSIGNED',materials=rows,scope='Diagnostic only. No geometry, production material or world save.')
 N.write(H/'materials.json',r);return r
