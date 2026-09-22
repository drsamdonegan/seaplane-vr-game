from pathlib import Path
H=Path(__file__).parent;P=H.with_name('camp-detail-v003')
for name in ('perf.py','summarize-cost.py'):
 p=H/name;assert not p.exists()
 s=(P/name).read_text().replace('aaa122-camp-cost-1','aaa129-beach-cost-1').replace('CAMP_REVIEW1','BEACH_REMESH1').replace('CAMP03','BEACH_REMESH1').replace('Camp timing','Beach timing').replace('revised tent mesh and two canvas bindings','beach mesh, water depth atlas and 200 stone heights').replace('Single close-cloth camera','Single shore camera')
 if name=='perf.py':s=s.replace("select(phases[state['index']]);state.update", "select(phases[state['index']]);ed.set_level_viewport_camera_info(*camera);state.update").replace("select(phases[0]);settings", "select(phases[0]);ed.set_level_viewport_camera_info(*camera);settings")
 p.write_text(s,encoding='utf-8')
