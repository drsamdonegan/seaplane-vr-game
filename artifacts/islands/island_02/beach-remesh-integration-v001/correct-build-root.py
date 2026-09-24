"""Retain failed preflight and select a fresh run with the actual installation root."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];G=R/'gates/journey-package/build-new-island-beach-remesh-1'
r=json.loads((G/'build-process.json').read_text(encoding='utf-8-sig'));assert r['result']=='FAIL' and r['pid'] is None
names=['prepare-delivery.py','build-owned.ps1','capture-runtime.ps1','summarize-runtime.py','reverify-package.py','verify-cook.py','update-state.py']
for name in names:
 p=H/name;s=p.read_text(encoding='utf-8');(G/('before-'+name)).write_text(s,encoding='utf-8');p.write_text(s.replace('new-island-beach-remesh-1','new-island-beach-remesh-2'),encoding='utf-8')
(H/'build-preflight-correction.json').write_text(json.dumps(dict(result='FAILED_PREFLIGHT_RETAINED',failed_run=str(G),native_build_started=False,reason='Passed Engine subfolder; checker requires UE installation root.',correct_engine_root='C:/Program Files/Epic Games/UE_5.8',next_run='new-island-beach-remesh-2'),indent=2)+'\n')
