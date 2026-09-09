"""CPU calculation: isolate projected overlaps and measure bounded scan allocations."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from plan_cliff01_lighting import packer
import verify_cliff_lightmap_uv as V
import verify_lightmap_padding as P
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/scanned-lighting-v1'
def main(index):
    manifest=json.loads((SOURCE/'manifest.json').read_text());row=manifest['rows'][index];folder=SOURCE/row['name'];file=folder/'lighting-proxy.npz';d=dict(np.load(file));out=ROOT/'gates/lightmap-allocation/scan-layout-repair-1'/row['name'];out.mkdir(parents=True,exist_ok=False)
    faces=d['loops'].reshape(-1,3);points=d['vertices'].astype(float)[faces]/100;uv=d['uv1'].astype(float).reshape(-1,3,2)
    layout=V.check(uv,points);(out/'original-layout.json').write_text(json.dumps(layout,indent=2)+'\n');bad=set(x for pair in layout['all_overlap_pairs'] for x in pair)
    # Exact projected data can contain very small charts; metric-normalize every
    # retained chart, and give every overlapping face its own isometric chart.
    keep=np.array([i for i in range(len(faces)) if i not in bad]);charts,pack=packer();items=charts(dict(vertices=d['vertices'].astype(float)/100,loops=faces[keep],uv1=uv[keep]))
    for chart in items:
        chart['faces']=keep[chart['faces']];q=chart['uv'];p=points[chart['faces']];a,b=q[:,1]-q[:,0],q[:,2]-q[:,0];ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);wa=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);assert np.all(ua>0) and np.all(wa>0);factor=np.sqrt(ua/wa).min();chart['uv']/=factor;chart['size']/=factor
    for i in sorted(bad):
        p=points[i];a=p[1]-p[0];b=p[2]-p[0];length=np.linalg.norm(a);x=np.dot(b,a)/length;y=np.linalg.norm(np.cross(a,b))/length;assert length>0 and y>0;q=np.array([[[0.,0.],[length,0.],[x,y]]]);q-=q.min((0,1));size=q.max((0,1))
        if size[1]>size[0]:q=q[:,:,[1,0]];q[:,:,0]*=-1;q-=q.min((0,1));size=q.max((0,1))
        items.append(dict(index=len(items),faces=np.array([i]),uv=q,size=size))
    choices=[]
    for base in [4096,8192]:
        resolution=base//2**row['lod'];lo,hi=0.,float(resolution)
        for _ in range(25):
            mid=(lo+hi)/2
            if pack(items,resolution,mid) is None:hi=mid
            else:lo=mid
        density=lo*.995;choices.append(dict(base_resolution=base,effective_resolution=resolution,minimum_density_prediction=density));print(row['name'],choices[-1],flush=True)
        if density<4.1:continue
        placements=pack(items,resolution,density);result=np.empty((len(faces),3,2),np.float32)
        for chart in items:result[chart['faces']]=(chart['uv']*density+placements[chart['index']])/resolution
        check=V.check(result.astype(float),points);(out/'candidate-layout.json').write_text(json.dumps(check,indent=2)+'\n');actual=check['minimum_area_density_at_4096']*resolution/4096
        assert check['overlapping_pairs']==0 and check['collapsed_uv_faces']==0 and check['within_unit_square'] and actual>=4,(row['name'],check['overlapping_pairs'],actual)
        np.savez_compressed(out/'layout.npz',loops=d['loops'],uv1=result.reshape(-1,2));P.main(out/'layout.npz',out/'padding.json',resolution=resolution,pixels=4,uv_channel='uv1');assert json.loads((out/'padding.json').read_text())['status']=='PASS'
        report=dict(status='CALCULATED_LAYOUT_NOT_AUTHORED',name=row['name'],lod=row['lod'],source=str(file.relative_to(ROOT)),source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),original_overlap_pairs=layout['overlapping_pairs'],isolated_faces=sorted(bad),charts=len(items),choices=choices,base_resolution=base,effective_resolution=resolution,minimum_density=actual,allocation_accepted=False)
        (out/'plan.json').write_text(json.dumps(report,indent=2)+'\n');return report
    (out/'insufficient-allocation.json').write_text(json.dumps(choices,indent=2)+'\n');raise RuntimeError('Neither bounded allocation meets density; preserve failed calculation')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--index',type=int,choices=range(12),required=True);args=parser.parse_args();main(args.index)
