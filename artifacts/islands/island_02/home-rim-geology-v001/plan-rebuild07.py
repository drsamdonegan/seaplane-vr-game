from pathlib import Path
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 assert not bpy.data.is_dirty
 d=np.load(H/'upper-band-plan05.npz');v=d['vertices'];f=d['triangles'];boundary=d['boundary_vertices'];ba=np.arctan2(v[boundary,1]-195.25,v[boundary,0]);order=np.argsort(ba);boundary=boundary[order];ba=ba[order];br=np.linalg.norm(v[boundary,:2]-[0,195.25],axis=1)
 tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);angles=np.linspace(ba.min(),ba.max(),1301);height=[]
 for a in angles:
  axis=Vector((math.cos(a),math.sin(a),0));r0=np.interp(a,ba,br);top=np.interp(a,ba,v[boundary,2])
  for z in np.arange(top+.1,52,.2):
   p,n,face,dist=tree.ray_cast(Vector((axis.x*600,195.25+axis.y*600,z)),-axis,600)
   if p and 600-dist>r0-6 and n.z<.92:top=z
  height.append(top-.30)
 height=np.array(height);taper=smooth((angles-ba.min())/.07)*smooth((ba.max()-angles)/.07);height=np.interp(angles,ba,v[boundary,2])-1+taper*(height-np.interp(angles,ba,v[boundary,2])+1)
 va=np.arctan2(v[:,1]-195.25,v[:,0]);rad=np.linalg.norm(v[:,:2]-[0,195.25],axis=1);phi=np.maximum(v[:,2]-np.interp(va,angles,height),np.interp(va,ba,br)-14-rad);phi[(va<ba.min())|(va>ba.max())]=1
 vv=v.tolist();tri=[];cut_edges=[];cache={}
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
   tri.extend([(row[0],row[k],row[k+1]) for k in range(1,len(row)-1)])
   cuts=[k for k in row if k>=len(v)]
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
   assert len(nxt)==1 or len(chain)==1,(chain[-1],nxt)
   chain.append(nxt[0]);seen.add(nxt[0])
  chains.append(chain)
 # Trace the removed physical perimeter in its actual edge order.
 e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);u,ct=np.unique(e,axis=0,return_counts=True);bedges=[]
 for a,b in u[ct==1]:
  if phi[a]<0 and phi[b]<0:bedges.append((int(a),int(b)))
  elif (phi[a]<0)!=(phi[b]<0):bedges.append((int(a) if phi[a]<0 else int(b),cache[tuple(sorted((int(a),int(b))))]))
 badj={}
 for a,b in bedges:badj.setdefault(a,[]).append(b);badj.setdefault(b,[]).append(a)
 import heapq
 mainchain=max(chains,key=len);start,end=mainchain[0],mainchain[-1];queue=[(0,start)];cost={start:0};prev={}
 while queue:
  length,k=heapq.heappop(queue)
  if k==end:break
  if length>cost[k]:continue
  for j in badj.get(k,[]):
   value=length+float(np.linalg.norm(np.array(vv[k])-vv[j]))
   if value<cost.get(j,1e30):cost[j]=value;prev[j]=k;heapq.heappush(queue,(value,j))
 assert end in cost,'No continuous physical boundary path'
 bottom=[end]
 while bottom[-1]!=start:bottom.append(prev[bottom[-1]])
 bottom.reverse();(H/'physical-boundary07.json').write_text(json.dumps(dict(top=mainchain,bottom=bottom,unused_edges=len(bedges)-len(bottom)+1,length_m=cost[end])))
 vv=np.array(vv);proof=[]
 for chain in chains:
  a=np.arctan2(vv[chain,1]-195.25,vv[chain,0]);proof.append(dict(vertices=len(chain),ends=[len(adj[chain[0]]),len(adj[chain[-1]])],angle_range=[float(a.min()),float(a.max())],angle_backtracks=int(min(sum(np.diff(a)<-1e-5),sum(np.diff(a)>1e-5))),height_range=[float(vv[chain,2].min()),float(vv[chain,2].max())]))
 np.savez_compressed(H/'rebuild-plan07.npz',vertices=vv,triangles=np.array(tri),original_vertices=v,original_faces=f,boundary=boundary,angles=angles,heights=height,cut_edges=np.array(cut_edges),phi=phi)
 (H/'cut-chains07.json').write_text(json.dumps(chains));result=dict(result='COAST_CUT_INSPECTED',remaining_triangles=len(tri),cut_chains=proof);(H/'rebuild-plan07.json').write_text(json.dumps(result,indent=2));return result
