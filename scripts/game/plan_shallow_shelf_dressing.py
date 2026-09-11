"""Extend marine beds over the verified compact lagoon floor, without circular scatter rings."""
from pathlib import Path
import gzip,json,math
import plan_shallow_dressing as G

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/shallow_dressing.json'

def main():
    p=json.loads(PROFILE.read_text());assert p['stage']=='INSPECTED'
    cfg=p['layout'];base=ROOT/p['baseline'];pins=json.loads((base/'result.json').read_text())['packages']
    old=ROOT/'gates/environment-art-next/native/shallow2-seabed-survey-1'
    oldpins=json.loads((old/'result.json').read_text())['packages']
    world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    prior=json.loads(gzip.decompress((old/'world-after.json.gz').read_bytes()))
    surfaces=[]
    for ap,a in world['actors'].items():
        for cp,c in a.get('components',{}).items():
            mesh=c.get('mesh') or ''
            if c.get('observable_render_eligible') and any(n in mesh for n in ['NAV_Beach','LagoonFloor','OuterShelf','DeepSeabed']):
                oldc=prior['actors'][ap]['components'][cp]
                assert mesh==oldc['mesh'] and c['world_transform']==oldc['world_transform']
                key=mesh.split('.')[0][6:]+'.uasset';assert pins[key]==oldpins[key]
                surfaces.append(dict(component=cp,mesh=mesh,sha256=pins[key]))
    assert len(surfaces)==4
    occupied=[]
    for name,g in p['groups'].items():
        g['additional']=[]
        radius=max(abs(v) for key in ['min_cm','max_cm'] for v in g['bounds'][key][:2])
        occupied.extend((t[0],t[1],radius*max(t[7:])) for t in g['original'])
    proof=[];counts={};attempts={}
    for kind in ['rock','grass','coral']:
        count=0
        for i in range(cfg['attempts_per_kind']):
            if count>=cfg['budgets'][kind]:break
            k=i+dict(rock=130000,grass=230000,coral=330000)[kind]
            x=cfg['x_cm'][0]+G.h(k+2)*(cfg['x_cm'][1]-cfg['x_cm'][0])
            y=cfg['y_cm'][0]+G.h(k+4)*(cfg['y_cm'][1]-cfg['y_cm'][0])
            if abs(x-5930.5)<260 and -18600<y<-14600:continue
            if math.hypot(x-6200,y+15250)<1100:continue
            z=G.height(x,y)
            if z is None or not cfg['ground_depth_cm'][0]<z<cfg['ground_depth_cm'][1]:continue
            # Unequal low-frequency bands form branching patches with broad open-sand gaps.
            field=.5*math.sin(x/540+y/890)+.29*math.sin(y/330-x/710)+.21*math.sin(x/180+y/270)
            threshold=cfg['patch_thresholds'][kind]
            if field<threshold or G.h(k+17)>.42+.5*min(1,(field-threshold)/.8):continue
            if kind=='rock':name='SM_ShoreLedge_01' if G.h(k+9)<.45 else 'SM_ShoreBoulder_01'
            elif kind=='grass':name='SM_Seagrass_'+str(1+int(G.h(k+9)*3)).zfill(2)
            else:name='SM_Coral_'+str(1+int(G.h(k+9)*2)).zfill(2)
            lo,hi=cfg['scales'][kind];scale=lo+(hi-lo)*G.h(k+8)
            g=p['groups'][name];b=g['bounds']
            radius=max(abs(v) for key in ['min_cm','max_cm'] for v in b[key][:2])*scale
            if any(math.hypot(x-px,y-py)<radius*.72+pr*.72 for px,py,pr in occupied):continue
            samples=[G.height(x+math.cos(n*math.tau/12)*radius,y+math.sin(n*math.tau/12)*radius) for n in range(12)]+[z]
            if any(v is None for v in samples) or max(samples)-min(samples)>cfg['max_ground_variation_cm'][kind]:continue
            basez=min(samples)-b['min_cm'][2]*scale-(8 if kind=='rock' else 3)
            top=basez+b['max_cm'][2]*scale
            if top>cfg['maximum_top_cm']:continue
            angle=G.h(k+1)*math.tau
            t=[x,y,basez,0,0,math.sin(angle/2),math.cos(angle/2),scale,scale,scale]
            proof.append(dict(mesh=name,transform=t,ground_centre_cm=z,ground_cm=samples,top_cm=top,footprint_radius_cm=radius,kind=kind))
            g['additional'].append(t);occupied.append((x,y,radius));count+=1
        counts[kind]=count;attempts[kind]=i+1
    out=ROOT/cfg['planned_proof'];assert not out.exists()
    out.write_text(json.dumps(dict(native_surfaces=surfaces,triangle_file_sha256=G.sha(ROOT/'gates/environment-art-next/shallow-seabed-triangles.npz'),placements=proof,counts=counts,attempts=attempts),indent=2)+'\n')
    p['placement_proof']=dict(path=str(out.relative_to(ROOT)).replace('\\','/'),sha256=G.sha(out));p['additional_counts']=counts
    PROFILE.write_text(json.dumps(p,indent=2)+'\n');print(counts)

if __name__=='__main__':main()
