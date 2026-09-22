"""Inspect-preserving instance-only colour study across matching terrain regions."""
import json
def run(N,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');rows=[];packages={}
 def read(p):return json.loads(p.read_text(encoding='utf-8'))
 for source,suffix,slots in [('inspection.json','Beach',[1,3]),('volume-inspection.json','Volume',[4])]:
  q=read(H/source);original=U.load_asset(q['material']);parent=original.get_editor_property('parent');assert W.graph_proof(N,parent)[0]==q['signature']
  dest='/Game/SeaplaneVR/Islands/Island02/ShallowColour_V1Trial/MI_Absorption01'+suffix
  assert not U.EditorAssetLibrary.does_asset_exist(dest);mi=U.EditorAssetLibrary.duplicate_asset(q['material'],dest);assert mi
  before=E.get_material_instance_vector_parameter_value(original,'SandAbsorbColor');assert abs(before.g-.48)<.0001 and abs(before.b-.34)<.0001
  colour=U.LinearColor(.012,.445,.62,1);E.set_material_instance_vector_parameter_value(mi,'SandAbsorbColor',colour);E.update_material_instance(mi)
  for prop in ('scalar_parameter_values','texture_parameter_values','base_property_overrides','lightmass_settings'):
   a=original.get_editor_property(prop);b=mi.get_editor_property(prop)
   def export(v):return [x.export_text() for x in v] if isinstance(v,U.Array) else v.export_text()
   V.C.equal(export(a),export(b),'Copied '+prop)
  def vectors(m):return {str(x.parameter_info.name):x.parameter_value for x in m.get_editor_property('vector_parameter_values')}
  a=vectors(original);b=vectors(mi);assert set(a)==set(b)
  for key in a:
   va,vb=a[key],b[key];expected=colour if key=='SandAbsorbColor' else va
   V.C.equal([vb.r,vb.g,vb.b,vb.a],[expected.r,expected.g,expected.b,expected.a],'Only absorb colour override')
  assert U.EditorAssetLibrary.save_loaded_asset(mi,False);path=mi.get_path_name();f=N.ROOT/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset');packages[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
  rows.append(dict(material=path,parent=parent.get_path_name(),signature=q['signature'],slots=slots,original=q['material']))
 r=dict(result='ABSORPTION_INSTANCE_STUDY_SAVED',name='Absorption01',rows=rows,packages=packages,old_colour=[.015,.48,.34,1],new_colour=[.012,.445,.62,1],production_accepted=False)
 N.write(H/'Absorption01.json',r);return r
