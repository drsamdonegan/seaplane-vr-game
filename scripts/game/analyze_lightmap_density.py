"""Conservative density diagnostics; does not certify UV overlap or padding."""
from pathlib import Path
import json,gzip,numpy as np,math,hashlib
ROOT=Path(__file__).resolve().parents[2]
def main():
 rows=[]
 for folder in sorted((ROOT/'gates/mcp').glob('lightmap-uvs-*')):
  receipt=json.loads((folder/'result.json').read_text())
  for f in receipt['meshes']:
   file=folder/f['file'];assert hashlib.sha256(file.read_bytes()).hexdigest()==f['sha256'];d=json.loads(gzip.decompress(file.read_bytes()));v=np.array(d['triangles']);uv=v[:,1:].reshape(-1,3,2);x=uv[:,1]-uv[:,0];y=uv[:,2]-uv[:,0];uvarea=np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])*.5
   scale=max(abs(x) for s in d['scales'] for x in s);area=v[:,0]*scale**2;good=(area>1e-10)&(uvarea>1e-14);ratio=np.sqrt(uvarea[good]/area[good]);p05=None;resolution=None;minimum=None
   if len(ratio):
    order=np.argsort(ratio);cdf=np.cumsum(area[good][order]);p05=float(ratio[order][np.searchsorted(cdf,.05*cdf[-1])]);resolution=2**math.ceil(math.log2(max(4,4/p05)));minimum=float(ratio.min())
   rows.append(dict(mesh=d['mesh'],triangles=len(v),area_m2=float(area.sum()),uv_area_sum=float(uvarea.sum()),uv_bounds=[uv.min((0,1)).tolist(),uv.max((0,1)).tolist()],degenerate_uv_faces=int(((uvarea<=1e-14)&(area>1e-10)).sum()),degenerate_uv_world_area_m2=float(area[(uvarea<=1e-14)&(area>1e-10)].sum()),out_of_unit_corners=int(((uv< -1e-7)|(uv>1+1e-7)).any(2).sum()),density_at_resolution4_p05=4*p05 if p05 else None,resolution_for_area_weighted_p05_4texels=resolution,minimum_nonzero_density_per_resolution=minimum,uniform_scale_upper_bound=scale))
 out=ROOT/'gates/lightmap-preflight/density.json';assert not out.exists();out.write_text(json.dumps(dict(scope='Area-weighted density diagnostic using maximum instance-axis scale as conservative area bound. P05 does not prove the minimum-density requirement, overlap or padding.',meshes=rows),indent=2)+'\n')
 print(json.dumps(dict(meshes=len(rows),triangles=sum(x['triangles'] for x in rows),out_of_unit_meshes=[x['mesh'] for x in rows if x['out_of_unit_corners']],collapsed_uv_meshes=[x['mesh'] for x in rows if x['degenerate_uv_faces']],provisional_resolutions={x['mesh'].split('.')[-1]:x['resolution_for_area_weighted_p05_4texels'] for x in rows})))
if __name__=='__main__':main()
