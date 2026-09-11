"""Deterministic contour-following marine patches on the unchanged native seabed."""
from pathlib import Path
import gzip,hashlib,json,math,numpy as np
import plan_shallow_benthos as ground
ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/shallow_dressing.json'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def h(i):return (math.sin(i*127.1+91.7)*43758.5453)%1

# Cache only triangles intersecting each queried128cm cell. The same exact
# barycentric height test is retained; repeated full149k-triangle scans are avoided.
cells={};xymin=ground.t[:,:,:2].min(axis=1);xymax=ground.t[:,:,:2].max(axis=1)
def height(x,y):
    key=(math.floor(x/128),math.floor(y/128))
    if key not in cells:
        lo=np.array(key)*128;hi=lo+128
        cells[key]=np.flatnonzero(((xymax>=lo)&(xymin<=hi)).all(axis=1))
    ids=cells[key];a,b,c=ground.a[ids],ground.b[ids],ground.c[ids];den=ground.den[ids]
    u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
    v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den;w=1-u-v
    z=u*a[:,2]+v*b[:,2]+w*c[:,2];valid=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)
    return float(z[valid].max()) if valid.any() else None

def main():
    p=json.loads(PROFILE.read_text());assert p['stage']=='INSPECTED'
    base=ROOT/p['baseline'];pins=json.loads((base/'result.json').read_text())['packages']
    old=ROOT/'gates/environment-art-next/native/shallow2-seabed-survey-1'
    oldpins=json.loads((old/'result.json').read_text())['packages']
    world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    oldworld=json.loads(gzip.decompress((old/'world-after.json.gz').read_bytes()))
    surfaces=[]
    for ap,a in world['actors'].items():
        for cp,c in a.get('components',{}).items():
            mesh=c.get('mesh') or ''
            if c.get('observable_render_eligible') and any(n in mesh for n in ['NAV_Beach','LagoonFloor','OuterShelf','DeepSeabed']):
                prior=oldworld['actors'][ap]['components'][cp]
                assert mesh==prior['mesh'] and c['world_transform']==prior['world_transform']
                key=mesh.split('.')[0][6:]+'.uasset';assert pins[key]==oldpins[key]
                surfaces.append(dict(component=cp,mesh=mesh,sha256=pins[key]))
    assert len(surfaces)==4
    occupied=[]
    for name,g in p['groups'].items():
        g['additional']=[]
        size=max(abs(v) for key in ['min_cm','max_cm'] for v in g['bounds'][key][:2])
        for t in g['original']:occupied.append((t[0],t[1],size*t[7]*.65))
    proof=[];counts={};rejected={}
    for kind,budget,attempts in [('rock',65,2800),('grass',380,8000),('coral',32,2000)]:
        count=0
        for i in range(attempts):
            if count>=budget:break
            k=i+{'rock':10000,'grass':30000,'coral':60000}[kind]
            # Two non-circular contour regions, separated by the existing boarding route.
            if h(k+3)<.72:x=900+h(k+2)*4600;y=-17700+h(k+4)*1750
            else:x=6600+h(k+2)*1300;y=-17400+h(k+4)*3500
            if (abs(x-5930.5)<260 and -18600<y<-14600) or math.hypot(x-6200,y+15250)<1100:continue
            z=height(x,y)
            if z is None or not -480<z<-85:continue
            # Low-frequency irregular patch edges leave broad, connected areas of sand.
            patch=.48*math.sin(x*.0041+y*.0023)+.31*math.sin(y*.0081-x*.0017)+.21*math.sin(x*.011+y*.006)
            if patch<(.05 if kind=='rock' else .15):continue
            if kind=='rock':name='SM_ShoreLedge_01' if h(k+9)<.42 else 'SM_ShoreBoulder_01';scale=.22+.7*h(k+8)
            elif kind=='grass':name='SM_Seagrass_'+str(1+int(h(k+9)*3)).zfill(2);scale=.65+.9*h(k+8)
            else:name='SM_Coral_'+str(1+int(h(k+9)*2)).zfill(2);scale=.5+.55*h(k+8)
            g=p['groups'][name];bounds=g['bounds'];radius=max(abs(v) for key in ['min_cm','max_cm'] for v in bounds[key][:2])*scale
            if any(math.hypot(x-px,y-py)<radius*.65+pr for px,py,pr in occupied):continue
            samples=[height(x+math.cos(n*math.tau/12)*radius,y+math.sin(n*math.tau/12)*radius) for n in range(12)]+[z]
            if any(v is None for v in samples) or max(samples)-min(samples)>(65 if kind=='rock' else 25):continue
            basez=min(samples)-bounds['min_cm'][2]*scale-(8 if kind=='rock' else 3)
            top=basez+bounds['max_cm'][2]*scale
            if top>-35:continue
            angle=h(k+1)*math.tau
            t=[x,y,basez,0,0,math.sin(angle/2),math.cos(angle/2),scale,scale,scale]
            g['additional'].append(t);occupied.append((x,y,radius*.65));count+=1
            proof.append(dict(mesh=name,transform=t,ground_cm=samples,top_cm=top,footprint_radius_cm=radius,kind=kind))
        counts[kind]=count;rejected[kind]=i+1-count
    out=ROOT/'gates/environment-art-next/dressing1-placement.json'
    out.write_text(json.dumps(dict(native_surfaces=surfaces,triangle_file_sha256=sha(ROOT/'gates/environment-art-next/shallow-seabed-triangles.npz'),placements=proof,counts=counts,rejected=rejected),indent=2)+'\n')
    p['placement_proof']=dict(path=str(out.relative_to(ROOT)).replace('\\','/'),sha256=sha(out));p['additional_counts']=counts
    PROFILE.write_text(json.dumps(p,indent=2)+'\n');print(counts)
if __name__=='__main__':main()
