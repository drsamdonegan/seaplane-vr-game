from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;rows=json.loads((H/'proposal-profiles.json').read_text());fig,axes=plt.subplots(2,4,figsize=(14,7),sharex=True,sharey=True)
for ax,row in zip(axes.flat,rows):
 samples=row['samples'];y=[s['y'] for s in samples]
 ax.plot(y,[s['before'] for s in samples],label='Current',color='#9b5539',ls='--');ax.plot(y,[s['after'] for s in samples],label='Proposed',color='#007c91');ax.set_title('X = '+str(row['x'])+' m');ax.set_ylim(-2.8,0);ax.set_xlim(210,225);ax.grid(alpha=.2)
axes[0,0].legend();fig.supxlabel('Destination-local Y (m)');fig.supylabel('Seabed height (m)');fig.suptitle('Local shelf fairing — measured triangle surfaces, source still unchanged');fig.tight_layout();fig.savefig(H/'proposal-profiles.png',dpi=135);plt.close(fig)
