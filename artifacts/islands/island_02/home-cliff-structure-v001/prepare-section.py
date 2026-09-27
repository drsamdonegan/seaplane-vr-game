"""Replace one upper-wall relief section with a single measured limestone chart."""
from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates
H=Path(__file__).parent;P=H.with_name('home-wooded-relief-v001');S=H.with_name('cliff-scan-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def boundary(f):
 e=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);u,c=np.unique(e,axis=0,return_counts=True);return np.unique(u[c==1])
d=dict(np.load(P/'geometry02.npz'));v=d['vertices'].astype(float);f=d['triangles'];mat=d['material_indices'];rock=np.unique(f[mat==1]);soil=np.unique(f[mat==0]);b=boundary(f);locked=np.union1d(soil,b)
xy=v[:,:2]-[0,195.25];radius=np.linalg.norm(xy,axis=1);a=np.degrees(np.arctan2(xy[:,1],xy[:,0]));chart=np.c_[np.radians(a)*290,v[:,2]];edge=cKDTree(chart[locked]);dist=edge.query(chart,workers=4)[0]
stations=np.linspace(8,27,191);fits=[];tops=[]
for angle in stations:
 ids=rock[abs(a[rock]-angle)<.28];assert len(ids)>70
 fits.append(np.polyfit(v[ids,2],radius[ids],1));tops.append(float(v[ids,2].max()))
fits=gaussian_filter1d(np.array(fits),1.2,axis=0,mode='nearest');tops=gaussian_filter1d(np.array(tops),2,mode='nearest')
base=np.interp(a,stations,fits[:,0])*v[:,2]+np.interp(a,stations,fits[:,1]);top=np.interp(a,stations,tops)
scan=S/'coastal-erosion.npz';assert sha(scan)==json.loads((S/'manifest.json').read_text())['field_sha256'];q=np.load(scan)
# One continuous crop: no repeated or reflected strip and no analytic bedding waves.
tx=np.clip((a-10)/15,0,1)*(len(q['x_m'])-1);tz=np.clip((v[:,2]-18)/np.maximum(top-18,1),0,1)*(len(q['z_m'])-1)
# Filter scan-ray depth discontinuities below the target mesh's sampling scale.
# The chart remains one continuous measured surface, with no procedural bands.
field=gaussian_filter(q['relief_m'],sigma=(10.0,16.0),mode='nearest')
relief=map_coordinates(field,[tz,tx],order=1,mode='nearest')
weight=smooth((a-10)/4)*smooth((25-a)/4)*smooth(dist/2.8);weight[locked]=0;weight[np.setdiff1d(np.arange(len(v)),rock)]=0
delta=weight*(.85*(base-radius)+.16*relief);nv=v.copy();nv[:,:2]+=xy/np.maximum(radius[:,None],1)*delta[:,None];nv=nv.astype(np.float32)
before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);after=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);area=np.linalg.norm(before,axis=1);na=np.linalg.norm(after,axis=1);valid=area>1e-8;cos=(before*after).sum(1)/np.maximum(area*na,1e-20)
assert np.all(cos[valid]>.1),float(cos[valid].min());assert np.all(na[valid]/area[valid]>.15)
assert np.array_equal(nv[locked],v[locked].astype(np.float32)) and np.array_equal(nv[:,2],v[:,2].astype(np.float32))
normals=np.zeros_like(v)
for k in range(3):np.add.at(normals,f[:,k],after)
normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-20);changed=np.linalg.norm(nv-v.astype(np.float32),axis=1)>0;normals[~changed]=d['normals'][~changed]
out=H/'section-upper.npz';np.savez_compressed(out,vertices=nv,previous_vertices=v.astype(np.float32),triangles=f,normals=normals,material_indices=mat,singular_vertex=d['singular_vertex'])
row=dict(key='upper',vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),max_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),minimum_face_normal_dot=float(cos[valid].min()),minimum_area_ratio=float((na[valid]/area[valid]).min()),geometry_file=out.name,sha256=sha(out))
r=dict(result='SINGLE_MEASURED_UPPER_CLIFF_SECTION',meshes=[row],source_sha256=sha(P/'HomeWoodedRelief03.blend'),scan_sha256=sha(scan),source_scan='coastal_cliff_04',angle_range_deg=[10,25],full_weight_range_deg=[14,21],core_width_m=35.4,soil_vertices_exact=len(soil),boundary_vertices_exact=len(b),z_exact=True,lower_coast_exact=True,vegetation_unchanged=True,art_accepted=False)
(H/'section-proposal.json').write_text(json.dumps(r,indent=2));(H/'section-design.json').write_text(json.dumps(dict(scope='One upper-cliff study, replacing regular bedding with a continuous measured coastal_cliff_04 erosion chart. Soil, boundaries, lower coast and vegetation unchanged.',scan=str(scan),scan_sha256=sha(scan),core_width_m=35.4,relief_scale=.16,scan_filter_sigma_samples=[10,16],old_bedding_removal=.85),indent=2));print(json.dumps(r))
