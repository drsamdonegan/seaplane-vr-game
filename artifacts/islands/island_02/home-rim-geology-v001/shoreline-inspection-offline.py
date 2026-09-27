"""Read the saved native snapshot for the next shoreline art inspection."""
from pathlib import Path
import json,gzip,re
H=Path(__file__).parent;w=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));rows=[]
for ap,a in w['actors'].items():
 for cp,c in a['components'].items():
  if not c.get('observable_render_eligible') or not c.get('mesh'):continue
  if re.search(r'water|beach|seabed|shore',a['label'],re.I):rows.append(dict(actor=ap,label=a['label'],component=cp,mesh=c['mesh'],materials=c['materials'],world_transform=c['world_transform']))
(H/'next-shoreline-components.json').write_text(json.dumps(dict(source='world-after.json.gz',read_only_saved_snapshot=True,rows=rows),indent=2));print('Saved shoreline shortlist:',len(rows),'components')
