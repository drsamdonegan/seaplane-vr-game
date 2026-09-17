"""Inspect larger wall domains in actual saved47; no scene or source mutation."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v047')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
 records=[]
 for sector in ['04','05']:
  d=np.load(S/('SM_Island02_Sector_'+sector+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xyz=v[f].astype(float);uv=np.stack([-xyz[:,:,1],xyz[:,:,2]],axis=2);inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;wall=np.all(inner[d['before_triangles']],axis=1)[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False;projected=cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]);core=d['remesh45_new_faces']
  for name,limits in [('old',(170.5,208,10,33)),('left',(168.25,208,10,33)),('roomy',(168.25,210,8,35)),('tall',(168.25,208,7,38)),('full',(167,217,5,39))]:
   a,b,c,e=limits;mask=wall&np.all((uv[:,:,0]>a)&(uv[:,:,0]<b)&(uv[:,:,1]>c)&(uv[:,:,1]<e)&(xyz[:,:,0]<64),axis=1);ids=np.flatnonzero(mask);tri=f[ids];edges,count=np.unique(np.sort(np.r_[tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]],axis=1),axis=0,return_counts=True);boundary=edges[count==1];degree=np.bincount(boundary.ravel(),minlength=len(v));unique=np.unique(boundary);r=dict(sector=sector,name=name,limits_yz_m=limits,faces=len(tri),new47_faces_covered=int(mask[core].sum()),new47_faces_total=len(core),euler=int(len(np.unique(tri))-len(edges)+len(tri)),nonpositive_faces=int((projected[ids]<=0).sum()),boundary_edges=len(boundary),bad_boundary_degrees=int((degree[unique]!=2).sum()),nonmanifold_edges=int((count>2).sum()),loops=None,inclusive_boundary_crossings=None,fold_bounds_yz=None)
   bad=ids[projected[ids]<=0]
   if len(bad):r['fold_bounds_yz']=[uv[bad].reshape(-1,2).min(0).tolist(),uv[bad].reshape(-1,2).max(0).tolist()]
   if not r['bad_boundary_degrees']:
    graph={int(k):[] for k in unique}
    for i,j in boundary:graph[int(i)].append(int(j));graph[int(j)].append(int(i))
    unseen=set(graph);loops=[]
    while unseen:
     start=min(unseen);loop=[];at=start;prev=None
     while True:
      loop.append(at);unseen.discard(at);nxt=next(k for k in graph[at] if k!=prev);prev,at=at,nxt
      if at==start:break
     loops.append(loop)
    r['loops']=[len(x) for x in loops];hits=[]
    for li,loop in enumerate(loops):
     p=np.c_[-v[loop,1],v[loop,2]].astype(float)
     for i,a in enumerate(p):
      b=p[(i+1)%len(p)];js=np.arange(i+2,len(p));js=js[~((i==0)&(js==len(p)-1))];c=p[js];e=p[(js+1)%len(p)];bounds=np.all(np.maximum(np.minimum(a,b),np.minimum(c,e))<=np.minimum(np.maximum(a,b),np.maximum(c,e)),axis=1);hit=bounds&(cross(b-a,c-a)*cross(b-a,e-a)<=0)&(cross(e-c,a-c)*cross(e-c,b-c)<=0);hits.extend([[li,int(i),int(j)] for j in js[hit]])
    r['inclusive_boundary_crossings']=hits
   r['simple_positive_disk']=bool(r['euler']==1 and r['nonpositive_faces']==0 and r['bad_boundary_degrees']==0 and r['nonmanifold_edges']==0 and r['loops'] and len(r['loops'])==1 and not r['inclusive_boundary_crossings']);records.append(r)
 out=dict(result='LARGER47_DOMAIN_SURVEY',records=records,source_sha256=json.loads((S/'manifest.json').read_text())['source_sha256'],mutation=False);(H/'domain-survey.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
