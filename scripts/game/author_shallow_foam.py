"""Deterministic periodic cellular froth source, in physical centimetres."""
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]

def main():
 p=json.loads((ROOT/'scripts/game/shallow_foam.json').read_text());c=p['texture'];out=ROOT/p['source_directory'];assert not out.exists();out.mkdir(parents=True)
 n=c['sites_per_axis'];y,x=np.mgrid[0:n,0:n].astype(float)
 def h(x,y,k):return np.mod(np.sin(x*127.1+y*311.7+k*91.23)*43758.5453,1)
 keep=h(x,y,3)>c['omit_fraction'];sites=np.stack(((x+.5+(h(x,y,1)-.5)*c['jitter']),(y+.5+(h(x,y,2)-.5)*c['jitter'])),axis=-1)[keep]*c['tile_cm']/n
 tree=cKDTree(sites,boxsize=c['tile_cm']);size=c['pixels'];r=[]
 radii=None
 if c.get('round_bubbles'):
  radii=(c['radius_cm'][0]+h(x,y,4)[keep]*(c['radius_cm'][1]-c['radius_cm'][0]))
 for row in range(size):
  q=np.stack(((np.arange(size)+.5)*c['tile_cm']/size,np.full(size,(row+.5)*c['tile_cm']/size)),axis=-1);d,idx=tree.query(q,k=8 if radii is not None else 2)
  if radii is None:
   t=np.clip(((d[:,1]-d[:,0])-c['rim_cm'][0])/(c['rim_cm'][1]-c['rim_cm'][0]),0,1);r.append(1-t*t*(3-2*t))
  else:
   edge=np.min(d-radii[idx],axis=1);t=np.clip((edge+c['edge_softness_cm'])/(2*c['edge_softness_cm']),0,1);r.append(t*t*(3-2*t))
 image=np.rint(np.array(r)*255).astype(np.uint8);file=out/'T_ShallowFroth.png';Image.fromarray(image).save(file)
 proof=dict(configuration=c,dimensions=[size,size],sites=len(sites),mean_coverage=float(image.mean()/255),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),provenance='Original deterministic periodic cellular field; no external image inputs. Mathematical repeat wraps through periodic nearest-site distances.',role='Cellular froth with optional variable-radius round openings, not a physical foam simulation')
 (out/'manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
if __name__=='__main__':main()
