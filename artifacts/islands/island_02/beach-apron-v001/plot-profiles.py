"""Source geometry plots; not a rendered environmental quality assessment."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;data=json.loads((H/'proposal-profiles.json').read_text())
fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained',sharex=True,sharey=True)
for ax,x in zip(axes.flat,(-25,-20,20,25)):
 row=next(r for r in data if r['x']==x)
 for key,label,color in [('before','Current','#777777'),('after','Trial','#007f86')]:
  q=[r for r in row['samples'] if r[key] and r['y']<=236]
  ax.plot([r['y'] for r in q],[r[key]['z'] for r in q],label=label,color=color,lw=2)
 ax.axhline(0,color='#3674aa',ls=':',lw=1);ax.set_title(f'Island local X = {x:+d} m');ax.grid(alpha=.18);ax.set_xlim(213,236);ax.set_ylim(-7.2,1.5)
 ax.set_xlabel('Toward beach / local Y (m)');ax.set_ylabel('Terrain height (m)');ax.legend(frameon=False)
fig.suptitle('Shallow apron source profiles - current terrain and unpromoted trial',fontsize=14)
fig.savefig(H/'source-profile-comparison.png',dpi=160)
plt.close(fig)
