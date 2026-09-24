from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;rows=json.loads((H/'proposal-profiles.json').read_text())
fig,axs=plt.subplots(2,3,figsize=(14,8),layout='constrained')
for ax,(axis,level) in zip(axs.flat,[('x',-25),('x',-20),('x',20),('x',25),('y',220),('y',224)]):
 row=next(r for r in rows if r['axis']==axis and r['level']==level)
 for name,color in [('before','#777777'),('after','#007f86')]:
  a=[r for r in row['samples'] if r[name]];ax.plot([r['t'] for r in a],[r[name]['z'] for r in a],color=color,label=name,lw=2)
 ax.axhline(0,color='#3576a6',ls=':',lw=1);ax.grid(alpha=.18);ax.legend(frameon=False);ax.set_ylabel('Terrain height (m)');ax.set_xlabel('Y toward beach (m)' if axis=='x' else 'X across beach (m)');ax.set_title(f'{axis.upper()} = {level:+d} m');ax.set_ylim(-7,2)
fig.suptitle('Conforming refined and faired sediment surface: source profiles in both directions')
fig.savefig(H/'profile-comparison.png',dpi=150);plt.close(fig)
