"""Flip interior diagonals of tiny boundary ears without moving any vertex."""
import numpy as np

def run(coords,triangles,boundary_count):
 p=coords.astype(np.float32).astype(float);f=triangles.copy();flips=[]
 def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
 def areas(t):
  q=p[t];return abs(cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))*.5
 boundary={tuple(sorted((i,(i+1)%boundary_count))) for i in range(boundary_count)}
 for iteration in range(64):
  aa=areas(f);bad=np.flatnonzero(aa<=1e-9)
  if not len(bad):return f,flips
  adj={}
  for i,t in enumerate(f):
   for a,b in zip(t,np.roll(t,-1)):adj.setdefault(tuple(sorted((int(a),int(b)))),[]).append(i)
  changed=False
  for i in bad:
   t=f[i];options=[]
   for a,b in zip(t,np.roll(t,-1)):
    edge=tuple(sorted((int(a),int(b))))
    if edge in boundary or len(adj[edge])!=2:continue
    j=next(k for k in adj[edge] if k!=i);c=next(int(k) for k in t if k not in edge);d=next(int(k) for k in f[j] if k not in edge)
    if tuple(sorted((c,d))) in adj:continue
    # Strict convexity makes the flip interior to the same pair of triangles.
    if cross(p[b]-p[a],p[c]-p[a])*cross(p[b]-p[a],p[d]-p[a])>=0:continue
    if cross(p[d]-p[c],p[a]-p[c])*cross(p[d]-p[c],p[b]-p[c])>=0:continue
    nf=np.array([[c,d,a],[d,c,b]],dtype=f.dtype);newareas=areas(nf)
    if newareas.min()<=max(1e-9,min(aa[i],aa[j])):continue
    oldsign=np.sign(cross(p[t[1]]-p[t[0]],p[t[2]]-p[t[0]]))
    for k in range(2):
     if np.sign(cross(p[nf[k,1]]-p[nf[k,0]],p[nf[k,2]]-p[nf[k,0]]))!=oldsign:nf[k]=nf[k,[0,2,1]]
    assert abs(newareas.sum()-aa[[i,j]].sum())<1e-8
    options.append((float(newareas.min()),j,nf,edge))
   if options:
    score,j,nf,edge=max(options,key=lambda x:x[0]);f[[i,j]]=nf;flips.append(dict(faces=[int(i),int(j)],old_diagonal=list(edge),new_min_area_m2=score));changed=True;break
  assert changed,dict(tiny_cap_faces=bad.tolist(),minimum_area_m2=float(aa.min()))
 raise AssertionError('Cap flip iteration bound exceeded')
