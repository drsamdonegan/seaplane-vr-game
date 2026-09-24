"""Start NI-D12 only after the calmer-water delivery checkpoint is committed."""
from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;P=H.with_name('lagoon-load-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert not (H/'baseline.json').exists()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert read(R/'gates/mcp/aaa94-lagoon-checkpoint/head-verified.json')['head']==head
b=read(P/'baseline.json');b.update(parent=head,saved=read(P/'production-manifest.json'),previous_goal_turn='PROGRESS: AAA94 calmer water delivered, NI-D12 reflected cliff caustics now explicitly requested.')
b['selectors']=[dict(config=x['config'],sha256=x['after_sha256']) for x in read(P/'launcher-selection.json')['selectors']]
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n',encoding='utf-8')
launch=(P/'launch-owned.ps1').read_text(encoding='utf-8').replace('aaa94-lagoon-load','aaa95-reflected-caustics').replace('aaa93-lagoon-surface-1','aaa94-lagoon-load-1')
(H/'launch-owned.ps1').write_text(launch,encoding='utf-8')
for name in ('motion.py','capture-motion.py'):
 s=(P/name).read_text(encoding='utf-8').replace('LAGOON_LOAD1','REFLECTED_CAUSTICS1').replace("('waterline','entrance')","('waterline','entrance','wall')")
 (H/name).write_text(s,encoding='utf-8')
s=(P.with_name('lagoon-surface-v001')/'perf.py').read_text(encoding='utf-8').replace('LAGOON_SURFACE1','REFLECTED_CAUSTICS1').replace('shared sea between the accepted and lagoon-surface study materials','limestone slot0 between accepted and reflected-caustic materials')
(H/'perf.py').write_text(s,encoding='utf-8')
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
print('REFLECTED_CAUSTICS_SETUP_READY')
