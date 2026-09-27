from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H/'flank-proposal.npz');v=d['vertices'];f=d['faces'];changed=np.any(np.isin(f,d['changed_vertices']),axis=1);centres=v[f].mean(1);eligible=np.flatnonzero(changed);ids=eligible[np.linspace(0,len(eligible)-1,64).astype(int)];rows=[]
for i in ids:
 p=centres[i].astype(float)*[100,-100,100];world=[234000+.8*p[0]+.6*p[1],312000-.6*p[0]+.8*p[1],p[2]];rows.append(dict(face=int(i),world_position_cm=world))
(H/'contact-plan.json').write_text(json.dumps(dict(rows=rows),indent=2))
