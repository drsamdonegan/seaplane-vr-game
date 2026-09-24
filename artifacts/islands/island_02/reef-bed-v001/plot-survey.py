"""Data-only bathymetry/route diagram; not a rendered art acceptance image."""
from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
H=Path(__file__).parent;rows=json.loads((H/'seabed-survey.json').read_text());reef=json.loads((H/'existing-reef.json').read_text());water=[r for r in rows if r['material'] in (1,3)];fig,ax=plt.subplots(figsize=(9,10));s=ax.scatter([r['x'] for r in water],[r['y'] for r in water],c=[-r['z'] for r in water],s=48,cmap='YlGnBu',vmin=0,vmax=8,marker='s');ax.scatter([r['position_m'][0] for r in reef],[r['position_m'][1] for r in reef],c='#252525',s=5,label='Existing599stones');ax.axvspan(-19,19,color='#e45848',alpha=.18);ax.add_patch(Ellipse((0,181),68,62,facecolor='#e45848',alpha=.22,edgecolor='#be2f20'));ax.set(xlim=(-90,90),ylim=(40,252),xlabel='Island local X (m)',ylabel='Island local Y (m)',title='Current seabed: depth, existing rocks and protected route');ax.set_aspect('equal');ax.legend(loc='lower right');fig.colorbar(s,ax=ax,label='Water depth (m)');fig.tight_layout();fig.savefig(H/'survey.png',dpi=135);plt.close(fig)
