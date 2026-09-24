"""Selective irregular convex rock masses and terminating fracture groups."""
import numpy as np
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def polyhedron(points,m):
 local=points-np.array(m['c']);poly=np.array(m['poly']);height=np.full(len(points),np.inf)
 for j,(a,b) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
  e=b-a;distance=(e[0]*(local[:,1]-a[1])-e[1]*(local[:,0]-a[0]))/np.linalg.norm(e);height=np.minimum(height,distance*m['slopes'][j])
 for slope in m['front']:height=np.minimum(height,m['depth']+local@np.array(slope))
 return np.maximum(0,height)
def feature_segments(q):
 """Exact convex-facet boundaries, plus local secondary fracture break lines."""
 segments=[]
 def clip(poly,plane):
  out=[]
  for a,b in zip(poly,np.roll(poly,-1,axis=0)):
   da=plane[0]*a[0]+plane[1]*a[1]+plane[2];db=plane[0]*b[0]+plane[1]*b[1]+plane[2]
   if da<=1e-10:out.append(a)
   if (da<0<db) or (db<0<da):out.append(a+(b-a)*(da/(da-db)))
  return np.array(out).reshape(-1,2)
 p=q['fractured_masses']
 for m in p['outcrops']:
  poly=np.array(m['poly']);planes=[]
  for j,(a,b) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
   e=b-a;k=m['slopes'][j]/np.linalg.norm(e);planes.append(np.array([-e[1]*k,e[0]*k,(e[1]*a[0]-e[0]*a[1])*k]))
  planes += [np.r_[s,m['depth']] for s in m['front']]
  for i,plane in enumerate(planes):
   region=clip(poly,-plane)
   for j,other in enumerate(planes):
    if j!=i and len(region)>=3:region=clip(region,plane-other)
   if len(region)>=3:
    region+=np.array(m['c']);segments.extend((a,b) for a,b in zip(region,np.roll(region,-1,axis=0)) if np.linalg.norm(b-a)>1e-7)
 if p['study']=='fractured':
  for m in p['fractures']:
   u=np.array(m['direction'],float);u/=np.linalg.norm(u);n=np.array([-u[1],u[0]]);c=np.array(m['c']);a=m['length']/2;w=m['width']
   for across in (-w,0,w):segments.append((c-u*a+n*across,c+u*a+n*across))
   for along in (-a,-a+1.2,a-1.2,a):segments.append((c+u*along-n*w,c+u*along+n*w))
  for m in p['ledges']:
   c=np.array(m['c']);u=np.array([1,m['tilt']]);z=np.array([0,1]);a=m['length']/2
   for h in (-.48,.135,.55):segments.append((c-u*a+z*h,c+u*a+z*h))
   for y in (-a,-a*.67,a*.67,a):segments.append((c+u*y-z*.48,c+u*y+z*.55))
 # Adjacent facets share lines. Merge their collinear intervals before CDT so
 # float32 conversion cannot turn coincident constraints into microscopic strips.
 groups={}
 for a,b in segments:
  u=(b-a)/np.linalg.norm(b-a)
  if u[0]<-1e-10 or (abs(u[0])<=1e-10 and u[1]<0):u=-u
  n=np.array([-u[1],u[0]]);offset=float(n@a);key=tuple(np.round(np.r_[n,offset],7))
  if key not in groups:groups[key]=[u,n,offset,[]]
  gu,gn,go,ranges=groups[key];ranges.append(sorted([float(gu@a),float(gu@b)]))
 merged=[]
 for u,n,offset,ranges in groups.values():
  intervals=[]
  for lo,hi in sorted(ranges):
   if intervals and lo<=intervals[-1][1]+1e-6:intervals[-1][1]=max(intervals[-1][1],hi)
   else:intervals.append([lo,hi])
  merged.extend((n*offset+u*lo,n*offset+u*hi) for lo,hi in intervals)
 return merged
def displacement(q,v):
 p=q['fractured_masses'];x=v[:,0];y=-v[:,1];z=v[:,2];points=np.c_[y,z]
 support=smooth(p['y_support'][0],p['y_support'][0]+p['y_fade'],y)*(1-smooth(p['y_support'][1]-p['y_fade'],p['y_support'][1],y))*smooth(p['z_support'][0],p['z_support'][0]+p['z_fade'],z)*(1-smooth(p['z_support'][1]-p['z_fade'],p['z_support'][1],z))*(1-smooth(p['x_full'],p['x_end'],x))
 primary=np.maximum.reduce([polyhedron(points,m) for m in p['outcrops']])
 if p['study']=='fractured':
  for m in p['fractures']:
   axis=np.array(m['direction'],float);axis/=np.linalg.norm(axis);local=points-np.array(m['c']);along=local@axis;across=local@np.array([-axis[1],axis[0]])
   cut=m['depth']*np.clip(1-abs(across)/m['width'],0,1)*np.clip((m['length']/2-abs(along))/1.2,0,1);primary=np.maximum(0,primary-cut)
  for m in p['ledges']:
   local=points-np.array(m['c']);t=local[:,0]/(m['length']/2);h=local[:,1]-m['tilt']*local[:,0]
   # Short asymmetric wedges with tapered ends; never repeated whole-wall rows.
   height=m['depth']*np.minimum(np.clip((h+.48)/.62,0,1),np.clip((.55-h)/.42,0,1))*np.clip((1-abs(t))/.33,0,1)
   primary+=height
 return -primary*support
