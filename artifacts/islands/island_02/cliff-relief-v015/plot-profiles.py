from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
S=Path(__file__).parent;q=json.loads((S/'profile-review.json').read_text())
offsets=[]
for i in range(3):
    origin=np.median([p['x_m'] for p in q['revisions'][0]['profiles'][i]['samples']])
    offsets.extend(s['x_m']-origin for row in q['revisions'] for s in row['profiles'][i]['samples'])
limits=(np.floor(min(offsets)-.25),np.ceil(max(offsets)+.25))
fig,axes=plt.subplots(1,3,figsize=(12,9),sharey=True,layout='constrained')
for i,ax in enumerate(axes):
    base=q['revisions'][0]['profiles'][i];origin=np.median([p['x_m'] for p in base['samples']])
    for row,color,label in zip(q['revisions'],['#939393','#096b9e'],['V14 continuous beds','V15 finite ledges']):
        p=row['profiles'][i];ax.plot([s['x_m']-origin for s in p['samples']],[s['z_m'] for s in p['samples']],color=color,label=label,lw=1.5)
    ax.set_title(f"Local Y = {base['local_y_m']:g} m");ax.set_xlabel('Offset from V14 median (m)');ax.grid(alpha=.2);ax.set_aspect('equal',adjustable='box');ax.set_xlim(*limits);ax.set_xticks(np.arange(*limits,1))
axes[0].set_ylabel('Height above datum (m)');axes[0].legend(loc='lower left',fontsize=8)
fig.suptitle('Actual saved cliff cross-sections\nFinite first-hit sampling; these profiles do not establish art acceptance',fontsize=13)
fig.savefig(S/'cross-sections.png',dpi=150);plt.close(fig)
