"""Read-only coupled-wall tessellation study in physical bedding coordinates."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
 q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256'];assert not (H/'resampled-study.npz').exists()
 closure=runpy.run_path(str(H.with_name('cliff-cage-v039')/'shared-closure.py'));vertices=[];charts=[];faces=[];walls=[];offset=0
 for sector in ('04','05'):
  name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;parent=np.all(inner[d['before_triangles']],axis=1);caps=closure['masks'](name,d['before_triangles']);parent[caps[0]|caps[1]]=False;n=len(f)-int(d['common_cap_face_count']);vertices.append(v);charts.append(d['stable_chart']);faces.append(f[:n]+offset);walls.append(parent[d['parent_faces'][:n]]);offset+=len(v)
 # Exact coincident coordinates sew the two source walls for this union study.
 v,first,inverse=np.unique(np.vstack(vertices),axis=0,return_index=True,return_inverse=True);f=inverse[np.vstack(faces)];wall=np.concatenate(walls);physical=np.c_[-v[:,1],v[:,2]].astype(float);tri=physical[f];chart=np.vstack(charts)[first];xy=chart[:,:2]*[1,-1]-[0,161.16];u=(np.arctan2(xy[:,1],xy[:,0])-np.deg2rad(28))*65;coords=np.c_[u,chart[:,2]]
 select=wall&np.all((tri[:,:,0]>170.0)&(tri[:,:,0]<215.5)&(tri[:,:,1]>6.3)&(tri[:,:,1]<37.7),axis=1)
 def largest_component(mask):
  ids=np.flatnonzero(mask);faces=f[ids];ed=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);own=np.tile(np.arange(len(faces)),3);order=np.lexsort((ed[:,1],ed[:,0]));ed=ed[order];own=own[order];same=np.all(ed[:-1]==ed[1:],axis=1);pairs=np.c_[own[:-1][same],own[1:][same]];parent=np.arange(len(faces))
  def root(a):
   while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
   return a
  for a,b in pairs:
   a=root(a);b=root(b)
   if a!=b:parent[b]=a
  roots=np.array([root(i) for i in range(len(faces))]);keys,counts=np.unique(roots,return_counts=True);keep=roots==keys[np.argmax(counts)];out=np.zeros_like(mask);out[ids[keep]]=True;return out,sorted(counts.tolist(),reverse=True)
 select,components=largest_component(select)
 # A face subset near coarse old boundaries can have ears touching only at a
 # vertex. Withdraw those local ears until the interface is an actual disk.
 # Only the replacement mask changes; source geometry is not modified.
 pruning=[]
 for iteration in range(40):
  sf=f[select];direct=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);ee,cc=np.unique(np.sort(direct,axis=1),axis=0,return_counts=True);boundary=ee[cc==1];assert np.all(cc<=2);adjacency={}
  for a,b in boundary:adjacency.setdefault(int(a),[]).append(int(b));adjacency.setdefault(int(b),[]).append(int(a))
  bad=[dict(vertex=k,position=v[k].tolist(),degree=len(x),neighbours=x) for k,x in adjacency.items() if len(x)!=2]
  if not bad:break
  ids=np.array([b['vertex'] for b in bad]);trim=select&np.any(np.isin(f,ids),axis=1);pruning.append(dict(bad_vertices=len(bad),faces_withdrawn=int(trim.sum())));select[trim]=False
 write(H/'chart-boundary-diagnostic.json',dict(selected_faces=int(select.sum()),boundary_edges=len(boundary),bad_vertices=bad,initial_component_faces=components,pruning=pruning,source_unchanged=not bpy.data.is_dirty))
 assert not bad,bad[:8];remaining=set(adjacency);loops=[]
 while remaining:
  start=min(remaining);loop=[start];previous=None;at=start
  while True:
   nxt=next(x for x in adjacency[at] if x!=previous)
   if nxt==start:break
   loop.append(nxt);previous,at=at,nxt;assert len(loop)<=len(adjacency)
  remaining-=set(loop);loops.append(loop)
 write(H/'chart-survey.json',dict(result='COUPLED_WALL_PATCH_SURVEY',source_unchanged=True,selected_faces=int(select.sum()),loops=[len(x) for x in loops],boundary_edges=len(boundary),selected_bounds=[coords[np.unique(sf)].min(0).tolist(),coords[np.unique(sf)].max(0).tolist()]))
 assert len(loops)==1,'Coupled patch must be one disk'
 loop=np.array(loops[0]);poly=coords[loop]
 if np.sum(cross(poly,np.roll(poly,-1,axis=0)))<0:loop=loop[::-1];poly=poly[::-1]
 centre=poly.mean(0)
 crossing=[]
 for i,(a,b) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
  js=np.arange(i+2,len(poly));js=js[js!=(i-1)%len(poly)];c=poly[js];d=poly[(js+1)%len(poly)];den=cross(b-a,d-c);valid=abs(den)>1e-14;u=np.zeros(len(js));w=u.copy();u[valid]=cross(c[valid]-a,d[valid]-c[valid])/den[valid];w[valid]=cross(c[valid]-a,b-a)/den[valid];crossing.extend([[i,int(j)] for j in js[valid&(u>1e-8)&(u<1-1e-8)&(w>1e-8)&(w<1-1e-8)]])
 write(H/'chart-projection.json',dict(boundary_proper_crossings=crossing,minimum_projected_boundary_edge_m=float(np.linalg.norm(poly-np.roll(poly,-1,axis=0),axis=1).min()),negative_projected_source_faces=int((cross(coords[sf][:,1]-coords[sf][:,0],coords[sf][:,2]-coords[sf][:,0])<0).sum())))
 r=json.loads((H/'chart-projection.json').read_text());r.update(result='READ_ONLY_STABLE_CHART_FEASIBILITY',source_unchanged=not bpy.data.is_dirty,source_sha256=sha(source),physical_boundary_crossings=json.loads((H/'resample-projection.json').read_text())['boundary_proper_crossings'],scope='Projection check only. New chart sampling, physical XYZ interpolation, seam reconstruction and native qualification are not performed.')
 write(H/'chart-projection.json',r);return r
