from pathlib import Path
import ast,json
H=Path(__file__).parent;P=H.with_name('tree-breeze-v001')
for name in ('motion.py','perf.py','capture-motion.py','summarize-perf.py'):
 t=(P/name).read_text().replace('TREE_BREEZE1','CANOPY_FINISH1').replace('NATIVE_TREE_BREEZE_TIMINGS_VERIFIED','NATIVE_CANOPY_SURFACE_TIMINGS_VERIFIED').replace('tree-breeze-v001','canopy-finish-v001').replace('breeze','canopy surface').replace('Breeze','Surface01')
 if name=='perf.py':t=t.replace('material bindings for all 1162 plants','18 near-leaf material bindings across 573 mature trees')
 ast.parse(t);assert not (H/name).exists();(H/name).write_text(t)
(H/'motion-config.json').write_text(json.dumps(dict(first=[69,193,51],last=[83,184,49],aim=[67,198,49]),indent=2))
print('Finite 17s close-to-mid motion and600frame ABAB ready')
