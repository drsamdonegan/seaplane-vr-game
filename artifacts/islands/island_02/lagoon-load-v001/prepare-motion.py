from pathlib import Path
import json
H=Path(__file__).parent;P=H.with_name('lagoon-surface-v001')
for name in ('motion.py','capture-motion.py'):
 s=(P/name).read_text(encoding='utf-8').replace('LAGOON_SURFACE1','LAGOON_LOAD1').replace("('waterline',)","('waterline','entrance')")
 (H/name).write_text(s,encoding='utf-8')
cfg=json.loads((P/'motion-config.json').read_text(encoding='utf-8'));cfg['entrance']=dict(first=[0,-28,2.6],last=[0,150,2.6],aim=[0,238,.6]);(H/'motion-config.json').write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8')
print('MOTION_HELPERS_READY')
