"""Add small stones and vegetation around surveyed marine patches, retaining open sand."""
from pathlib import Path
import copy,json,math,collections
import plan_shallow_dressing as G

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/shallow_dressing.json'

def main():
    p=json.loads(PROFILE.read_text());assert p['stage']=='INSPECTED'
    source=ROOT/p['cluster_source'];d=json.loads(source.read_text());rows=copy.deepcopy(d['placements'])
    for row in rows:row.pop('source_index',None)
    cfg=p['cluster_layout'];occupied=[]
    for g in p['groups'].values():
        radius=max(abs(v) for key in ['min_cm','max_cm'] for v in g['bounds'][key][:2])
        occupied.extend((t[0],t[1],radius*max(t[7:])) for t in g['original'])
    occupied.extend((r['transform'][0],r['transform'][1],r['footprint_radius_cm']) for r in rows)
    anchors=[r for r in rows if r['kind']=='rock']
    counts={}
    for kind in ['rock','grass','coral']:
        count=0
        for i in range(cfg['attempts_per_kind']):
            if count>=cfg['budgets'][kind]:break
            k=i+dict(rock=470000,grass=570000,coral=670000)[kind]
            anchor=anchors[int(G.h(k+7)*len(anchors))];cx,cy=anchor['transform'][:2]
            # Unequal rectangular offsets create broken groupings rather than circular rings.
            extent=cfg['extent_cm']*(.6+.7*G.h(k+19))
            x=cx+(G.h(k+2)-.5)*extent*2;y=cy+(G.h(k+4)-.5)*extent*1.2
            if abs(x-5930.5)<260 and -18600<y<-14600:continue
            if math.hypot(x-6200,y+15250)<1100:continue
            z=G.height(x,y)
            if z is None or not -650<z<-100:continue
            if kind=='rock':name='SM_ShoreBoulder_01'
            elif kind=='grass':name='SM_Seagrass_'+str(1+int(G.h(k+9)*3)).zfill(2)
            else:name='SM_Coral_'+str(1+int(G.h(k+9)*2)).zfill(2)
            lo,hi=cfg['scales'][kind];scale=lo+(hi-lo)*G.h(k+8);g=p['groups'][name];b=g['bounds']
            radius=max(abs(v) for key in ['min_cm','max_cm'] for v in b[key][:2])*scale
            if any(math.hypot(x-px,y-py)<radius*.68+pr*.68 for px,py,pr in occupied):continue
            samples=[G.height(x+math.cos(n*math.tau/12)*radius,y+math.sin(n*math.tau/12)*radius) for n in range(12)]+[z]
            if any(v is None for v in samples) or max(samples)-min(samples)>cfg['max_ground_variation_cm'][kind]:continue
            basez=min(samples)-b['min_cm'][2]*scale-3;top=basez+b['max_cm'][2]*scale
            if top>-60:continue
            angle=G.h(k+1)*math.tau;t=[x,y,basez,0,0,math.sin(angle/2),math.cos(angle/2),scale,scale,scale]
            rows.append(dict(mesh=name,transform=t,ground_centre_cm=z,ground_cm=samples,top_cm=top,footprint_radius_cm=radius,kind=kind,patch_anchor_cm=[cx,cy]))
            occupied.append((x,y,radius));count+=1
        counts[kind]=count
    for name,g in p['groups'].items():g['additional']=[r['transform'] for r in rows if r['mesh']==name]
    d.update(placements=rows,cluster_source_sha256=G.sha(source),cluster_additions=counts,counts=dict(collections.Counter(r['kind'] for r in rows)))
    out=ROOT/cfg['planned_proof'];assert not out.exists();out.write_text(json.dumps(d,indent=2)+'\n')
    p['placement_proof']=dict(path=out.relative_to(ROOT).as_posix(),sha256=G.sha(out));p['additional_counts']=d['counts'];PROFILE.write_text(json.dumps(p,indent=2)+'\n');print(d['counts'])

if __name__=='__main__':main()
