from pathlib import Path
H=Path(__file__).parent
s=(H/'fit-visible-ledge.py').read_text()
for a,b in [("r['label']=='HomeEastGeology03_render'","r['label']=='NavRuntime_SM_NAV_Plateau_R'"),('pos[0]+500','pos[0]+1600'),('pos[0]-500','pos[0]-1600'),('pos[1]+500','pos[1]+1600'),('pos[1]-500','pos[1]-1600'),('valid=abs(det)>1e-8','valid=(abs(det)>1e-8)&(np.cross(b,c)[:,2]<0)'),('pos[2]+300','pos[2]+1700'),('for radius in [0,50,100,150,200]:','for radius in [400,600,800,1000,1200]:'),('([0] if not radius else np.arange(16)*math.tau/16)','[math.pi*.75,math.pi,math.pi*1.25]'),('if not np.isfinite(candidate[2]):continue','if not np.isfinite(candidate[2]) or candidate[2]<3300:continue'),('visible-ledge-correction.json','visible-rim-correction.json')]:
 assert a in s,a;s=s.replace(a,b)
(H/'fit-visible-rim.py').write_text(s)
