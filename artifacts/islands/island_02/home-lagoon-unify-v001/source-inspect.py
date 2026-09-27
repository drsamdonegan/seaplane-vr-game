"""Read-only conversion of freshly observed native geometry into Blender metres."""
import bpy,os,gzip,json,numpy as np
from pathlib import Path
H=Path(__file__).parent
def main():
 assert os.getpid()==23128 and not bpy.data.is_dirty
 report=[];allv=[];allf=[];offset=0
 for path in H.glob('*-mesh.json.gz'):
  d=json.loads(gzip.decompress(path.read_bytes()));t=d['metadata']['transform'];assert t[3:7]==[0.,0.,0.,1.];vs=[];fs=[];ms=[];n=0
  for si,s in enumerate(d['sections']):
   a=np.array(s['vertices']);f=np.array(s['triangles']).reshape(-1,3);vs.append(a);fs.append(f+n);ms.append(np.full(len(f),si));n+=len(a)
  v=np.concatenate(vs);f=np.concatenate(fs);m=np.concatenate(ms)
  v=v*np.array(t[7:])+np.array(t[:3]);v[:,1]=-v[:,1]-9025;v/=100
  _,first,inv=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True);v=v[first];f=inv[f]
  e,ct=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
  key=d['metadata']['key'];np.savez_compressed(H/(key+'-source.npz'),vertices=v,triangles=f,materials=m,boundary=e[ct==1])
  a=np.degrees(np.arctan2(v[:,1]-52.5,v[:,0]));report.append(dict(key=key,vertices=len(v),faces=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],angles=[a.min(),a.max()],boundary=int((ct==1).sum()),max_edge_count=int(ct.max())))
  if key!='Backing':allv.append(v);allf.append(f+offset);offset+=len(v)
 v=np.concatenate(allv);f=np.concatenate(allf);_,first,inv=np.unique(np.round(v,4),axis=0,return_index=True,return_inverse=True);v=v[first];f=inv[f];e,ct=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
 report.append(dict(combined=True,vertices=len(v),triangles=len(f),boundary=int((ct==1).sum()),nonmanifold_edges=int((ct>2).sum())))
 (H/'source-inspection.json').write_text(json.dumps(report,indent=2));return dict(result='CURRENT_NATIVE_SOURCES_CONVERTED',report=report)
