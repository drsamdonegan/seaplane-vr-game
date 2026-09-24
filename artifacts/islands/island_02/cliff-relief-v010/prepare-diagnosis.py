"""Adapt the measured V7 transition diagnostic to the new continuous profiles."""
from pathlib import Path
import ast
H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v008')
s=(OLD/'ledge-diagnosis.py').read_text()
s=s.replace("before,layout=runpy.run_path(str(H/'strata-field.py'))['make'](q)","prior=H.with_name('cliff-relief-v007')\nbefore,layout=runpy.run_path(str(prior/'strata-field.py'))['make'](json.loads((prior/'config.json').read_text()))")
s=s.replace("H/'spalled-field.py'","H/'strata-field.py'").replace('V8','V10').replace("('config.json','strata-field.py','spalled-field.py')","('config.json','strata-field.py')")
s=s.replace("print(json.dumps", "out['comparison_parent']='cliff-relief-v007: same shared bed heights/warp and amplitude; shorter irregular front support plus small bed-correlated erosion'\n(H/'ledge-diagnosis.json').write_text(json.dumps(out,indent=2)+'\\n')\nprint(json.dumps")
ast.parse(s);(H/'ledge-diagnosis.py').write_text(s)
print('V7/V10 paired transition diagnostic prepared.')
