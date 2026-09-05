"""Independent multi-direction opaque geometry coverage measurements, not art acceptance."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent;OUT=HERE/'cycle-1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def mask(v,f,right,up,extent,size):
    xy=np.stack((v@right,v@up),axis=-1);lo,hi=extent
    points=(xy-lo)/(hi-lo)*(size-5)+2
    image=Image.new('1',(size,size));draw=ImageDraw.Draw(image)
    for tri in points[f]:draw.polygon([tuple(p) for p in tri],fill=1)
    return np.asarray(image,bool)
def main():
    saved=json.loads((OUT/'saved-readback.json').read_text());rows=[];names=sorted({r['prototype'] for r in saved['records']})
    for name in names:
        a=np.load(OUT/(name+'_LOD0.npz'));v=a['vertices'];f=a['faces']
        for yaw in (0,45,90,135):
            for elevation in (0,30,80):
                y,e=math.radians(yaw),math.radians(elevation);right=np.array([math.cos(y),math.sin(y),0]);up=np.array([-math.sin(y)*math.sin(e),math.cos(y)*math.sin(e),math.cos(e)])
                xy=np.stack((v@right,v@up),axis=-1);lo=xy.min(0);hi=xy.max(0);extent=(lo,hi)
                for size in (192,16):
                    baseline=mask(v,f,right,up,extent,size)
                    for level in (1,2,3):
                        record=next(r for r in saved['records'] if r['prototype']==name and r['lod']==level);path=OUT/record['array_file'];assert sha(path)==record['array_sha256'];b=np.load(path)
                        candidate=mask(b['vertices'],b['faces'],right,up,extent,size);intersection=int((candidate&baseline).sum());union=int((candidate|baseline).sum())
                        rows.append({'prototype':name,'lod':level,'yaw':yaw,'elevation':elevation,'raster_size':size,'iou':intersection/union,
                            'source_pixels':int(baseline.sum()),'candidate_pixels':int(candidate.sum()),'missing_source_fraction':float((baseline&~candidate).sum()/baseline.sum())})
    summary={}
    for level in (1,2,3):
        summary[level]={}
        for size in (192,16):
            subset=[r for r in rows if r['lod']==level and r['raster_size']==size];worst=min(subset,key=lambda x:x['iou'])
            summary[level][size]={'minimum_iou':worst['iou'],'mean_iou':float(np.mean([r['iou'] for r in subset])),'worst_case':worst,'max_missing_fraction':max(r['missing_source_fraction'] for r in subset)}
    result={'schema':1,'status':'MEASURED_OPAQUE_GEOMETRY_COVERAGE','acceptance_eligible':False,'source_saved_readback_sha256':sha(OUT/'saved-readback.json'),
        'collector_sha256':sha(__file__),'summary':summary,'measurements':rows,'limits':['Orthographic binary coverage includes both sides, with no alpha/lighting/depth shading','16px raster measures coarse coverage only, not real headset acuity or motion/LOD pop','No metric alone establishes visual acceptance']}
    path=OUT/'silhouette-measurement.json';assert not path.exists();path.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
