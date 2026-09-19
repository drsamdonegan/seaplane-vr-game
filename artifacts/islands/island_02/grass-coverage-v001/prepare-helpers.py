from pathlib import Path
H=Path(__file__).parent;P=H.with_name('beach-grass-v001')
for name in ('motion.py','capture-motion.py','reflection.py'):
 text=(P/name).read_text().replace('BEACH_GRASS1','GRASS_COVERAGE1')
 if name=='reflection.py':
  text=text.replace('RT_LagoonBake06','RT_LagoonBake07').replace('T_LagoonReflection06','T_LagoonReflection07').replace('T_LagoonReflection05','T_LagoonReflection06').replace('WaterBeachGrass01','WaterGrassCoverage01').replace('Island02_BeachGrass_OfflineCapture','Island02_GrassCoverage_OfflineCapture')
 assert not (H/name).exists();(H/name).write_text(text)
text=(P/'perf.py').read_text();text=text.replace("facts=json.loads((H/'inspection.json').read_text())['rows']","facts=s['beach_groups']").replace('Original triple-enlarged beach grass','Original shared grass material on split beach groups').replace('Lower broader BeachGrass01 proportions','Corrected edge colour and soft coverage on same five groups').replace('bindings=283','bindings=5').replace('BEACH_GRASS1_ABAB_RESTORED','GRASS_COVERAGE1_ABAB_RESTORED')
a=text.index(' def select(candidate):');b=text.index(' def cmd(t):',a)
text=text[:a]+''' def select(candidate):
  material=U.load_asset(s['candidates'][s['selected'] if candidate else 'original'])
  for row in facts:U.find_object(None,row['component']).set_material(0,material)
 def selection_proof():
  material=s['candidates'][s['selected'] if state['index']%2 else 'original'];count=0
  for row in facts:
   c=U.find_object(None,row['component']);assert c.get_material(0).get_path_name()==material;count+=c.get_instance_count()
  assert count==283;return dict(beach_instances=count,material=material,groups=5)
'''+text[b:]
a=text.index('   roundtrip=[]');b=text.index('  except Exception:failures.append',a)
text=text[:a]+'''   N.module('make_navigation_scene').C.equal(actual,expected,'Every world field restored after material-only comparison');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==dirty
'''+text[b:]
assert not (H/'perf.py').exists();(H/'perf.py').write_text(text)
print('Coverage motion, material-only ABAB and reflection helpers prepared')
