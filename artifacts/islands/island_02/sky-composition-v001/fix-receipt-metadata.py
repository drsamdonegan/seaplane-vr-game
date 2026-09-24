"""Remove inherited AAA45 operation labels; no authored asset changes."""
from pathlib import Path
import json,ast
H=Path(__file__).parent;p=H/'saved-candidate.json';s=json.loads(p.read_text());assert s['pid']==23504 and s['mode']=='LOAD_SAVED'
s['mode']='SAVE';s.pop('save_pid',None);p.write_text(json.dumps(s,indent=2)+'\n')
n=H/'native-pilot.py';t=n.read_text().replace('saved=copy.deepcopy(proof);saved.update(',"saved=copy.deepcopy(proof);saved.pop('save_pid',None);saved.update(mode=mode,");ast.parse(t);n.write_text(t)
print('Corrected inherited diagnostic metadata only; original MCP receipt retained')
