from pathlib import Path
import bpy,numpy as np,json
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001')
def main():
 assert not bpy.data.is_dirty
 d=np.load(P/'Coast-final-source.npz');v=d['vertices'];f=d['triangles'];topdata=np.load(H/'rebuild-plan07.npz');top=json.loads((H/'physical-boundary07.json').read_text())['top'];ends=topdata['vertices'][[top[0],top[-1]]];ea=np.arctan2(ends[:,1]-195.25,ends[:,0]);a=np.arctan2(v[:,1]-195.25,v[:,0]);phi=np.maximum(18-v[:,2],np.maximum(ea.min()-a,a-ea.max())*260);vv=v.tolist();tri=[];cut_edges=[];cache={}
 for face in f:
  row=[]
  for i,j in zip(face,np.roll(face,-1)):
   if phi[i]>=0:row.append(int(i))
   if (phi[i]>=0)!=(phi[j]>=0):
    key=tuple(sorted((int(i),int(j))))
    if key not in cache:
     t=phi[i]/(phi[i]-phi[j]);cache[key]=len(vv);vv.append(((1-t)*v[i]+t*v[j]).tolist())
    row.append(cache[key])
  if len(row)>=3:
   tri.extend([(row[0],row[k],row[k+1]) for k in range(1,len(row)-1)]);cuts=[k for k in row if k>=len(v)]
   if len(cuts)==2:cut_edges.append(cuts)
 adj={}
 for a,b in cut_edges:adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
 seen=set();chains=[]
 for start in sorted(adj,key=lambda k:len(adj[k])):
  if start in seen:continue
  chain=[start];seen.add(start)
  while True:
   nxt=[i for i in adj[chain[-1]] if i not in seen]
   if not nxt:break
   assert len(nxt)==1 or len(chain)==1
   chain.append(nxt[0]);seen.add(nxt[0])
  chains.append(chain)
 chain=max(chains,key=len);vv=np.array(vv)
 if np.linalg.norm(vv[chain[0]]-ends[0])>np.linalg.norm(vv[chain[-1]]-ends[0]):chain.reverse()
 gaps=np.linalg.norm(vv[[chain[0],chain[-1]]]-ends,axis=1);assert gaps.max()<1,gaps.tolist();vv[chain[0]]=ends[0];vv[chain[-1]]=ends[1]
 np.savez_compressed(H/'coast-cut10.npz',vertices=vv,triangles=np.array(tri),chain=np.array(chain));result=dict(result='LOWER_COAST_CUT_AT_18M',retained_faces=len(tri),boundary_points=len(chain),endpoint_adjustment_m=gaps.tolist(),chains=[len(c) for c in chains]);(H/'coast-cut10.json').write_text(json.dumps(result,indent=2));return result
