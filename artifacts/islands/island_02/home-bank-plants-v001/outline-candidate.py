"""Read-only curve study for the next bank shape pass, not a source asset edit."""
from pathlib import Path
import json,numpy as np
from scipy.ndimage import gaussian_filter1d
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;P=H.with_name('home-low-shore-v001');d=np.load(P/'radial-profile.npz');a=d['angles'];z=d['heights'];r=d['radii']
# H218 changed only z<0.35m, so the inherited 2m section remains current.
j=int(np.argmin(abs(z-2)));valid=np.isfinite(r[:,j]);radius=np.interp(a,a[valid],r[valid,j]);deg=np.degrees(a)
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
mask=smooth((deg-142)/5)*smooth((176-deg)/5)
candidate=radius+np.clip(gaussian_filter1d(radius,14)-radius,-1,1)*mask
positions=np.c_[radius*np.cos(a),52.5+radius*np.sin(a)]
new=np.c_[candidate*np.cos(a),52.5+candidate*np.sin(a)]
fig,axes=plt.subplots(1,2,figsize=(12,6),layout='constrained');ax=axes[0]
ax.plot(positions[:,0],positions[:,1],label='Saved 2m contour',color='#606a77');ax.plot(new[:,0],new[:,1],label='Curve study',color='#288564');ax.set(xlim=(-66,-40),ylim=(56,85),xlabel='Source X (m)',ylabel='Source Y (m)');ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend()
ax=axes[1];ax.plot(deg,candidate-radius,color='#288564');ax.set(xlim=(140,178),xlabel='Angle from source lagoon centre (degrees)',ylabel='Proposed radial adjustment (m)');ax.grid(alpha=.2);fig.savefig(H/'bank-outline-study.png',dpi=135);plt.close(fig)
report=dict(result='UPPER_BANK_CURVE_STUDY_ONLY',maximum_radial_change_m=float(abs(candidate-radius).max()),section_height_m=float(z[j]),source_unchanged=True,native_unchanged=True,acceptance_eligible=False,next='A Blender-authored deformation would need height/boundary fades, normal/contact checks and a fresh root-fit survey. Do not apply these curve samples directly as a mesh.')
(H/'bank-outline-study.json').write_text(json.dumps(report,indent=2));np.savez_compressed(H/'bank-outline-study.npz',angles=a,current_radius=radius,candidate_radius=candidate,section_height=z[j]);print(report)
