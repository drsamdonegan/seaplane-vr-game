from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;rows=json.loads((H/'proposal-profiles.json').read_text());rows=[r for r in rows if r['x'] in (-30,-25,-20,15,20,25)]
fig,axes=plt.subplots(2,3,figsize=(13,7))
for ax,row in zip(axes.flat,rows):
 samples=row['samples'];y=[s['y'] for s in samples];zero=min((s for s in samples if s['before'] is not None),key=lambda s:abs(s['before']))['y']
 ax.plot(y,[s['before'] for s in samples],label='Current',color='#98644b',ls='--');ax.plot(y,[s['after'] for s in samples],label='Proposed',color='#007c91');ax.axhline(0,color='#5a9bd0',lw=.8);ax.set_title('X = '+str(row['x'])+' m');ax.set_ylim(-3,1.5);ax.set_xlim(zero-6,zero+5);ax.grid(alpha=.2)
axes[0,0].legend();fig.supxlabel('Destination-local Y (m)');fig.supylabel('Surface height (m)');fig.suptitle('Shoreline form proposal — actual source triangle surfaces');fig.tight_layout();fig.savefig(H/'proposal-profiles.png',dpi=135);plt.close(fig)
