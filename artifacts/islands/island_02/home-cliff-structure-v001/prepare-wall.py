"""Extend the tested measured section across the existing exposed upper wall."""
from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates
H=Path(__file__).absolute().parent;P=H.with_name('home-wooded-relief-v001');S=H.with_name('cliff-scan-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
d=dict(np.load(P/'geometry02.npz'));v=d['vertices'].astype(float);f=d['triangles'];mat=d['material_indices'];rock=np.unique(f[mat==1]);soil=np.unique(f[mat==0]);e=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);u,c=np.unique(e,axis=0,return_counts=True);b=np.unique(u[c==1]);locked=np.union1d(soil,b)
xy=v[:,:2]-[0,195.25];radius=np.linalg.norm(xy,axis=1);a=np.degrees(np.arctan2(xy[:,1],xy[:,0]));chart=np.c_[np.radians(a)*290,v[:,2]];dist=cKDTree(chart[locked]).query(chart,workers=4)[0]
stations=np.linspace(-56,82,1381);fits=[];tops=[]
for angle in stations:
 ids=rock[np.argsort(abs(a[rock]-angle))[:220]]
 fits.append(np.polyfit(v[ids,2],radius[ids],1));tops.append(float(v[ids,2].max()))
fits=gaussian_filter1d(np.array(fits),1.2,axis=0,mode='nearest');tops=gaussian_filter1d(np.array(tops),2,mode='nearest');base=np.interp(a,stations,fits[:,0])*v[:,2]+np.interp(a,stations,fits[:,1]);top=np.interp(a,stations,tops)
scan=S/'coastal-erosion.npz';assert sha(scan)==json.loads((S/'manifest.json').read_text())['field_sha256'];q=np.load(scan);field=gaussian_filter(q['relief_m'],sigma=(10,16),mode='nearest')
# Overlapping measured charts, differing crops and direction; no analytic layers.
# Thirty metre blends avoid repeated identical borders or chart cuts.
relief=np.zeros(len(v));total=np.zeros(len(v));charts=[]
for i,center in enumerate(np.arange(-55,91,14)):
 local=(a-center)/20+.5;w=smooth(local/.18)*smooth((1-local)/.18)
 x=np.clip(local,0,1)
 if i%2:x=1-x
 x=x*(.82+(i%3)*.07)+(i%3)*.015
 z=np.clip((v[:,2]-18)/np.maximum(top-18,1),0,1);z=z*(.84+(i%4)*.045)+(i%3)*.015
 sampled=map_coordinates(field,[z*191,x*1023],order=1,mode='nearest');relief+=w*sampled;total+=w;charts.append(dict(center_deg=float(center),reverse_x=bool(i%2)))
relief/=np.maximum(total,1e-9)
weight=smooth((a+56)/4)*smooth((82-a)/4)*smooth(dist/2.8);weight[locked]=0;weight[np.setdiff1d(np.arange(len(v)),rock)]=0
# Three retained lip triangles turn back into the soil cut. Preserve those joins
# and feather into the continuous cliff, rather than fold the original cap.
lip_anchors=np.array([110163,110675,110735]);lip_distance=cKDTree(v[lip_anchors]).query(v,workers=4)[0];weight*=smooth(lip_distance/3.0)
delta=weight*(.85*(base-radius)+.16*relief);nv=v.copy();nv[:,:2]+=xy/np.maximum(radius[:,None],1)*delta[:,None];nv=nv.astype(np.float32)
before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);after=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);area=np.linalg.norm(before,axis=1);na=np.linalg.norm(after,axis=1);valid=area>1e-8;cos=(before*after).sum(1)/np.maximum(area*na,1e-20)
assert np.all(cos[valid]>.1),(float(cos[valid].min()),int((cos[valid]<.1).sum()));assert np.all(na[valid]/area[valid]>.15)
assert np.array_equal(nv[locked],v[locked].astype(np.float32)) and np.array_equal(nv[:,2],v[:,2].astype(np.float32))
normals=np.zeros_like(v)
for k in range(3):np.add.at(normals,f[:,k],after)
normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-20);changed=np.linalg.norm(nv-v.astype(np.float32),axis=1)>0;normals[~changed]=d['normals'][~changed]
out=H/'wall-upper.npz';np.savez_compressed(out,vertices=nv,previous_vertices=v.astype(np.float32),triangles=f,normals=normals,material_indices=mat,singular_vertex=d['singular_vertex'])
row=dict(key='upper',vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),max_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),minimum_face_normal_dot=float(cos[valid].min()),minimum_area_ratio=float((na[valid]/area[valid]).min()),geometry_file=out.name,sha256=sha(out))
r=dict(result='MEASURED_UPPER_CLIFF_WALL',meshes=[row],source_sha256=sha(P/'HomeWoodedRelief03.blend'),scan_sha256=sha(scan),source_scan='coastal_cliff_04',angle_range_deg=[-56,82],soil_vertices_exact=len(soil),boundary_vertices_exact=len(b),z_exact=True,lower_coast_exact=True,vegetation_unchanged=True,art_accepted=False)
(H/'wall-proposal.json').write_text(json.dumps(r,indent=2));(H/'wall-design.json').write_text(json.dumps(dict(scope='Upper-cliff bedding reduction with overlapping measured limestone charts, preserving soil, boundaries, lower coast and all vegetation.',scan=str(scan),scan_sha256=sha(scan),charts=charts,relief_scale=.16,scan_filter_sigma_samples=[10,16],old_bedding_removal=.85),indent=2));print(json.dumps(r))
