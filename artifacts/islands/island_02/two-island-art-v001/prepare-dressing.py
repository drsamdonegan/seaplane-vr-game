"""Uneven deposits at actual home beach edges; deterministic analytic sampling."""
from pathlib import Path
import json,math
H=Path(__file__).parent;d=json.loads((H/'dressing-survey.json').read_text())
def noise(n):return (math.sin(n*127.1+23.47)*43758.5453)%1
grid={(round(p['position'][0]/100),round(p['position'][1]/100)):p for p in d['points']}
out=[]
for i,p in enumerate(d['points']):
 x,y,z=p['position']
 if not 25<z<200 or p['normal'][2]<.9 or x>4300:continue
 ix,iy=round(x/100),round(y/100)
 back=any(grid.get((ix+dx,iy+dy),{'position':[0,0,0]})['position'][2]>500 for dx in range(-6,7,2) for dy in range(-6,1,2))
 deposit=.5+.25*math.sin(x/690+y/460)+.25*math.sin(x/270-y/350)
 for j in range(int(2+8*deposit)):
  k=i*47+j*5;scale=.23+.77*noise(k+9)
  out.append(dict(source='Island02_Dressing_pebble_'+str(int(noise(k)*4)),xy=[x+(noise(k+1)-.5)*196,y+(noise(k+2)-.5)*196],yaw=noise(k+3)*360,scale=[scale,scale*(.8+.4*noise(k+4)),scale],offset=1.5*scale))
 if back and noise(i+4000)<.62:
  for j in range(5+int(10*noise(i+100))):
   k=i*53+j*7;scale=.55+.9*noise(k+7)
   out.append(dict(source='Island02_Dressing_grass_'+chr(65+int(noise(k)*5)),xy=[x+(noise(k+1)-.5)*190,y+(noise(k+2)-.5)*190],yaw=noise(k+3)*360,scale=[scale,scale,scale*(.8+.4*noise(k+4))],offset=-.5))
  if noise(i+42)<.22:
   scale=.22+.18*noise(i+43)
   out.append(dict(source='Island02_Canopy_SM_Veg_small_tree_'+str(int(noise(i+44)*3)).zfill(2),xy=[x,y],yaw=noise(i+45)*360,scale=[scale,scale,scale],offset=-3))
(H/'dressing-plan.json').write_text(json.dumps(out,indent=2))
print('Planned',len(out),'small rooted details')
