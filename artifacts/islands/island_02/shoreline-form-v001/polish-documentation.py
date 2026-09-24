"""Keep continuation prose readable without changing recorded numbers or paths."""
from pathlib import Path
import re
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
paths=[R/'docs/goals/NEW-ISLAND-PROMPT.md',R/'docs/audits/new-island/2026-09-20-shoreline-form/README.md',H/'AUTHORING.md']
words=('SHA','Map','Save','fresh','BuiltData','Packaged','Source','source','native','all','All','Only','only','preserved','with','within','exact','and','at','by','than','of','plus','against','references','Preserve','current','their','another','face','in','to','the','changes','move','adjusts','updates','recomputes','regraded','offsets','of','into','and','retained','on')
def polish(t):
 t=re.sub(r'\b(Map|SHA)(?=[a-f0-9]{64}\b)',r'\1 ',t)
 t=re.sub(r'(?<=[A-Za-z])\.(?=[0-9])','. ',t)
 t=re.sub(r'(?<=[A-Za-z0-9]);(?=[0-9])','; ',t)
 t=re.sub(r'\b(Full|packaged|mono|has)(?=[0-9])',r'\1 ',t)
 t=re.sub(r'\b('+'|'.join(words)+r')(?=[0-9])',r'\1 ',t)
 t=re.sub(r'(?<=[0-9])(?=(?:vertices|triangles|frames|raw|viewed|degrees|pixels|assets|stones|faces|cm|ms|m\b))',' ',t)
 for a,b in [('The source capsule','The protected region'),('current buildD:/','current build D:/'),('Current buildD:/','Current build D:/'),('files onD;','files on D;'),('Current terrainSM_','Current terrain SM_'),(' and waterMI_',' and water MI_'),('skyRegionalSky01','sky RegionalSky01'),('with source','with source')]:t=t.replace(a,b)
 return t
for p in paths:p.write_text(polish(p.read_text()))
p=R/'docs/goals/GAME-STATE.md';t=p.read_text();a=t.index('**Delivered AAA51');b=t.index('**Delivered AAA50',a);t=t[:a]+polish(t[a:b])+t[b:]
a=t.index('**Next:**');b=t.index('**Previous AAA49',a);t=t[:a]+polish(t[a:b])+t[b:]
old='Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows**.'
t=t.replace(old,'At the AAA50 checkpoint, both launchers selected **D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows**.')
p.write_text(t)
print('Polished current documentation; historical data and path identifiers preserved')
