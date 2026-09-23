"""Read-only screened surface blend with exact old section values at outer edges."""
from pathlib import Path
import json,numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
H=Path(__file__).parent;Q=H.with_name('arch-junction-local-v001');a=np.load(Q/'native-expectations.npz');v=a['vertices_cm'].astype(float)*.01;allf=a['triangles'];mat=a['material_indices'];ids=np.flatnonzero(mat>=5);f=allf[ids];vids=np.unique(f);lookup=np.full(len(v),-1,int);lookup[vids]=np.arange(len(vids));t=lookup[f];p=v[vids];label=(mat[ids]==6).astype(float);area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5;mass=np.bincount(t.ravel(),weights=np.repeat(area/3,3),minlength=len(p));data=np.bincount(t.ravel(),weights=np.repeat(area*label/3,3),minlength=len(p));edges={};ii=[];jj=[];ww=[]
for k,l in ((0,1),(1,2),(2,0)):
 e=t[:,[k,l]];w=area/(3*np.sum((p[e[:,0]]-p[e[:,1]])**2,axis=1));ii.extend(e[:,0]);jj.extend(e[:,1]);ww.extend(w)
 for row,edge in enumerate(np.sort(e,axis=1)):edges.setdefault(tuple(edge),[]).append(row)
boundary={};boundary_edges=[]
for edge,rows in edges.items():
 if len(rows)==1:
  boundary_edges.append((edge,rows[0]))
  for point in edge:boundary.setdefault(point,set()).add(label[rows[0]])
fixed=np.array(sorted(boundary));conflict=np.array([i for i in fixed if len(boundary[i])>1]);fixed_values=np.array([sum(boundary[i])/len(boundary[i]) for i in fixed]);ii=np.array(ii);jj=np.array(jj);ww=np.array(ww);adj=coo_matrix((np.r_[ww,ww],(np.r_[ii,jj],np.r_[jj,ii])),shape=(len(p),len(p))).tocsr();lap=diags(np.array(adj.sum(axis=1)).ravel())-adj;A=diags(mass)+1.2**2*lap;free=np.setdiff1d(np.arange(len(p)),fixed);field=np.zeros(len(p));field[fixed]=fixed_values;field[free]=spsolve(A[free][:,free],data[free]-A[free][:,fixed]@fixed_values);assert field.min()>=-1e-8 and field.max()<=1+1e-8
corner=field[t].astype(np.float32)
# At vertices where two external section values conflict, retain the old value per
# corner. This unavoidable inherited discontinuity is confined to their incident fan.
for point in conflict:
 rows,cols=np.where(t==point);corner[rows,cols]=label[rows]
for edge,row in boundary_edges:
 for point in edge:assert corner[row,np.flatnonzero(t[row]==point)[0]]==label[row]
jumps=[]
for edge,rows in edges.items():
 if len(rows)!=2:continue
 vals=[np.array([corner[row,np.flatnonzero(t[row]==point)[0]] for point in edge]) for row in rows];jump=float(np.max(np.abs(vals[0]-vals[1])))
 if jump:jumps.append(dict(vertices=vids[list(edge)].tolist(),faces=ids[rows].tolist(),jump=jump,positions_m=p[list(edge)].tolist()))
np.savez_compressed(H/'selector-proposal.npz',face_ids=ids,corner_selector=corner,vertex_ids=vids,vertex_selector=field.astype(np.float32),conflicting_boundary_vertices=vids[conflict])
r=dict(result='CONTINUOUS_SELECTOR_PREPARED',faces=len(ids),vertices=len(vids),screening_length_m=1.2,outer_edges=len(boundary_edges),outer_vertices=len(fixed),conflicting_boundary_vertices=vids[conflict].tolist(),outer_edge_section_values_exact=True,remaining_discontinuous_edges=jumps,scope='A shared screened surface scalar replaces Original section selection inside wet slots. Exact original values on outer edges; only inherited contradictory boundary-point fans retain corner discontinuities. UV0,UV1.x and all geometry/material assignment unchanged.')
(H/'selector-proposal.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='remaining_discontinuous_edges'}));print('remaining',len(jumps))
