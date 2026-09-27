"""Prepare a deterministic source-space shape proposal; does not edit Blender or Unreal."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

H=Path(__file__).parent;P=H.with_name('home-low-shore-v001')
cfg=json.loads((H/(sys.argv[1] if len(sys.argv)>1 else 'shape.json')).read_text())
stem=cfg['proposal_stem'];assert not (H/(stem+'.npz')).exists(),'Do not overwrite a reviewed proposal'
assert hashlib.sha256((P/'geometry01.npz').read_bytes()).hexdigest()==cfg['parent_geometry_sha256']
d=np.load(P/'geometry01.npz');v=d['vertices'].astype(float);f=d['triangles']
raw=np.load(P/'radial-profile.npz');a=raw['angles'];z=raw['heights'];r=raw['radii']

def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

# H218 changed only below 0.35m: these inherited samples above it are exact.
use=z>=.4;heights=z[use];profile=r[:,use].copy()
for j in range(len(heights)):
    valid=np.isfinite(profile[:,j]);profile[:,j]=np.interp(a,a[valid],profile[valid,j])
sigma=cfg['smoothing_sigma_degrees']/np.degrees(a[1]-a[0])
detail_sigma=cfg['retained_detail_sigma_degrees']/np.degrees(a[1]-a[0])
field=gaussian_filter1d(profile,sigma,axis=0,mode='nearest')-gaussian_filter1d(profile,detail_sigma,axis=0,mode='nearest')
field=gaussian_filter1d(field,cfg['field_vertical_sigma_m']/(heights[1]-heights[0]),axis=1,mode='nearest')
# Only the broad outline changes: carry the same field through the bank's thickness.
# Extend the lowest measured correction downward, then fade to the saved deep foot.
low,high=cfg['zero_weight_height_m'];full_low,full_high=cfg['full_weight_height_m']
if cfg.get('field_mode')=='coherent_column':
    reference=int(np.argmin(abs(heights-cfg['reference_height_m'])))
    column=gaussian_filter1d(profile[:,reference],sigma,mode='nearest')-gaussian_filter1d(profile[:,reference],detail_sigma,mode='nearest')
    field_heights=np.r_[low,np.arange(low+.1,high,.1),high]
    field=np.broadcast_to(column[:,None],(len(a),len(field_heights))).copy()
else:
    field_heights=np.r_[low,heights]
    field=np.c_[field[:,0],field]
field*=smooth((field_heights-low)/(full_low-low))[None,:]*smooth((high-field_heights)/(high-full_high))[None,:]
degrees=np.degrees(a);amin,amax=cfg['angular_limits_degrees'];fade=cfg['angular_fade_degrees']
field*=smooth((degrees-amin)/fade)[:,None]*smooth((amax-degrees)/fade)[:,None]
centre=np.array(cfg['lagoon_centre_xy_m']);theta=np.arctan2(v[:,1]-centre[1],v[:,0]-centre[0]);theta=np.mod(theta,2*np.pi)
dr=RegularGridInterpolator((a,field_heights),field,bounds_error=False,fill_value=0)(np.c_[theta,v[:,2]])
edges,counts=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0,return_counts=True)
boundary=edges[counts==1];boundary_ids=np.unique(boundary)
distance=cKDTree(v[boundary_ids]).query(v)[0];dr*=smooth(distance/cfg['boundary_fade_m']);dr[boundary_ids]=0
new=v.copy();new[:,:2]+=dr[:,None]*np.c_[np.cos(theta),np.sin(theta)];new=new.astype(np.float32)
changed=np.linalg.norm(new-v,axis=1)>0;affected=changed[f].any(1)
old_n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
new_n=np.cross(new[f[:,1]]-new[f[:,0]],new[f[:,2]]-new[f[:,0]])
old_area=np.linalg.norm(old_n,axis=1);new_area=np.linalg.norm(new_n,axis=1)
centres=v[f].mean(1);angle=np.arctan2(centres[:,1]-centre[1],centres[:,0]-centre[0]);radial=np.c_[np.cos(angle),np.sin(angle),np.zeros(len(angle))]
radial_before=np.einsum('ij,ij->i',old_n,radial);radial_after=np.einsum('ij,ij->i',new_n,radial)
reversals=affected&(radial_before*radial_after<0)
report=dict(result='BANK_OUTLINE_PROPOSAL_ONLY',source_authored=False,native_changed=False,
    vertices_changed=int(changed.sum()),triangles_affected=int(affected.sum()),max_change_m=float(abs(dr).max()),
    changed_height_bounds_m=[float(v[changed,2].min()),float(v[changed,2].max())],
    boundary_exact=bool(np.array_equal(v[boundary_ids],new[boundary_ids])),heights_exact=bool(np.array_equal(v[:,2],new[:,2])),
    deep_foot_exact=bool(np.array_equal(v[v[:,2]<=low],new[v[:,2]<=low])),upper_cliff_exact=bool(np.array_equal(v[v[:,2]>=high],new[v[:,2]>=high])),
    collapsed_faces=int((affected&(new_area<old_area*.015)).sum()),radial_orientation_reversals=int(reversals.sum()),
    reversed_normal_faces=int((affected&(np.einsum('ij,ij->i',old_n,new_n)<=0)).sum()),
    radial_reversal_normal_cosines=(np.einsum('ij,ij->i',old_n[reversals],new_n[reversals])/(old_area[reversals]*new_area[reversals])).tolist(),
    minimum_area_ratio=float((new_area[affected]/old_area[affected]).min()),
    note='Read-only proposal from current source arrays. Geometry/shape and dressing must be reviewed before adoption.')
np.savez_compressed(H/(stem+'.npz'),previous_vertices=v.astype(np.float32),vertices=new,triangles=f,materials=d['materials'],radial_delta=dr,boundary=boundary,angles=a,heights=field_heights,field_delta=field)
(H/(stem+'.json')).write_text(json.dumps(dict(report,parameters=cfg),indent=2))
fig,axes=plt.subplots(1,2,figsize=(12,6),layout='constrained')
for height,color in [(.4,'#4388af'),(.8,'#a68139'),(1.2,'#649253')]:
    j=int(np.argmin(abs(heights-height)));radius=profile[:,j];k=int(np.argmin(abs(field_heights-heights[j])));delta=field[:,k]
    xy=centre+np.c_[np.cos(a),np.sin(a)]*radius[:,None];xy2=centre+np.c_[np.cos(a),np.sin(a)]*(radius+delta)[:,None]
    axes[0].plot(*xy.T,color=color,alpha=.45,linestyle='--');axes[0].plot(*xy2.T,color=color,label=f'{heights[j]:.2f}m height')
    axes[1].plot(degrees,delta,color=color,label=f'{heights[j]:.2f}m')
axes[0].set(xlim=(-64,-43),ylim=(61,84),xlabel='Source X (m)',ylabel='Source Y (m)',title='Saved dashed / proposed solid bank outline');axes[0].set_aspect('equal')
axes[1].set(xlim=(amin,amax),xlabel='Angle (degrees)',ylabel='Radial change (m)',title='Broad outline correction with tapered ends')
for ax in axes:ax.legend();ax.grid(alpha=.2)
fig.savefig(H/(stem+'-outline.png'),dpi=140);plt.close(fig)
print(json.dumps(report,indent=2))
