"""Survey actual49 geometry for lower-apron and adjoining-wall charts; read only."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v049')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
 source=S/'DriftwoodCove_CliffCage.blend'
 with source.open('rb') as stream:source_sha=hashlib.file_digest(stream,'sha256').hexdigest()
 assert source_sha==json.loads((S/'manifest.json').read_text())['source_sha256'];rows=[]
 for sector in ['04','05']:
  name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xyz=v[f].astype(float);inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;wall=np.all(inner[d['before_triangles']],axis=1)[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
  history=np.load(H.with_name('lagoon-shape-v002')/(name+'.npz'));xy=history['before_vertices'][:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);cap=np.zeros(len(history['before_triangles']),bool)
  for col in [0,144]:
   at=np.abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6;cap|=np.all(at[history['before_triangles']],axis=1)
  wall&=~cap[d['parent_faces']]
  for label,limits in [('base',(168.25,208,7,38,64)),('lower',(168.25,208,3.05,38,64)),('lower-right',(168.25,212,3.05,38,70)),('extended',(168.25,216,3.05,38,76)),('wide',(168.0,218,3.05,38,85))]:
   lo,hi,low,high,xmax=limits;mask=wall&np.all((-xyz[:,:,1]>lo)&(-xyz[:,:,1]<hi)&(xyz[:,:,2]>low)&(xyz[:,:,2]<high)&(xyz[:,:,0]<xmax),axis=1);ids=np.flatnonzero(mask);tri=f[ids];e,c=np.unique(np.sort(np.r_[tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]],axis=1),axis=0,return_counts=True);be=e[c==1];degree=np.bincount(be.ravel(),minlength=len(v));bu=np.unique(be);top=dict(euler=int(len(np.unique(tri))-len(e)+len(tri)),bad_boundary_degrees=int((degree[bu]!=2).sum()),nonmanifold_edges=int((c>2).sum()));loops=[]
   if not top['bad_boundary_degrees']:
    graph={int(i):[] for i in bu}
    for a,b in be:graph[int(a)].append(int(b));graph[int(b)].append(int(a))
    unseen=set(graph)
    while unseen:
     at=min(unseen);start=at;prev=None;loop=[]
     while True:
      loop.append(at);unseen.remove(at);nxt=next(k for k in graph[at] if k!=prev);prev,at=at,nxt
      if at==start:break
     loops.append(loop)
   for angle in [-45,-30,-20,-10,0,10,20,30,45]:
    rad=np.radians(angle);uv=np.c_[-np.cos(rad)*v[:,1]+np.sin(rad)*v[:,0],v[:,2]].astype(float);t=uv[tri];area=cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);r=dict(sector=sector,domain=label,limits=limits,angle_degrees=angle,faces=len(tri),current49_faces_covered=int(mask[d['remesh49_new_faces']].sum()),current49_faces=len(d['remesh49_new_faces']),boundary_edges=len(be),loops=[len(x) for x in loops],nonpositive_faces=int((area<=0).sum()),minimum_projected_twice_area=float(area.min()),**top);r['boundary_crossings']=None
    if r['nonpositive_faces']==0 and top['euler']==1 and len(loops)==1 and not top['bad_boundary_degrees']:
     p=uv[loops[0]];hits=[]
     for i,a in enumerate(p):
      b=p[(i+1)%len(p)];js=np.arange(i+2,len(p));js=js[~((i==0)&(js==len(p)-1))];cc=p[js];dd=p[(js+1)%len(p)];bounds=np.all(np.maximum(np.minimum(a,b),np.minimum(cc,dd))<=np.minimum(np.maximum(a,b),np.maximum(cc,dd)),axis=1);hit=bounds&(cross(b-a,cc-a)*cross(b-a,dd-a)<=0)&(cross(dd-cc,a-cc)*cross(dd-cc,b-cc)<=0);hits.extend([[int(i),int(j)] for j in js[hit]])
     r['boundary_crossings']=hits
    r['simple_positive_disk']=bool(r['nonpositive_faces']==0 and top['euler']==1 and len(loops)==1 and not top['bad_boundary_degrees'] and r['boundary_crossings']==[]);rows.append(r)
  for label in ['base','lower','lower-right','extended','wide']:
   part=[r for r in rows if r['sector']==sector and r['domain']==label];best=min(part,key=lambda r:r['nonpositive_faces']);print(json.dumps(dict(sector=sector,domain=label,faces=best['faces'],valid_angles=[r['angle_degrees'] for r in part if r['simple_positive_disk']],best_folds=best['nonpositive_faces'],best_angle=best['angle_degrees'],euler=best['euler'],loops=best['loops'])),flush=True)
 out=dict(result='SOURCE49_LOWER_TRANSITION_DOMAIN_SURVEY',source_sha256=source_sha,mutation=False,records=rows);(H/'domain-survey.json').write_text(json.dumps(out,indent=2)+'\n');return out
if __name__=='__main__':run()
