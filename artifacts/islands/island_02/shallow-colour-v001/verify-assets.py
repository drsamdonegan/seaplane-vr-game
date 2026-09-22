"""Re-read saved candidate instances, exact graphs and declared override scope."""
import json
def run(N,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');q=json.loads((H/'Absorption01.json').read_text(encoding='utf-8'));results=[]
 for path,digest in q['packages'].items():assert N.sha(N.ROOT/path)==digest
 for row in q['rows']:
  old=U.load_asset(row['original']);new=U.load_asset(row['material']);assert new.get_editor_property('parent')==old.get_editor_property('parent');assert W.graph_proof(N,new.get_editor_property('parent'))[0]==row['signature']
  for prop in ('scalar_parameter_values','texture_parameter_values','base_property_overrides','lightmass_settings'):
   def export(v):return [x.export_text() for x in v] if isinstance(v,U.Array) else v.export_text()
   V.C.equal(export(old.get_editor_property(prop)),export(new.get_editor_property(prop)),prop)
  def vectors(m):return {str(x.parameter_info.name):x.export_text() for x in m.get_editor_property('vector_parameter_values')}
  a=vectors(old);b=vectors(new);assert set(a)==set(b)
  for key in a:
   if key!='SandAbsorbColor':V.C.equal(a[key],b[key],'Unchanged vector '+key)
  c=E.get_material_instance_vector_parameter_value(new,'SandAbsorbColor');assert max(abs(a-b) for a,b in zip([c.r,c.g,c.b,c.a],q['new_colour']))<.000001
  stats={}
  for label,mat in [('original',old),('candidate',new)]:
   s=E.get_statistics(mat);stats[label]={k:int(s.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}
  V.C.equal(stats['original'],stats['candidate'],'Same shader cost; only uniform RGB changed')
  results.append(dict(material=row['material'],statistics=stats,parent_graph_unchanged=True,only_override_changed='SandAbsorbColor'))
 r=dict(result='ABSORPTION_ASSETS_VERIFIED',rows=results,packages=q['packages'],gpu_timing_claim=False);N.write(H/'asset-verification.json',r);return r
