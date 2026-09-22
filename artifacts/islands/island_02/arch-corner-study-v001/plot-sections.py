from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent;r=json.loads((H/'cross-sections.json').read_text());fig,axes=plt.subplots(2,5,figsize=(16,8),sharex=True,sharey=True)
for ax,row in zip(axes.flat,r['rows']):
 ax.add_collection(LineCollection([s['xy'] for s in row['segments']],linewidths=.9,colors='#254b60'));ax.axvspan(-11,11,color='#c9eee7',alpha=.5);ax.set(xlim=(-35,35),ylim=(65,110),aspect='equal',title=f"Z = {row['z']:g} m");ax.grid(alpha=.2)
fig.suptitle('Current arch: exact horizontal source cross-sections\nGreen strip = central 22 m route; island-local metres',fontsize=15)
fig.supxlabel('X (m)');fig.supylabel('Y (m), toward lagoon');fig.tight_layout();fig.savefig(H/'cross-sections.png',dpi=120)
