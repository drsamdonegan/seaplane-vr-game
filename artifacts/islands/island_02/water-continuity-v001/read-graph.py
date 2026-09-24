from pathlib import Path
import json
H=Path(__file__).parent;p=H/'inspection.json'
if not p.exists():p=H.with_name('shelf-transition-v001')/'water-source-graph.json'
x=json.loads(p.read_text());g=x.get('graph',x)
print(json.dumps(g.get('outputs'),indent=2))
for node in g['nodes']:
 if 'code' in node['properties']:
  print('\n'+node['node'].split(':')[-1]+'\n'+node['properties']['code'])
