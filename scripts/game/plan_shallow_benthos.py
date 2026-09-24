"""Ground the initial small seabed groups against the inspected native LOD0 surface."""
from pathlib import Path
import json,numpy as np,math
ROOT=Path(__file__).resolve().parents[2]
t=np.load(ROOT/'gates/environment-art-next/shallow-seabed-triangles.npz')['triangles']
a,b,c=np.moveaxis(t,1,0);den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);den=np.where(abs(den)>1e-8,den,np.nan)
def height(x,y):
    u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den;v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den;w=1-u-v
    z=u*a[:,2]+v*b[:,2]+w*c[:,2];valid=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)
    return float(z[valid].max()) if valid.any() else None
def h(i):return (math.sin(i*127.1+31.7)*43758.5453)%1
def main():
    src=json.loads((ROOT/'artifacts/environment/continuation/shallow-benthos-v1/manifest.json').read_text())
    surveyed=json.loads((ROOT/'gates/environment-art-next/native/shallow2-seabed-survey-1/result.json').read_text())
    rocks={r['mesh']:r for r in surveyed['existing_rocks']};specs={r['name']:dict(mesh='/Game/SeaplaneVR/Environment/ShallowBenthos_V1/'+r['name'],bounds=r['bounds_cm'],instances=[]) for r in src['assets']}
    for path,r in rocks.items():specs[path.split('.')[-1]]=dict(mesh=path,bounds=[r['bounds']['min_cm'],r['bounds']['max_cm']],instances=[])
    centres=[(3900,-16700),(4750,-17300),(5400,-17140),(6950,-16600),(6500,-14250),(6750,-15800)]
    rejected=0
    for ci,(cx,cy) in enumerate(centres):
        occupied=[]
        for j in range(76):
            k=ci*1031+j;angle=h(k+4)*math.tau;radius=math.sqrt(h(k+2))*340;x=cx+math.cos(angle)*radius;y=cy+math.sin(angle)*radius*.7
            if (abs(x-5930.5)<190 and -18400<y<-14800) or math.hypot(x-6200,y+15250)<1000:rejected+=1;continue
            kind='rock' if j<6 else 'coral' if j<12 else 'grass'
            name=('SM_ShoreLedge_01' if j%2 else 'SM_ShoreBoulder_01') if kind=='rock' else ('SM_Coral_'+str(j%2+1).zfill(2) if kind=='coral' else 'SM_Seagrass_'+str(j%3+1).zfill(2))
            spec=specs[name];scale=(.36+.5*h(k+8)) if kind=='rock' else .65+.65*h(k+8)
            footprint=max(abs(v) for row in spec['bounds'] for v in row[:2])*scale;z=height(x,y)
            if z is None or not -420<z<-75 or any(math.hypot(x-px,y-py)<footprint+pr*.7 for px,py,pr in occupied):rejected+=1;continue
            samples=[height(x+math.cos(n*math.tau/8)*footprint,y+math.sin(n*math.tau/8)*footprint) for n in range(8)]
            if any(v is None for v in samples) or max(samples)-min(samples)>80:rejected+=1;continue
            base=min(samples)-spec['bounds'][0][2]*scale-(10 if kind=='rock' else 4)
            if base+spec['bounds'][1][2]*scale>-30:rejected+=1;continue
            occupied.append((x,y,footprint));spec['instances'].append(dict(location_cm=[x,y,base],yaw=h(k+1)*360,scale=scale,ground_centre_cm=z,footprint_ground_cm=samples,maximum_z_cm=base+spec['bounds'][1][2]*scale))
    out=dict(stage='DEFINED',baseline='gates/environment-art-next/native/shallow2-fresh-audit-1',source='artifacts/environment/continuation/shallow-benthos-v1',destination='/Game/SeaplaneVR/Environment/ShallowBenthos_V1',native_evidence_storage_root='D:/SeaplaneVR-Authoring/environment-gates/native',groups=specs,rejected_positions=rejected,AAA_accepted=False,scope='Six irregular local patches grounded to current native LOD0, all tops at least30cm below water. Movable no-collision instanced dressing. Existing seabed geometry and gameplay preserved.')
    (ROOT/'scripts/game/shallow_benthos.json').write_text(json.dumps(out,indent=2)+'\n');print({n:len(s['instances']) for n,s in specs.items()})
if __name__=='__main__':main()
