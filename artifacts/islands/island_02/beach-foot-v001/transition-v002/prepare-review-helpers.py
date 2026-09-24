"""Derive bounded review helpers from the verified previous beach pass."""
from pathlib import Path
H=Path(__file__).parent;P=H.parent.with_name('beach-scatter-v001')
s=(P/'motion.py').read_text().replace("H.with_name(","H.parent.with_name(").replace('BEACH_SCATTER1','BEACH_FOOT2').replace('beach scatter motion','beach contact motion');(H/'motion.py').write_text(s)
s=(P/'reflection.py').read_text().replace('RT_LagoonBake04','RT_LagoonBake05').replace('T_LagoonReflection04','T_LagoonReflection05').replace('T_LagoonReflection03','T_LagoonReflection04').replace('BeachScatter','BeachFoot').replace('BEACH_SCATTER1','BEACH_FOOT2');(H/'reflection.py').write_text(s)
s=(P/'perf.py').read_text();a=s.index(";bindings=[];F=");b=s.index(";view=dict",a)
s=s[:a]+";c=U.find_object(None,s['component']);base=s['before']['actors'][s['actor']]['components'][s['component']];final=s['after']['actors'][s['actor']]['components'][s['component']];config=json.loads((H.parent.with_name('massing-v035')/'runtime-config.json').read_text())"+s[b:]
a=s.index(' for row in rows:');b=s.index(' def cmd(t)',a)
s=s[:a]+''' def select(candidate):
  target=final if candidate else base;c.set_static_mesh(U.load_asset(target['mesh']));c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in target['override_materials']])
 def selection_proof():
  target=final if state['index']%2==1 else base;assert c.static_mesh.get_path_name()==target['mesh'];assert [m.get_path_name() for m in c.get_materials()]==target['materials'];assert [m.get_path_name() if m else None for m in c.get_editor_property('override_materials')]==target['override_materials'];return dict(component=c.get_path_name(),mesh=target['mesh'],materials=target['materials'])
'''+s[b:]
a=s.index('   for row,c,base,final,mat in bindings:');b=s.index('\n  except Exception:',a)
s=s[:a]+'''   N.module('make_navigation_scene').C.equal(actual,expected,'Full world restored exactly after mesh/material comparison');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==dirty'''+s[b:]
s=s.replace('bindings=len(bindings)','bindings=1').replace('393 original grey clustered pebbles','Current ShoreFinish01 terrain and sand contact').replace('1855 graded pebbles and material03','BeachFoot02 terrain, isolated contact blend section').replace('BEACH_SCATTER1','BEACH_FOOT2');(H/'perf.py').write_text(s)
for f in ['motion.py','reflection.py','perf.py']:compile((H/f).read_text(),str(H/f),'exec')
print('Review helpers prepared')
