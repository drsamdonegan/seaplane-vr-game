"""Compare inherited V35 optical depths with exact old70 and candidate source geometry."""
from pathlib import Path
import json,hashlib,runpy,time
import numpy as np
from PIL import Image
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');P=H.with_name('shore-foot-v003')
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n')
def main():
    start=time.monotonic();dest=H/'depth-optics';assert not dest.exists();dest.mkdir()
    q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());size=q['size'];bounds=np.asarray(q['bounds_local_cm'],float);filtered_depth=runpy.run_path(str(R/'scripts/game/prepare_new_island_water_depth.py'))['filtered_depth'];records={};arrays={}
    for name,home in [('source3',P),('shorefoot',H)]:
        export=json.loads((home/'export-manifest.json').read_text());path=home/'native-expectations.npz';assert sha(path)==export['expectations_sha256']
        if name=='source3':
            baseline=H.with_name('shore-foot-v003')/'depth-optics';prior=json.loads((baseline/'comparison.json').read_text())['sources']['shorefoot'];assert prior['source_sha256']==export['source_sha256'] and prior['expectations_sha256']==export['expectations_sha256'];assert sha(baseline/'shorefoot-depth.npz')==prior['arrays_sha256'] and sha(baseline/'shorefoot-bathymetry.png')==prior['image_sha256'];d=np.load(baseline/'shorefoot-depth.npz');arrays[name]=(d['filtered_depth_cm'],np.array(Image.open(baseline/'shorefoot-bathymetry.png')),d['coverage']);records[name]={**prior,'reused_baseline':str(baseline)};continue
        d=np.load(path);v=d['vertices_cm'].astype(float);f=d['triangles'];t=v[f];t=t[t[:,:,2].min(1)<0]
        z=np.full((size,size),-float(q['uncovered_depth_cm']));coverage=np.zeros((size,size),bool)
        for i,tri in enumerate(t):
            if i%50000==0:write(dest/'progress.json',dict(source=name,triangle=i,triangles=len(t),elapsed=time.monotonic()-start))
            uv=(tri[:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5;a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
            if abs(den)<1e-9:continue
            low=np.maximum(0,np.ceil(uv.min(0)).astype(int));high=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
            if np.any(low>high):continue
            x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;height=tri[0,2]+u*(tri[1,2]-tri[0,2])+w*(tri[2,2]-tri[0,2]);inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(height<=0);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,height,-np.inf),out=region);coverage[low[1]:high[1]+1,low[0]:high[0]+1]|=inside
        depth=np.clip(-z,0,q['maximum_depth_cm']);filtered=filtered_depth(depth,q['filter_sigma_pixels']);encoded=np.rint(np.sqrt(filtered/q['maximum_depth_cm'])*255).astype(np.uint8);file=dest/(name+'-depth.npz');np.savez_compressed(file,depth_cm=depth,filtered_depth_cm=filtered,coverage=coverage);image=dest/(name+'-bathymetry.png');Image.fromarray(encoded).save(image);arrays[name]=(filtered,encoded,coverage);records[name]=dict(source_sha256=export['source_sha256'],expectations_sha256=export['expectations_sha256'],arrays_sha256=sha(file),image_sha256=sha(image),submerged_triangles=len(t),coverage_fraction=float(coverage.mean()));del d,v,f,t
    old=H.with_name('massing-v035')/'depth-optics';assert sha(old/'T_Island02_Bathymetry.png')==q['image_sha256'];d=np.load(old/'depth.npz');arrays['inherited35']=(d['filtered_depth_cm'],np.array(Image.open(old/'T_Island02_Bathymetry.png')),d['coverage']);comparisons={}
    for a,b in [('inherited35','source3'),('inherited35','shorefoot'),('source3','shorefoot')]:
        diff=abs(arrays[a][0]-arrays[b][0]);coverage=arrays[a][2]|arrays[b][2];delta=arrays[a][1].astype(int)-arrays[b][1].astype(int);near=coverage&((arrays[a][0]<1000)|(arrays[b][0]<1000));comparisons[a+'-to-'+b]=dict(changed_R8_pixels=int((delta!=0).sum()),depth_change_over10cm=int((diff>10).sum()),maximum_depth_difference_cm=float(diff.max()),nearshore_pixels=int(near.sum()),nearshore_median_difference_cm=float(np.median(diff[near])),nearshore_p95_difference_cm=float(np.quantile(diff[near],.95)),nearshore_over10cm=int((diff[near]>10).sum()))
    write(dest/'authoring-config.json',q);result=dict(result='SHORE_FOOT_BATHYMETRY_COMPARISON_READY',sources=records,comparisons=comparisons,size=size,bounds_local_cm=bounds.tolist(),encoding='linear R8 sqrt(depth_cm/5000)',pixel_size_cm=(bounds[1]-bounds[0]).tolist(),elapsed=time.monotonic()-start,scope='Source optical depth rasterization, not a native material update. Highest triangle at/below Z0; inherited algorithm/filter/extent preserved. Full candidate texture remains unassigned.');result['pixel_size_cm']=[x/size for x in result['pixel_size_cm']];write(dest/'comparison.json',result);print(json.dumps(result))
if __name__=='__main__':main()
