from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;d=np.load(H/'surface-survey.npz');x=d['xs'];y=d['ys'];z=d['visible_height'];second=d['second_height']
fig,axs=plt.subplots(1,3,figsize=(15,5),layout='constrained',sharex=True,sharey=True)
for ax,a,title,lo,hi in zip(axs,[z,d['visible_normal_z'],z-second],['Visible surface height (m)','Upward normal of visible surface','Gap to second surface (m)'],[-7,0,0],[2,1,8]):
 im=ax.pcolormesh(x,y,a,shading='nearest',vmin=lo,vmax=hi,cmap='viridis');fig.colorbar(im,ax=ax,shrink=.75)
 ax.contour(x,y,z,levels=[-2,-1,0,1],colors='white',linewidths=.6);ax.set_title(title);ax.set_xlabel('Across beach: X (m)');ax.set_aspect('equal')
axs[0].set_ylabel('Toward beach: Y (m)');fig.suptitle('Accepted shoreline: source geometry survey (not an Unreal render)')
fig.savefig(H/'surface-survey.png',dpi=150);plt.close(fig)
