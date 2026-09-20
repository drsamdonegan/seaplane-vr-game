"""Reuse bounded, restoring review runners with this stage's explicit scope."""
from pathlib import Path
import ast
H=Path(__file__).parent;P=H.with_name('beach-tufts-v002')
for name in ('perf.py','motion.py','capture-motion.py','summarize-perf.py'):
 t=(P/name).read_text().replace('BEACH_TUFTS2','LAGOON_READABILITY1').replace('BeachTufts02','Live').replace('five beach-grass mesh bindings','one water material binding').replace('five beach mesh bindings','one water material binding').replace('Beach timing','Water timing').replace('shore camera motion','entrance camera motion').replace('NATIVE_BEACH_TUFT_TIMINGS_VERIFIED','NATIVE_WATER_TIMINGS_VERIFIED')
 if name=='motion.py':t=t.replace('first=[-29,229,2.7];last=[-22,233,2.7]','first=[0,-4,2.6];last=[0,83,2.6]').replace('aim=N.local_world(p,[-25,235,2])','aim=N.local_world(p,[0,170,15])')
 ast.parse(t);assert not (H/name).exists();(H/name).write_text(t)
print('Prepared serial bounded motion and ABAB validation')
