"""Read-only test of actual43 inner-wall patch projections before any remeshing."""
from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;S=H.with_name('cliff-cage-v043')
def run():
 records=[]
 for sector in ('04','05'):
  d=np.load(S/('SM_Island02_Sector_'+sector+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xyz=v[f].astype(float);u=-xyz[:,:,1];z=xyz[:,:,2];inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;ancestry=np.all(inner[d['before_triangles']],axis=1);wall=ancestry[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
  for limits in [(170.5,208,10,33),(172,205,12,30)]:
   a,b,c,e=limits;mask=wall&np.all((u>a)&(u<b)&(z>c)&(z<e)&(xyz[:,:,0]<60),axis=1);ids=np.flatnonzero(mask);tri=f[ids];p=xyz[ids];projected=-np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,0]
   edges,inverse,count=np.unique(np.sort(np.r_[tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]],axis=1),axis=0,return_inverse=True,return_counts=True);boundary=edges[count==1];vertices=np.unique(tri);degree=np.bincount(boundary.ravel(),minlength=len(v));boundary_ids=np.unique(boundary);row=dict(sector=sector,limits_yz_m=limits,faces=len(tri),vertices=len(vertices),edges=len(edges),euler_characteristic=int(len(vertices)-len(edges)+len(tri)),boundary_edges=len(boundary),nonmanifold_edges=int((count>2).sum()),nonpositive_projected_faces=int((projected<=0).sum()),minimum_projected_twice_area_m2=float(projected.min()),boundary_degree_histogram={str(int(k)):int(np.sum(degree[boundary_ids]==k)) for k in np.unique(degree[boundary_ids])},boundary_crossings=None,loops=None)
   if np.all(degree[boundary_ids]==2):
    graph={int(k):[] for k in boundary_ids}
    for x,y in boundary:graph[int(x)].append(int(y));graph[int(y)].append(int(x))
    unseen=set(graph);loops=[]
    while unseen:
     start=min(unseen);loop=[];at=start;prior=None
     while True:
      loop.append(at);unseen.discard(at);nxt=next(k for k in graph[at] if k!=prior);prior,at=at,nxt
      if at==start:break
     loops.append(loop)
    row['loops']=[len(loop) for loop in loops];crossings=[]
    for loop in loops:
     points=v[loop][:,[1,2]].astype(float);a=points;b=np.roll(points,-1,axis=0)
     def cross(x,y):return x[...,0]*y[...,1]-x[...,1]*y[...,0]
     for i in range(len(loop)):
      j=np.arange(i+1,len(loop));j=j[(j!=i+1)&~((i==0)&(j==len(loop)-1))]
      if not len(j):continue
      hit=(cross(b[i]-a[i],a[j]-a[i])*cross(b[i]-a[i],b[j]-a[i])<0)&(cross(b[j]-a[j],a[i]-a[j])*cross(b[j]-a[j],b[i]-a[j])<0)
      crossings.extend([[int(i),int(k)] for k in j[hit]])
    row['boundary_crossings']=crossings
   row['candidate_simple_positive_disk']=bool(row['nonpositive_projected_faces']==0 and row['nonmanifold_edges']==0 and row['euler_characteristic']==1 and row['loops'] and len(row['loops'])==1 and not row['boundary_crossings']);records.append(row)
 out=dict(result='LOCAL_PROJECTION_SURVEY_ONLY',records=records,note='No vertices, triangles or scene changed. Strict orientation, simple boundary and disk topology are prerequisites to a controlled local remesh; no global43 projection is assumed valid.');(H/'local-projection-survey.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
